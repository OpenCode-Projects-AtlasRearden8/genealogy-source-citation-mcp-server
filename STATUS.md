# STATUS: genealogy-source-citation-mcp-server

## What was built

A local stdio MCP (Model Context Protocol) server for researchers building evidence-based family trees with layered source citations. Built by Asdale Dynamics, LLC.

### Core modules

- **`src/genealogy_mcp/storage.py`** — Source, Person, Event, Citation data models
- **`src/genealogy_mcp/jsonl_store.py`** — JSONL file-based persistence layer with add/get/list/update/delete operations
- **`src/genealogy_mcp/server.py`** — stdio MCP server with 11 commands via JSON-RPC style messages on stdin/stdout
- **`src/genealogy_mcp/gedcom_export.py`** — GEDCOM 5.5.1 export of persons, events, sources, and citations
- **`src/genealogy_mcp/narrative_export.py`** — Narrative report export with person summaries, events, and citations
- **`src/genealogy_mcp/ollama.py`** — Optional Ollama/OpenAI-compatible client for drafting proof arguments following Genealogical Proof Standard
- **`tests/`** — 27 schema validation and integration tests (all passing)

### Commands (11 total)

| Command | Description |
|---------|-------------|
| `add-source` | Add source with repository, call number, citation text |
| `add-person` | Add a person to the family tree |
| `add-event` | Add an event linked to a person |
| `add-citation` | Add citation linking person/event to source with evidence claim |
| `list` | List all records (filter by type: source/person/event/citation) |
| `get` | Get a specific record by type and ID |
| `search-claim` | Search citations by claim text pattern |
| `export-gedcom` | Export GEDCOM 5.5.1 file |
| `export-narrative` | Export narrative report |
| `draft-proof` | Draft proof argument via local Ollama (optional) |

### Data storage

All data stored as plain JSONL files in `data/`:

- `sources.jsonl` — sources with repository, call number, citation text
- `persons.jsonl` — people with names, dates, places
- `events.jsonl` — events linked to persons
- `citations.jsonl` — citations linking persons/events to sources with evidence claims

No network access, no cloud sync, no API keys. Data is fully portable and version-controllable.

### Optional Ollama integration

Default endpoint: `http://localhost:11434` with model `llama3.1:8b`. Set `OLLAMA_BASE_URL` and `OLLAMA_MODEL` environment variables to configure. Drafts proof arguments following the Genealogical Proof Standard (research question, evidence summary, analysis, resolution of conflicts, conclusion).

### Proof argument drafting

Two modes:
- `draft-proof` — drafts for the entire tree
- `draft-proof-for-person` — drafts a focused proof argument for one individual (available via Python API)

### Tests

```bash
python3 -m pytest tests/
```

All 27 tests pass, covering: storage operations (CRUD), schema roundtrip, GEDCOM export, narrative export, MCP server CLI and stdio JSON-RPC integration, and full end-to-end workflows.

## How to run it

```bash
# Run the MCP server (stdio mode)
python3 -m genealogy_mcp.server

# Example: Add a source
echo '{"cmd":"add-source","params":{"repository":"NARA","call-number":"T9-0283 p.14B","citation-text":"1880 US Census, Ohio"}}' | python3 -m genealogy_mcp.server

# Example: Add a person
echo '{"cmd":"add-person","params":{"name":"John Smith","sex":"M","birth-date":"1845-01-01"}}' | python3 -m genealogy_mcp.server

# Example: Export GEDCOM 5.5.1
echo '{"cmd":"export-gedcom","params":{}}' | python3 -m genealogy_mcp.server
```

## Verification results

- All 27 tests pass
- MCP server starts and handles all 11 commands via stdio JSON-RPC
- GEDCOM 5.5.1 export produces valid output with HEAD and TRLR headers
- Narrative report exports with person summaries, events, citations, and source listing
- JSONL storage roundtrip preserves all field values
- Unknown commands return structured error objects
- All data stored as plain local JSONL files (no network, no secrets)
- MIT LICENSE with exact copyright line: `Copyright (c) 2026 Asdale Dynamics, LLC`
- README credits Asdale Dynamics, LLC and references *The Massive AI Manual* by Dylan Asdale and dylanasdale.github.io
- Git initialized with clean commit history (no Co-authored-by trailers)

## Known gaps

- No database backend (pure JSONL — suitable for small-to-medium trees)
- GEDCOM export is a functional subset; full GEDCOM 5.5.1 features (FAM records, family linkages, multimedia) not yet implemented
- Narrative report formatting could be expanded (sibling/parent linking, generation charts, source footnotes)
- Ollama requires a running local instance with a supported model; no offline fallback
- CLI argparse mode and stdio JSON-RPC mode share code paths that could be cleaned up
- No web UI or remote client protocol — stdio-only for now

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

Credit: Built by Asdale Dynamics, LLC — beginner-friendly AI education, local-first tools, and practical open-source software for authors, researchers, and small business owners.