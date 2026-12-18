# The Recruitment Room — Foundry IQ Entity Graph PoC

An end-to-end **Knowledge Graph + Agentic RAG** pipeline built on **Microsoft Foundry IQ (Azure AI Search)** using the `2026-11-01-preview` entity graph API.

This project uses a synthesized 80-document corpus from a fictional football club's recruitment department (**Northbridge Athletic FC**) with a known ground-truth fact sheet and deliberate extraction traps (nicknames, split facts across documents, agency vs. solo agent resolution, and own-club exclusion). It serves as a reusable blueprint for applying Foundry IQ entity graphs to governed enterprise document corpora (such as Architecture Knowledge Bases).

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
Foundry IQ Knowledge Base (Agentic Retrieval)
  ├── Natural-Language Q&A with Citations (/retrieve)
  └── Direct ISO GQL Inspection (/docs/search.graph)

```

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

## Repository Structure

```text
.
├── blob_upload/                      # 80 synthesized .md files (ONLY upload this folder to Blob Storage)
│   ├── scouting_reports/             # 30 single-match reports (SCT-*-001 to 030)
│   ├── transfer_decisions/           # 12 approve/reject records (TDR-2027-001 to 012)
│   ├── committee_minutes/            # 10 governance meeting logs (RCM-2027-001 to 010)
│   ├── squad_needs/                  # 8 positional profiles (PR-01 to PR-08)
│   ├── risk_assessments/             # 8 medical/financial/tactical/admin risks (RSK-01 to 08)
│   ├── agent_memos/                  # 8 representation & negotiation notes (MEM-01 to 08)
│   ├── principles/                   # 3 binding recruitment rules (RP-01 to RP-03)
│   └── overview/                     # 1 club operations charter
├── ontology/
│   └── recruitment-ontology.jsonld   # Full-URI JSON-LD ontology attached to the Knowledge Source
├── evaluation/                       # Keep local — do NOT upload to Blob Storage
│   ├── ground-truth-fact-sheet.md    # Master entity registry, Q1–Q6 answers, and trap checklist
│   └── ground-truth.json             # Machine-readable ground truth
└── scripts/
    ├── create_knowledge_source.py    # Creates graph-enabled Blob Knowledge Source & starts indexing
    ├── check_status.py               # Polls indexing progress and graph triple counts
    ├── create_knowledge_base.py      # Creates the Foundry IQ Knowledge Base for agentic retrieval
    ├── query_kb.py                   # Runs natural-language benchmark questions + prints activity logs
    └── query_gql.py                  # Runs direct ISO GQL queries against the generated graph index

```

---

## Prerequisites (Azure Setup)

Deploy all resources in the **same Azure region** (e.g., `Sweden Central` or `East US 2`):

1. **Azure Blob Storage Account** (Standard LRS):
* **Hierarchical namespace (ADLS Gen2):** Disabled
* **Blob soft delete:** Enabled (required before first indexing run)
* **Blob versioning:** Disabled
* Create a container (e.g., `recruitment-docs`) and upload **only** the 80 files inside `blob_upload/`.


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

## Quickstart

### 1. Install dependencies & authenticate

```bash
pip install requests azure-identity
az login

```

### 2. Configure endpoints

Update `SEARCH_ENDPOINT`, `STORAGE_RESOURCE_ID`, `FOUNDRY_ENDPOINT`, and your model deployment names at the top of the scripts in `scripts/`.

### 3. Build the Knowledge Source & Graph

```bash
python scripts/create_knowledge_source.py
python scripts/check_status.py

```

Wait until `itemsUpdatesProcessed` reaches `80` with `0` failures.

### 4. Create the Knowledge Base & Run Queries

```bash
python scripts/create_knowledge_base.py
python scripts/query_kb.py
python scripts/query_gql.py

```

---

## Benchmark Questions (Q1–Q6)

The corpus is engineered to test multi-hop reasoning where standard vector RAG struggles:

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
* **Language pinning:** Include `"Always answer in English."` in `answerInstructions` if your corpus contains foreign player/club names to prevent answer synthesis language drift.
* **New Knowledge Base required:** Entity graph retrieval cannot be retrofitted onto an existing Knowledge Base; always create a new one pointing to the graph-enabled Knowledge Source.
