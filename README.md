# ⚽ The Recruitment Room — Foundry IQ Knowledge Graph

An end-to-end **Knowledge Graph + Agentic RAG** demo built on **Microsoft Foundry IQ (Azure AI Search)** using the `2026-11-01-preview` entity graph API.

80 fictional internal documents from a football club's recruitment department (**Northbridge Athletic FC** — scouting reports, transfer decisions, committee minutes, squad needs, risk assessments, agent memos, and recruitment principles) are indexed into a **graph-enabled knowledge source** using an ontology (8 entity types, 9 relationships), then queried through a knowledge base. Built with a known ground-truth fact sheet and deliberate extraction traps (nicknames, split facts across documents, agency vs. solo agent resolution, and own-club exclusion), this repo lets you verify multi-hop queries like *"Which players scouted more than twice were rejected because of principle RP-02?"* and serves as a reusable blueprint for governed enterprise document corpora.

A football-themed **Streamlit app** provides an interactive chat interface, graph visualization, and a live GQL console.

---

## Architecture Overview

```text
Azure Blob Storage (80 .md docs)
        │
        ▼
Foundry IQ Blob Knowledge Source (2026-11-01-preview)
  ├── Inline JSON-LD Ontology (8 classes, 9 relationships)
  ├── Embedding Model (text-embedding-3-small) ──▶ Chunk Index (Vector + Text RAG)
  └── Ingestion Chat Model (gpt-5.6-luna)      ──▶ Graph Index (Entity Triples)
        │
        ▼
Foundry IQ Knowledge Base + Streamlit UI
  ├── Natural-Language Q&A with Citations (/retrieve)
  ├── Direct ISO GQL Console (/docs/search.graph)
  └── Interactive Graph Viewer (pyvis via /docs/search)

```

---

## Folder Structure

| Path | Purpose |
| --- | --- |
| `documents/` | The 80 `.md` source documents (`scouting_reports/` 30, `transfer_decisions/` 12, `committee_minutes/` 10, `squad_needs/` 8, `risk_assessments/` 8, `agent_memos/` 8, `principles/` 3, `overview/` 1). **Upload only this folder** to your Azure Blob container. |
| `ontology/recruitment-ontology.jsonld` | Full-URI JSON-LD ontology (8 `owl:Class`, 9 `owl:ObjectProperty`) attached to the knowledge source. |
| `evaluation/` | Ground-truth fact sheet (`ground-truth-fact-sheet.md` with Q1–Q6 answers and trap checklist) and machine-readable `ground-truth.json`. **Keep local — do not upload.** |
| `scripts/` | Provisioning, status-checking, CLI query, and standalone visualization scripts. |
| `app.py`, `views/`, `football_ui/`, `.streamlit/` | Streamlit app (entry point, pages, shared UI/client helpers, and theme). |

---

## Ontology Schema (`ontology/recruitment-ontology.jsonld`)

Defined in JSON-LD using `owl:Class` and `owl:ObjectProperty` with full `https://schema.search.azure.com/entities#` URIs:

* **8 Entity Types:** `Player`, `Club`, `Agent`, `ScoutingReport`, `SquadNeed`, `TransferDecision`, `Principle`, `Risk`
* **9 Relationships:**
* `Player` —`playsFor`→ `Club`
* `Player` —`representedBy`→ `Agent`
* `ScoutingReport` —`assesses`→ `Player`
* `Player` —`candidateFor`→ `SquadNeed`
* `TransferDecision` —`approvesSigningOf` / `rejectsSigningOf`→ `Player`
* `TransferDecision` —`addressesNeed`→ `SquadNeed`
* `TransferDecision` —`citesPrinciple`→ `Principle`
* `Risk` —`flagsRisk`→ `Player`



**Design notes:**

* Outcomes are modeled as explicit relationships (`approvesSigningOf` vs. `rejectsSigningOf`) rather than node attributes.
* Governed documents use canonical IDs (`RP-02`, `PR-07`, `TDR-2027-003`, `RSK-01`) as entity names to prevent duplicate nodes.

---

## Prerequisites (Azure Setup)

Deploy all resources in the **same Azure region** (e.g., `Sweden Central` or `East US 2`):

1. **Azure Blob Storage Account** (Standard LRS):
* **Hierarchical namespace (ADLS Gen2):** Disabled
* **Blob soft delete:** Enabled (required before the first indexing run)
* **Blob versioning:** Disabled
* Create a container (e.g., `recruitment-docs`) and upload **only** the 80 files inside `documents/`.


2. **Foundry IQ (Azure AI Search)** (`Basic` or `Standard` tier — Free tier does not support entity graphs):
* Enable **System-assigned Managed Identity**.
* Set **API Access Control** to **Both** or **Role-based access control (RBAC)**.


3. **Microsoft Foundry** model deployments:
* Chat model: `gpt-5.6-luna` (recommended for graph extraction & query planning)
* Embedding model: `text-embedding-3-small`


