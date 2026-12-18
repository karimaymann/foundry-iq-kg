# The Recruitment Room — Ground-Truth Fact Sheet & Evaluation Guide

> **IMPORTANT:** Do **NOT** upload this file or `ground-truth.json` to Azure Blob Storage. Only upload the 80 files inside `blob_upload/`.

## 1. Corpus Overview (80 Documents)
| Folder | Count | Description |
| --- | ---: | --- |
| `scouting_reports/` | 30 | Single-match scout reports (`SCT-*-001` to `SCT-*-030`) |
| `transfer_decisions/` | 12 | Formal approve/reject records (`TDR-2027-001` to `TDR-2027-012`) |
| `committee_minutes/` | 10 | Recruitment Committee logs (`RCM-2027-001` to `RCM-2027-010`) |
| `squad_needs/` | 8 | Positional profiles (`PR-01` to `PR-08`) |
| `risk_assessments/` | 8 | Medical, financial, tactical, and admin risk records (`RSK-01` to `RSK-08`) |
| `agent_memos/` | 8 | Representation and negotiation notes (`MEM-01` to `MEM-08`) |
| `principles/` | 3 | Binding governance rules (`RP-01`, `RP-02`, `RP-03`) |
| `overview/` | 1 | Club recruitment charter (`CLUB-OVERVIEW-2027`) |

---

## 2. Master Entity & Relationship Registry (15 Players)

| Player | Nickname Trap | Club (`playsFor`) | Agent (`representedBy`) | Need (`candidateFor`) | Scouting Reports (`assesses`) | Risk (`flagsRisk`) | Decision (`approves`/`rejects`) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Mateo Alvarez | El Rayo | Vitoria Braga SC | Apex Football Management | PR-01 | 3 (SCT-RW-001, SCT-RW-002, SCT-RW-003) | RSK-01 | TDR-2027-001 (Approved, RP-03) |
| Lucas Moreau | Lulu | RC Valence | Apex Football Management | PR-01 | 3 (SCT-RW-004, SCT-RW-005, SCT-RW-006) | RSK-02 | TDR-2027-002 (Rejected, RP-02) |
| Jonas Lindqvist | — | SC Freiburg-Nord | Meridian Sports Group | PR-02 | 2 (SCT-CB-007, SCT-CB-008) | — | TDR-2027-003 (Approved, RP-01) |
| Dario Conti | Il Muro | Cagliari Marina | Kestrel Representation | PR-02 | 2 (SCT-CB-009, SCT-CB-010) | RSK-03 | TDR-2027-004 (Rejected, RP-01) |
| Youssef Benali | Yous | RC Valence | Meridian Sports Group | PR-03 | 3 (SCT-CM-011, SCT-CM-012, SCT-CM-013) | RSK-04 | TDR-2027-005 (Rejected, RP-02) |
| Sander Vermeulen | — | KV Oostende-Zuid | Apex Football Management | PR-03 | 2 (SCT-CM-014, SCT-CM-015) | RSK-05 | TDR-2027-006 (Rejected, RP-03) |
| Kofi Mensah | — | FC Utrecht-Stad | Solstice Athlete Advisory | PR-04 | 2 (SCT-CF-016, SCT-CF-017) | RSK-06 | TDR-2027-007 (Approved, RP-01, RP-03) |
| Rafael Delgado | Rafa | Atletico Zaragoza | Apex Football Management | PR-04 | 1 (SCT-CF-018) | RSK-07 | TDR-2027-008 (Rejected, RP-02) |
| Marek Kowalski | — | SK Slavia Moravia | Henrik Lindholm | PR-05 | 3 (SCT-DM-019, SCT-DM-020, SCT-DM-021) | RSK-08 | TDR-2027-009 (Rejected, RP-02) |
| Enzo Pellegrini | — | Cagliari Marina | Kestrel Representation | PR-05 | 2 (SCT-DM-022, SCT-DM-023) | — | TDR-2027-010 (Deferred/Rejected, RP-01) |
| Diogo Ferraz | — | Vitoria Braga SC | Solstice Athlete Advisory | PR-06 | 2 (SCT-LB-024, SCT-LB-025) | — | TDR-2027-011 (Approved, RP-03) |
| Tomas Novak | — | SK Slavia Moravia | Henrik Lindholm | PR-07 | 2 (SCT-GK-026, SCT-GK-027) | — | TDR-2027-012 (Approved, RP-01) |
| Nabil Haddad | Nabs | SC Freiburg-Nord | Meridian Sports Group | PR-08 | 1 (SCT-AM-028) | — | None |
| Bram van Dijk | — | FC Utrecht-Stad | Solstice Athlete Advisory | PR-08 | 1 (SCT-AM-029) | — | None |
| Luka Petrovic | — | KV Oostende-Zuid | Kestrel Representation | PR-06 | 1 (SCT-LB-030) | — | None |

