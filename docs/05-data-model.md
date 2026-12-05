# 05 — Data Model

- **Bibliography seed** — the UCL selected-publications inventory
  (transcribed with source URL and transcription date); entries carry
  title, authors, venue, year, DOI where known. Known source
  inconsistencies are retained deliberately.
- **Corpus files** — `packages/data/publication/pdf/<year>/` (source PDFs), `md/<year>/`
  (Markdown output), `.metadata/` (intermediate metadata).
- **`publication.db`** — SQLite produced by `build_graph.py`: a Crossref
  citation graph over the corpus (nodes = works, edges = citations).
  Schema is owned by the data package; treat the DB as regenerable.