4. **RBAC Role Assignments:**
* Storage Account → **Storage Blob Data Reader** → AI Search Managed Identity
* Microsoft Foundry → **Cognitive Services OpenAI User** → AI Search Managed Identity
* AI Search → **Search Index Data Contributor** & **Search Service Contributor** → Your Azure user account



---

## Setup & Provisioning

1. **Configure environment:**
```bash
cp .env.example .env

```


Fill in your Search endpoint, Storage resource ID, container name, Foundry endpoint, chat/embedding deployments and models, knowledge source name, and API version (`2026-11-01-preview`).
Optional app overrides: `KNOWLEDGE_BASE_NAME` (default `recruitment-room-kb`) and `GRAPH_INDEX_NAME` (default `recruitment-room-ks-graph-index`).
2. **Install dependencies & sign in** (auth uses `DefaultAzureCredential`):
```bash
pip install -r requirements.txt
az login

```


3. **Provision the graph & knowledge base** (run from the repo root):
```bash
python scripts/create_knowledge_source.py   # creates knowledge source + attaches ontology
python scripts/check_status.py              # poll until itemsUpdatesProcessed reaches 80 (0 failed)
python scripts/create_knowledge_base.py     # creates the knowledge base on top of the source

```



---

## Streamlit App

```bash
streamlit run app.py

```

| Page | What it does |
| --- | --- |
| 🏠 **Club HQ** | Project overview and entity color legend. |
| 🎙️ **Ask the Gaffer** | Chat with the knowledge base; one-click Q1–Q6 benchmark questions; inspects the Foundry IQ activity/query plan. |
| 🕸️ **Tactics Board** | Interactive `pyvis` graph of triples from the graph index: filter by entity type or relationship and focus on a node's neighborhood. Approvals render as green edges, rejections as red. |
| 📊 **Analyst Desk** | Run ISO GQL queries directly against the graph index. |

The **Tactics Board** reads triple documents via `docs/search` (`subject`, `predicate`, `object`, optional `subject_type`/`object_type`), strips URI prefixes from predicates, and de-duplicates edges. Data is cached for 10 minutes (use **Refresh data** in the sidebar to reload).

---

## CLI Scripts

| Script | Purpose |
| --- | --- |
| `scripts/create_knowledge_source.py` | Creates the graph-enabled blob knowledge source with the inline ontology. |
| `scripts/check_status.py` | Displays ingestion progress and `graphStatistics` (`triplesWritten`). |
| `scripts/create_knowledge_base.py` | Creates the knowledge base on top of the knowledge source. |
| `scripts/query_kb.py` | Runs the benchmark questions and prints synthesized answers + activity logs. |
| `scripts/query_gql.py` | Example direct ISO GQL query (scouting report count per player). |
| `scripts/visualize_graph.py` | Standalone version of the graph view; writes `recruitment_graph.html` and opens it in your browser. |

---

## Evaluation & Benchmark Questions (Q1–Q6)

Compare answers against `evaluation/ground-truth-fact-sheet.md` (manual review + trap checklist) or `evaluation/ground-truth.json` (programmatic checks):

| ID | Question | Ground-Truth Answer | Trap Tested |
| --- | --- | --- | --- |
| **Q1** | Which players scouted more than twice were rejected because of `RP-02`? | Lucas Moreau, Youssef Benali, Marek Kowalski | Near-miss counts (1–2 reports) & wrong principle (`RP-03`) |
| **Q2** | Which agent represents players targeted at 3+ different clubs? | Apex Football Management (4 clubs) | Agencies with 3 players across only 2 clubs; individual rep vs. agency name |
| **Q3** | Which squad needs are still unfilled after the summer window? | `PR-03`, `PR-05`, `PR-08` | Candidates with no formal Transfer Decision Record |
| **Q4** | Trace why we signed Mateo Alvarez (need → reports → risk → decision → principle) | `PR-01` → `SCT-RW-001/002/003` → `RSK-01` → `TDR-2027-001` (`RP-03`) | Nickname resolution (`"El Rayo"` → Mateo Alvarez) |
| **Q5** | Which players had a flagged risk and were still approved? | Mateo Alvarez (`RSK-01`), Kofi Mensah (`RSK-06`) | Separating low-severity mitigated risks from rejections |
| **Q6** | Which clubs supplied more than one evaluated player? | 7 clubs (all except Atletico Zaragoza) | Own-club exclusion (`Northbridge Athletic FC`) |

---

## Key Implementation Notes (`2026-11-01-preview`)

* **Ontology placement:** `graphExtraction` (containing `graphName` and `ontology`) is a **sibling** of `ingestionParameters` under `azureBlobParameters`, not nested inside `ingestionParameters`.
* **ISO GQL grouping:** Aggregations such as `count(DISTINCT r)` require an explicit `GROUP BY` clause (e.g., `GROUP BY p.name`) to avoid collapsing all rows into a single result.
* **Language pinning:** Include `"Always answer in English."` in `answerInstructions` if your corpus contains non-English player or club names to prevent answer synthesis language drift.
* **New Knowledge Base required:** Entity graph retrieval cannot be enabled on an existing Knowledge Base; always create a new one pointing to the graph-enabled Knowledge Source.
