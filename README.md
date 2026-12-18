# The Recruitment Room — Foundry IQ Knowledge Graph Starter Pack

## Folder Structure
- `blob_upload/` — **Upload ONLY these 80 `.md` files** to your Azure Blob Storage container.
- `ontology/recruitment-ontology.jsonld` — Full-URI JSON-LD ontology (8 `owl:Class` types, 9 `owl:ObjectProperty` relationships). Attach this when creating your graph-enabled blob knowledge source in Foundry IQ.
- `evaluation/ground-truth-fact-sheet.md` — Master answer key, entity registry, Q1–Q6 answers, and trap checklist. **Keep local — do not upload to Blob Storage.**
- `evaluation/ground-truth.json` — Machine-readable ground truth for programmatic verification.

## Quick Upload Tip
Before uploading `blob_upload/` to Azure Blob Storage, make sure your container is on a standard Blob Storage account (not ADLS Gen2), **blob soft delete is enabled**, and **blob versioning is disabled**.
