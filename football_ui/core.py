"""Azure AI Search / Foundry IQ client helpers shared by all pages."""
import os
import time

import requests
import streamlit as st
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()

SEARCH_ENDPOINT = (os.getenv("SEARCH_ENDPOINT") or "").rstrip("/")
API_VERSION = os.getenv("API_VERSION") or "2026-11-01-preview"
KNOWLEDGE_BASE_NAME = os.getenv("KNOWLEDGE_BASE_NAME", "recruitment-room-kb")
GRAPH_INDEX_NAME = os.getenv("GRAPH_INDEX_NAME", "recruitment-room-ks-graph-index")

PREDICATE_TYPES = {
    "playsFor": ("Player", "Club"),
    "representedBy": ("Player", "Agent"),
    "assesses": ("ScoutingReport", "Player"),
    "candidateFor": ("Player", "SquadNeed"),
    "approvesSigningOf": ("TransferDecision", "Player"),
    "rejectsSigningOf": ("TransferDecision", "Player"),
    "addressesNeed": ("TransferDecision", "SquadNeed"),
    "citesPrinciple": ("TransferDecision", "Principle"),
    "flagsRisk": ("Risk", "Player"),
}

# type -> (colour, emoji)
TYPE_STYLE = {
    "Player": ("#3b82f6", "⚽"),
    "Club": ("#10b981", "🏟️"),
    "Agent": ("#f59e0b", "🕴️"),
    "ScoutingReport": ("#94a3b8", "🔍"),
    "SquadNeed": ("#8b5cf6", "📋"),
    "TransferDecision": ("#ec4899", "✍️"),
    "Principle": ("#14b8a6", "📜"),
    "Risk": ("#ef4444", "🚩"),
    "Other": ("#cbd5e1", "•"),
}

_token = {"value": None, "exp": 0.0}


def is_configured() -> bool:
    return bool(SEARCH_ENDPOINT)


def _headers() -> dict:
    if time.time() > _token["exp"] - 120:
        tok = DefaultAzureCredential().get_token("https://search.azure.com/.default")
        _token.update(value=tok.token, exp=float(tok.expires_on))
    return {"Authorization": f"Bearer {_token['value']}", "Content-Type": "application/json"}


def ask_kb(question: str, history: list[dict] | None = None) -> dict:
    """Query the knowledge base; returns {'answer': str, 'activity': list}."""
    messages = [
        {"role": m["role"], "content": [{"type": "text", "text": m["content"]}]}
        for m in (history or [])
    ]
    messages.append({"role": "user", "content": [{"type": "text", "text": question}]})
    url = f"{SEARCH_ENDPOINT}/knowledgebases('{KNOWLEDGE_BASE_NAME}')/retrieve?api-version={API_VERSION}"
    resp = requests.post(
        url, headers=_headers(), json={"messages": messages, "includeActivity": True}, timeout=120
    )
    resp.raise_for_status()
    data = resp.json()
    answer = "\n\n".join(
        part["text"]
        for item in data.get("response", [])
        for part in item.get("content", [])
        if part.get("type") == "text"
    )
    return {"answer": answer or "_No answer returned._", "activity": data.get("activity", [])}


def run_gql(gql: str) -> list[dict]:
    url = f"{SEARCH_ENDPOINT}/indexes('{GRAPH_INDEX_NAME}')/docs/search.graph?api-version={API_VERSION}"
    resp = requests.post(url, headers=_headers(), json={"gql": gql}, timeout=60)
    if not resp.ok:
        raise RuntimeError(f"{resp.status_code}: {resp.text[:500]}")
    return resp.json().get("value", [])


def _local(v: str) -> str:
    """Strip URI prefixes (…#playsFor -> playsFor)."""
    return v.split("#")[-1] if v and "#" in v else v


@st.cache_data(ttl=600, show_spinner=False)
def fetch_edges(limit: int = 1000) -> list[dict]:
    """Fetch triple documents from the graph index and normalise them.

    Returns dicts with source, predicate, target, source_type, target_type (types may be None).
    """
    url = f"{SEARCH_ENDPOINT}/indexes('{GRAPH_INDEX_NAME}')/docs/search?api-version={API_VERSION}"
    resp = requests.post(url, headers=_headers(), json={"search": "*", "top": limit}, timeout=60)
    if not resp.ok:
        raise RuntimeError(f"{resp.status_code}: {resp.text[:500]}")
    out, seen = [], set()
    for d in resp.json().get("value", []):
        s = d.get("subject") or d.get("subject_name") or d.get("source")
        t = d.get("object") or d.get("object_name") or d.get("target")
        p = _local(d.get("predicate") or d.get("relation") or "")
        if not s or not t or (s, p, t) in seen:
            continue
        seen.add((s, p, t))
        st_, tt_ = d.get("subject_type"), d.get("object_type")
        out.append({"source": s, "predicate": p, "target": t,
                    "source_type": _local(st_) if st_ else None,
                    "target_type": _local(tt_) if tt_ else None})
    return out
