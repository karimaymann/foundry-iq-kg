# ⚽ The Recruitment Room — Foundry IQ Knowledge Graph

A football transfer-committee demo built on **Azure AI Search / Foundry IQ**. 80 fictional recruitment documents
(scouting reports, transfer decisions, committee minutes, squad needs, risk assessments, agent memos, principles)
are loaded into a **graph-enabled knowledge source** using an ontology (8 entity types, 9 relationships), then
queried through a knowledge base. This lets you ask multi-hop questions such as
*"Which players scouted more than twice were rejected because of principle RP-02?"*.

A Streamlit app provides a football-themed UI: chat, graph visualisation and a GQL console.

## Folder structure
| Path | Purpose |
| --- | --- |
| `documents/` | The 80 `.md` source documents. **Upload only these** to your Azure Blob container. |
| `ontology/recruitment-ontology.jsonld` | Ontology (8 `owl:Class`, 9 `owl:ObjectProperty`) attached to the knowledge source. |
| `evaluation/` | Ground-truth fact sheet (Q1–Q6 answers, traps) and JSON. **Keep local — do not upload.** |
| `scripts/` | Setup and CLI query scripts (see below). |
| `app.py`, `views/`, `football_ui/`, `.streamlit/` | Streamlit app (entry point, pages, shared code, theme). |

## Setup
1. **Blob storage:** standard Blob Storage account (not ADLS Gen2), **soft delete enabled**, **versioning disabled**.
   Upload the files in `documents/` to the container.
2. **Configure:** `cp .env.example .env` and fill in the values (search endpoint, storage resource ID, container,
   Foundry endpoint, chat/embedding deployments and models, knowledge source name, API version).
   Optional overrides used by the app: `KNOWLEDGE_BASE_NAME` (default `recruitment-room-kb`) and
   `GRAPH_INDEX_NAME` (default `recruitment-room-ks-graph-index`).
3. **Install & sign in** (auth uses `DefaultAzureCredential`):
   ```bash
   pip install -r requirements.txt
   az login
   ```
4. **Provision** (run from the repo root):
   ```bash
   python scripts/create_knowledge_source.py   # knowledge source + ontology
   python scripts/check_status.py              # wait until ingestion completes
   python scripts/create_knowledge_base.py     # knowledge base
   ```

## Streamlit app
```bash
streamlit run app.py
```
| Page | What it does |
| --- | --- |
| 🏠 Club HQ | Project overview and entity legend. |
| 🎙️ Ask the Gaffer | Chat with the knowledge base; one-click benchmark questions; shows the query plan. |
| 🕸️ Tactics Board | Interactive graph (pyvis) of triples from the graph index: filter by entity type / relationship, focus on a node's neighbourhood. Approvals are green edges, rejections red. |
| 📊 Analyst Desk | Run GQL queries directly against the graph index. |

The graph page reads triple documents via `docs/search` (`subject`, `predicate`, `object`, optional
`subject_type`/`object_type`), strips URI prefixes from predicates, and de-duplicates edges. Data is cached for 10 minutes
(use *Refresh data* in the sidebar).

## CLI scripts
| Script | Purpose |
| --- | --- |
| `create_knowledge_source.py` | Creates the graph-enabled blob knowledge source with the ontology. |
| `check_status.py` | Shows knowledge source ingestion status. |
| `create_knowledge_base.py` | Creates the knowledge base on top of the source. |
| `query_kb.py` | Asks the six benchmark questions and prints answers + activity. |
| `query_gql.py` | Example GQL query (scouting reports per player). |
| `visualize_graph.py` | Standalone version of the graph view; writes `recruitment_graph.html` and opens it. |

## Evaluation
Compare answers against `evaluation/ground-truth-fact-sheet.md` (Q1–Q6 and the trap checklist) or
`evaluation/ground-truth.json` for programmatic checks.