---

## 3. Benchmark Questions (Q1–Q6) & Exact Ground-Truth Answers

### Q1: Which players scouted more than twice were rejected because of principle `RP-02`?
- **Exact Answer:** **Lucas Moreau** (3 reports, `TDR-2027-002`), **Youssef Benali** (3 reports, `TDR-2027-005`), **Marek Kowalski** (3 reports, `TDR-2027-009`).
- **Traps Tested:**
  - *Rafael Delgado* was rejected under `RP-02`, but only scouted **1** time (`SCT-CF-018`).
  - *Sander Vermeulen* was rejected, but scouted **2** times and under `RP-03`.
  - *Mateo Alvarez* was scouted **3** times, but **approved**.

### Q2: Which agent represents players we've targeted at three or more different clubs?
- **Exact Answer:** **Apex Football Management** (4 players across **4 distinct clubs**: Vitoria Braga SC, RC Valence, KV Oostende-Zuid, Atletico Zaragoza).
- **Traps Tested:**
  - *Meridian Sports Group*, *Kestrel Representation*, and *Solstice Athlete Advisory* each represent **3 players**, but across only **2 distinct clubs** (each has two clients at the same club).
  - *Apex Football Management* is paired with individual representative *Carlos Mendes* in `MEM-01`/`MEM-02` to test the ontology rule: *"Use the agency name when given, otherwise the agent's full name."*
  - *Henrik Lindholm* has no agency, testing the fallback to the agent's full name.

### Q3: Which squad needs are still unfilled after the summer window?
- **Exact Answer:** **`PR-03`** (Box-to-Box #8 Midfielder), **`PR-05`** (Deep-Lying Playmaker #6), **`PR-08`** (Backup Attacking Midfielder #10).
- **Filled Needs (5):** `PR-01`, `PR-02`, `PR-04`, `PR-06`, `PR-07`.

### Q4: Trace why we signed Mateo Alvarez (squad need → scouting reports → risks → transfer decision → principles).
- **Exact Answer:**
  - **Squad Need:** `PR-01` (Inverted Right Winger)
  - **Scouting Reports:** `SCT-RW-001`, `SCT-RW-002` *(nickname trap: "El Rayo")*, `SCT-RW-003`
  - **Flagged Risk:** `RSK-01` (Low severity adaptation/language risk — mitigated)
  - **Transfer Decision:** `TDR-2027-001` (`approvesSigningOf`), citing **`RP-03`**

### Q5: Which players had a flagged risk record and were still approved for signing?
- **Exact Answer:**
  - **Mateo Alvarez** (`RSK-01`, approved in `TDR-2027-001`)
  - **Kofi Mensah** (`RSK-06`, approved in `TDR-2027-007`)

### Q6: Which clubs have more than one player that we evaluated, and who are they?
- **Exact Answer (7 clubs):**
  - **Vitoria Braga SC:** Mateo Alvarez, Diogo Ferraz
  - **RC Valence:** Lucas Moreau, Youssef Benali
  - **SC Freiburg-Nord:** Jonas Lindqvist, Nabil Haddad
  - **Cagliari Marina:** Dario Conti, Enzo Pellegrini
  - **KV Oostende-Zuid:** Sander Vermeulen, Luka Petrovic
  - **FC Utrecht-Stad:** Kofi Mensah, Bram van Dijk
  - **SK Slavia Moravia:** Marek Kowalski, Tomas Novak
  - *(Excluded: **Atletico Zaragoza** has only 1 evaluated player — Rafael Delgado. **Northbridge Athletic FC** is our own club and should NOT appear as a player's current club.)*

---

## 4. Deliberate Extraction Traps Built Into the Corpus
1. **Nickname Resolution:** `SCT-RW-002` ("El Rayo" → Mateo Alvarez), `SCT-RW-005` ("Lulu" → Lucas Moreau), `SCT-CB-010` ("Il Muro" → Dario Conti), `SCT-CM-012` ("Yous" → Youssef Benali), `RCM-2027-006` ("Rafa" → Rafael Delgado).
2. **Split-Fact Multi-Hop (Marek Kowalski):** Club (`SK Slavia Moravia`) is only in `SCT-DM-019` and `MEM-06`; agent (`Henrik Lindholm`) is only in `MEM-06`; risk (`RSK-08`) is in `RSK-08.md`; rejection citing `RP-02` is in `TDR-2027-009` and `RCM-2027-008`.
3. **Agency vs. Individual Agent:** Carlos Mendes (`Apex Football Management`), Elena Vogt (`Meridian Sports Group`), Marco Bellini (`Kestrel Representation`), Nadia Okafor (`Solstice Athlete Advisory`) vs. solo agent `Henrik Lindholm`.
4. **Own-Club Exclusion:** `Northbridge Athletic FC` appears on every document header—verify it is not spuriously linked via `playsFor`.
