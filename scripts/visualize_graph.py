import json
import webbrowser
from pathlib import Path
import requests
from azure.identity import DefaultAzureCredential
from pyvis.network import Network
import os
from dotenv import load_dotenv

load_dotenv()

# ==============================================================================
# 1. CONFIG
# ==============================================================================
SEARCH_ENDPOINT = os.getenv("SEARCH_ENDPOINT")
GRAPH_INDEX_NAME = "recruitment-room-ks-graph-index"
API_VERSION = "2026-11-01-preview"
OUTPUT_HTML = "recruitment_graph.html"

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

TYPE_COLORS = {
    "Player": "#3b82f6",            # Blue
    "Club": "#10b981",              # Green
    "Agent": "#f59e0b",             # Amber
    "ScoutingReport": "#94a3b8",    # Slate gray
    "SquadNeed": "#8b5cf6",         # Purple
    "TransferDecision": "#ec4899",  # Pink
    "Principle": "#14b8a6",         # Teal
    "Risk": "#ef4444",              # Red
    "Other": "#cbd5e1",             # Light gray
}

# ==============================================================================
# 2. FETCH ALL TRIPLE DOCUMENTS FROM THE GRAPH INDEX
# ==============================================================================
token = DefaultAzureCredential().get_token("https://search.azure.com/.default").token
headers = {
    "Authorization": f"Bearer {token}",
    "Content-Type": "application/json",
}

url = f"{SEARCH_ENDPOINT}/indexes('{GRAPH_INDEX_NAME}')/docs/search?api-version={API_VERSION}"
resp = requests.post(url, headers=headers, json={"search": "*", "top": 1000}, timeout=60)
if not resp.ok:
    print("Error:", resp.status_code, resp.text)
    resp.raise_for_status()

docs = resp.json().get("value", [])
print(f"Fetched {len(docs)} triple documents.")
if docs:
    print("Sample triple keys:", list(docs[0].keys()))

# ==============================================================================
# 3. BUILD INTERACTIVE GRAPH WITH PYVIS
# ==============================================================================
net = Network(height="900px", width="100%", bgcolor="#0f172a", font_color="#f8fafc", directed=True)
net.barnes_hut(gravity=-8000, central_gravity=0.3, spring_length=140)

seen_nodes = set()
seen_edges = set()

def add_node_once(name: str, node_type: str):
    if not name or name in seen_nodes:
        return
    seen_nodes.add(name)
    net.add_node(
        name,
        label=name,
        title=f"{node_type}: {name}",
        color=TYPE_COLORS.get(node_type, TYPE_COLORS["Other"]),
        size=24 if node_type in ("Player", "Agent", "Club", "Principle") else 16,
    )

for doc in docs:
    # Foundry IQ graph index stores triples using subject / predicate / object
    src = doc.get("subject") or doc.get("subject_name") or doc.get("source")
    pred = doc.get("predicate") or doc.get("relation") or ""
    tgt = doc.get("object") or doc.get("object_name") or doc.get("target")

    # Strip URI prefix if predicate is a full URI (e.g. ...#playsFor -> playsFor)
    if "#" in pred:
        pred = pred.split("#")[-1]

    if not src or not tgt:
        continue

    src_type = doc.get("subject_type") or PREDICATE_TYPES.get(pred, ("Other", "Other"))[0]
    tgt_type = doc.get("object_type") or PREDICATE_TYPES.get(pred, ("Other", "Other"))[1]

    add_node_once(src, src_type)
    add_node_once(tgt, tgt_type)

    edge_key = (src, pred, tgt)
    if edge_key in seen_edges:
        continue
    seen_edges.add(edge_key)

    edge_color = "#64748b"
    if pred == "approvesSigningOf":
        edge_color = "#22c55e"
    elif pred == "rejectsSigningOf":
        edge_color = "#ef4444"

    net.add_edge(src, tgt, label=pred, color=edge_color, font={"size": 10, "color": "#cbd5e1"})

net.show_buttons(filter_=["physics"])
net.write_html(OUTPUT_HTML)

output_path = Path(OUTPUT_HTML).resolve()
print(f"Rendered {len(seen_nodes)} nodes and {len(seen_edges)} unique edges -> {output_path}")
webbrowser.open(output_path.as_uri())