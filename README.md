# Genealogy Source Citation MCP Server

A local stdio MCP (Model Context Protocol) server for researchers building evidence-based family trees with layered source citations. Built by Asdale Dynamics, LLC.

Add sources with repository, call number, and evidence claims. Link citations to persons and events. Export GEDCOM 5.5.1 and narrative reports. Stores everything as plain local JSONL files — no network, no cloud, no keys.

## Requirements

- Python 3.10+
- [Ollama](https://ollama.ai) (optional, for AI-assisted proof argument drafting)

## Usage

Run from the project root:

```bash
# Run the MCP server directly (stdio)
python3 -m genealogy_mcp.server

# Add a source with repository, call number, and citation text
echo '{"cmd":"add-source","params":{"repository":"NARA","call-number":"T9-0283 p.14B","citation-text":"1880 US Census, Ohio","metadata":{"year":1880}}}' | python3 -m genealogy_mcp.server

# Add a person
echo '{"cmd":"add-person","params":{"name":"John Smith","sex":"M","birth-date":"1845-01-01","birth-place":"Ohio","death-date":"1920-05-05","death-place":"Ohio"}}' | python3 -m genealogy_mcp.server

# Add an event linked to a person
echo '{"cmd":"add-event","params":{"person-id":"<PERSON_ID>","event-type":"Birth","date":"1845-01-01","place":"Ohio"}}' | python3 -m genealogy_mcp.server

# Add a citation linking person/event to source
echo '{"cmd":"add-citation","params":{"person-id":"<PERSON_ID>","event-id":"<EVENT_ID>","source-id":"<SOURCE_ID>","claim-text":"John Smith born 1845 in Ohio","evidence-level":"Direct","evidence-remark":"Census entry"}}' | python3 -m genealogy_mcp.server

# List all records
echo '{"cmd":"list","params":{}}' | python3 -m genealogy_mcp.server

# Get a specific record
echo '{"cmd":"get","params":{"type":"person","id":"<PERSON_ID>"}}' | python3 -m genealogy_mcp.server

# Search citations by claim text
echo '{"cmd":"search-claim","params":{"pattern":"Ohio"}}' | python3 -m genealogy_mcp.server

# Export GEDCOM 5.5.1
echo '{"cmd":"export-gedcom","params":{}}' | python3 -m genealogy_mcp.server

# Export narrative report
echo '{"cmd":"export-narrative","params":{}}' | python3 -m genealogy_mcp.server

# Draft proof argument using Ollama (optional)
echo '{"cmd":"draft-proof","params":{"base-url":"http://localhost:11434","model":"llama3.1:8b"}}' | python3 -m genealogy_mcp.server
```

### As an MCP server for clients

Configure your MCP client to use this stdio server:

```json
{
  "mcpServers": {
    "genealogy": {
      "command": "python3",
      "args": ["-m", "genealogy_mcp.server"],
      "cwd": "/path/to/genealogy-source-citation-mcp-server"
    }
  }
}
```

## Commands

| Command | Description |
|---------|-------------|
| `add-source` | Add a source with repository, call number, citation text |
| `add-person` | Add a person to the family tree |
| `add-event` | Add an event linked to a person |
| `add-citation` | Add a citation linking person/event to source with evidence claim |
| `list` | List all records (or filtered by type) |
| `get` | Get a specific record by type and ID |
| `search-claim` | Search citations by claim text pattern |
| `export-gedcom` | Export GEDCOM 5.5.1 file |
| `export-narrative` | Export narrative report |
| `draft-proof` | Draft proof argument via Ollama (optional) |

## Data Storage

All data is stored locally as plain JSONL files in a `data/` directory:

- `sources.jsonl` — sources with repository, call number, citation text
- `persons.jsonl` — people with names, dates, places
- `events.jsonl` — events linked to persons
- `citations.jsonl` — citations linking persons/events to sources with evidence claims

No network access, no cloud sync, no API keys required. Data is fully portable and version-controllable.

## Proof Arguments (Ollama)

The optional `draft-proof` command connects to a local Ollama instance (default `http://localhost:11434`) to draft proof arguments following Genealogical Proof Standard conventions. Set `OLLAMA_BASE_URL` and `OLLAMA_MODEL` environment variables to configure the endpoint.

## Tests

Run the test suite:

```bash
pip install pytest
python3 -m pytest tests/
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

Credit: Built by Asdale Dynamics, LLC — beginner-friendly AI education, local-first tools, and practical open-source software for authors, researchers, and small business owners.