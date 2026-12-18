# Genealogy Source Citation MCP Server

A local stdio MCP (Model Context Protocol) server for researchers building evidence-based family trees with layered source citations.

Built by **Asdale Dynamics, LLC** — beginner-friendly AI education, local-first tools, and practical open-source software for authors, researchers, and small business owners. See also *The Massive AI Manual* by Dylan Asdale and dylanasdale.github.io for plain-English AI explanations.

---

## What this does

If you're building a family tree, you already know citations matter. A source note like "Ancestry" isn't enough when you need to prove that John Smith was born in Ohio in 1845. You want to track *where* you found it (repository), *which roll/page* (call number), *what the record actually says* (evidence claim), and *which person or event it supports*.

This server helps you:

- **Add sources** with repository, call number, and full citation text
- **Link citations** to specific persons and events in your tree
- **Record evidence claims** — what each source actually proves
- **Export GEDCOM 5.5.1** so your data works with other genealogy software
- **Export narrative reports** you can read and share
- **Draft proof arguments** using a local Ollama model (optional — no cloud required)

Everything lives as plain local JSONL files. No network. No cloud sync. No API keys. Your data stays on your computer.

---

## Requirements

- Python 3.10+
- [Ollama](https://ollama.ai) (optional — only needed for AI-assisted proof argument drafting)

---

## Usage

Run the server from your terminal:

```bash
python3 -m genealogy_mcp.server
```

The server reads commands from stdin and writes responses to stdout, so you can pipe JSON directly into it:

### Add a source

```bash
echo '{"cmd":"add-source","params":{"repository":"NARA","call-number":"T9-0283 p.14B","citation-text":"1880 US Census, Ohio","metadata":{"year":1880}}}' | python3 -m genealogy_mcp.server
```

### Add a person

```bash
echo '{"cmd":"add-person","params":{"name":"John Smith","sex":"M","birth-date":"1845-01-01","birth-place":"Ohio","death-date":"1920-05-05","death-place":"Ohio"}}' | python3 -m genealogy_mcp.server
```

### Add an event linked to a person

```bash
echo '{"cmd":"add-event","params":{"person-id":"<PERSON_ID>","event-type":"Birth","date":"1845-01-01","place":"Ohio"}}' | python3 -m genealogy_mcp.server
```

### Add a citation linking person/event to source

```bash
echo '{"cmd":"add-citation","params":{"person-id":"<PERSON_ID>","event-id":"<EVENT_ID>","source-id":"<SOURCE_ID>","claim-text":"John Smith born 1845 in Ohio","evidence-level":"Direct","evidence-remark":"Listed as son of head of household"}}' | python3 -m genealogy_mcp.server
```

### List all records

```bash
echo '{"cmd":"list","params":{}}' | python3 -m genealogy_mcp.server
```

### Get a specific record

```bash
echo '{"cmd":"get","params":{"type":"person","id":"<PERSON_ID>"}}' | python3 -m genealogy_mcp.server
```

### Search citations by claim text

```bash
echo '{"cmd":"search-claim","params":{"pattern":"Ohio"}}' | python3 -m genealogy_mcp.server
```

### Export GEDCOM 5.5.1

```bash
echo '{"cmd":"export-gedcom","params":{}}' | python3 -m genealogy_mcp.server
```

Writes `data/output.ged`.

### Export narrative report

```bash
echo '{"cmd":"export-narrative","params":{}}' | python3 -m genealogy_mcp.server
```

Writes `data/narrative_report.txt`.

### Draft proof argument via Ollama (optional)

```bash
echo '{"cmd":"draft-proof","params":{"base-url":"http://localhost:11434","model":"llama3.1:8b"}}' | python3 -m genealogy_mcp.server
```

Requires a running local Ollama instance. Set `OLLAMA_BASE_URL` and `OLLAMA_MODEL` environment variables to configure.

---

## Commands at a glance

| Command | What it does |
|---------|-------------|
| `add-source` | Add a source with repository, call number, citation text |
| `add-person` | Add a person to your family tree |
| `add-event` | Add an event linked to a person |
| `add-citation` | Link a person/event to a source with an evidence claim |
| `list` | List all records (or filter by type: source/person/event/citation) |
| `get` | Get one record by type and ID |
| `search-claim` | Find citations whose claim text matches a pattern |
| `export-gedcom` | Export GEDCOM 5.5.1 file |
| `export-narrative` | Export a readable narrative report |
| `draft-proof` | Draft a proof argument using local Ollama |

---

## Where your data lives

All data is stored locally as plain JSONL files in a `data/` folder:

- `sources.jsonl` — repositories, call numbers, citation text
- `persons.jsonl` — names, dates, places
- `events.jsonl` — events linked to persons
- `citations.jsonl` — evidence claims linking people/events to sources

No network access. No cloud sync. No API keys. Your family history stays on your machine, fully portable and version-controllable.

---

## Running the tests

```bash
pip install pytest
python3 -m pytest tests/
```

27 tests cover storage, exports, and full MCP server workflows.

---

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

Credit: Built by Asdale Dynamics, LLC — beginner-friendly AI education, local-first tools, and practical open-source software for authors, researchers, and small business owners.