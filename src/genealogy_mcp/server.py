import json
import sys
import os
from pathlib import Path
from typing import Optional, Dict, Any
import argparse

from .jsonl_store import JSONLStore
from .gedcom_export import export_gedcom
from .narrative_export import export_narrative_report
from .ollama import OllamaClient, draft_proof_argument, draft_proof_for_person


def build_parser():
    parser = argparse.ArgumentParser(
        prog="genealogy-mcp",
        description="Local stdio MCP server for evidence-based family trees with layered source citations",
    )
    sub = parser.add_subparsers(dest="command")

    # add-source
    p_add_src = sub.add_parser("add-source", help="Add a source with repository, call number, and citation text")
    p_add_src.add_argument("--repository", required=True, help="Repository name (e.g., NARA, Findmypast)")
    p_add_src.add_argument("--call-number", required=True, help="Call number or reference (e.g., T9-0283, p.14B)")
    p_add_src.add_argument("--citation-text", required=True, help="Full citation text")
    p_add_src.add_argument("--metadata", help="Optional JSON metadata")

    # add-person
    p_add_person = sub.add_parser("add-person", help="Add a person to the tree")
    p_add_person.add_argument("--name", required=True, help="Full name")
    p_add_person.add_argument("--sex", default="U", help="Sex (M/F/U)")
    p_add_person.add_argument("--birth-date", help="Birth date (YYYY-MM-DD)")
    p_add_person.add_argument("--birth-place", help="Birth place")
    p_add_person.add_argument("--death-date", help="Death date (YYYY-MM-DD)")
    p_add_person.add_argument("--death-place", help="Death place")

    # add-event
    p_add_event = sub.add_parser("add-event", help="Add an event linked to a person")
    p_add_event.add_argument("--person-id", required=True, help="Person ID")
    p_add_event.add_argument("--event-type", required=True, help="Event type (e.g., Birth, Marriage, Death)")
    p_add_event.add_argument("--date", help="Date (YYYY-MM-DD)")
    p_add_event.add_argument("--place", help="Place")

    # add-citation
    p_add_cit = sub.add_parser("add-citation", help="Add a citation/evidence claim linking person/event to source")
    p_add_cit.add_argument("--person-id", help="Person ID")
    p_add_cit.add_argument("--event-id", help="Event ID")
    p_add_cit.add_argument("--source-id", required=True, help="Source ID")
    p_add_cit.add_argument("--claim-text", help="Evidence claim text")
    p_add_cit.add_argument("--evidence-level", help="Evidence level (e.g., Direct, Indirect, Negative)")
    p_add_cit.add_argument("--evidence-remark", help="Additional evidence remark")

    # export-gedcom
    sub.add_parser("export-gedcom", help="Export GEDCOM 5.5.1 file")

    # export-narrative
    sub.add_parser("export-narrative", help="Export narrative report")

    # list
    sub.add_parser("list", help="List all records")

    # get
    p_get = sub.add_parser("get", help="Get a specific record")
    p_get.add_argument("--type", required=True, choices=["source", "person", "event", "citation"], help="Record type")
    p_get.add_argument("--id", required=True, help="Record ID")

    # search-by-claim
    sub.add_parser("search-claim", help="Search citations by claim text pattern")

    # draft-proof
    p_proof = sub.add_parser("draft-proof", help="Draft proof argument using Ollama")
    p_proof.add_argument("--person-id", help="Person ID (if not specified, drafts for whole tree)")
    p_proof.add_argument("--base-url", help="Ollama base URL (default: http://localhost:11434)")
    p_proof.add_argument("--model", help="Ollama model (default: llama3.1:8b)")

    return parser


def _normalize_params(params: Dict[str, Any]) -> Dict[str, Any]:
        """Convert hyphenated arg keys to underscores for JSON compatibility."""
        normalized = {}
        for k, v in params.items():
            nk = k.replace("-", "_")
            normalized[nk] = v
        return normalized


def handle_stdio(store: JSONLStore):
    parser = build_parser()
    data = None
    if not sys.stdin.isatty():
        try:
            data = sys.stdin.read()
        except Exception:
            data = None

    if data:
        try:
            req = json.loads(data)
            cmd = req.get("cmd", "")
            params = _normalize_params(req.get("params", {}))
        except json.JSONDecodeError:
            cmd = ""
            params = {}
    else:
        cmd = parser.parse_args(sys.argv[1:]).command if sys.argv[1:] else None
        params = _normalize_params(vars(parser.parse_args(sys.argv[1:]))) if sys.argv[1:] else {}

    if not cmd and sys.argv[1:]:
        cmd = sys.argv[1]
        params = {k: v for k, v in vars(parser.parse_args(sys.argv[1:])).items() if v is not None}

    response: Dict[str, Any] = {"error": None, "result": None}

    try:
        if cmd == "add-source":
            repo = params.get("repository", "")
            callnum = params.get("call_number", "")
            ctext = params.get("citation_text", "")
            meta = json.loads(params.get("metadata", "{}")) if params.get("metadata") else None
            src = store.add_source(repository=repo, call_number=callnum, citation_text=ctext, metadata=meta)
            response["result"] = {"id": src.id, "repository": src.repository, "call_number": src.call_number,
                                  "citation_text": src.citation_text}

        elif cmd == "add-person":
            name = params.get("name", "")
            sex = params.get("sex", "U")
            bd = params.get("birth_date")
            bp = params.get("birth_place")
            dd = params.get("death_date")
            dp = params.get("death_place")
            sources = json.loads(params.get("sources", "[]")) if params.get("sources") else None
            p = store.add_person(name, sex, bd, bp, dd, dp, sources)
            response["result"] = {"id": p.id, "name": p.name, "sex": p.sex,
                                  "birth_date": p.birth_date, "birth_place": p.birth_place,
                                  "death_date": p.death_date, "death_place": p.death_place}

        elif cmd == "add-event":
            eid = params.get("event_type", "")
            pid = params.get("person_id", "")
            date = params.get("date")
            place = params.get("place")
            event = store.add_event(pid, eid, date, place)
            response["result"] = {"id": event.id, "person_id": event.person_id,
                                  "event_type": event.event_type, "date": event.date,
                                  "place": event.place}

        elif cmd == "add-citation":
            pid = params.get("person_id")
            eid = params.get("event-id")
            sid = params.get("source_id", "")
            claim = params.get("claim_text", "")
            el = params.get("evidence_level", "")
            er = params.get("evidence_remark", "")
            cit = store.add_citation(pid, eid, sid, claim, el, er)
            response["result"] = {"id": cit.id, "person_id": cit.person_id,
                                  "event_id": cit.event_id, "source_id": cit.source_id,
                                  "claim_text": cit.claim_text, "evidence_level": cit.evidence_level,
                                  "evidence_remark": cit.evidence_remark}

        elif cmd == "export-gedcom":
            out = store.data_dir / "output.ged"
            export_gedcom(store, str(out))
            response["result"] = {"path": str(out)}

        elif cmd == "export-narrative":
            out = store.data_dir / "narrative_report.txt"
            export_narrative_report(store, str(out))
            response["result"] = {"path": str(out)}

        elif cmd == "list":
            t = params.get("type", "all")
            if t == "source":
                items = store.list_sources()
                response["result"] = [{"id": i.id, "repository": i.repository,
                                       "call_number": i.call_number, "citation_text": i.citation_text}
                                      for i in items]
            elif t == "person":
                items = store.list_persons()
                response["result"] = [{"id": i.id, "name": i.name, "sex": i.sex,
                                       "birth_date": i.birth_date, "birth_place": i.birth_place,
                                       "death_date": i.death_date, "death_place": i.death_place}
                                      for i in items]
            elif t == "event":
                items = store.list_events()
                response["result"] = [{"id": i.id, "person_id": i.person_id,
                                       "event_type": i.event_type, "date": i.date,
                                       "place": i.place} for i in items]
            elif t == "citation":
                items = store.list_citations()
                response["result"] = [{"id": i.id, "person_id": i.person_id,
                                       "event_id": i.event_id, "source_id": i.source_id,
                                       "claim_text": i.claim_text, "evidence_level": i.evidence_level,
                                       "evidence_remark": i.evidence_remark} for i in items]
            else:
                all_data = store.get_all_data()
                response["result"] = {
                    "sources": [{"id": i.id, "repository": i.repository,
                                 "call_number": i.call_number, "citation_text": i.citation_text}
                                for i in all_data["sources"]],
                    "persons": [{"id": i.id, "name": i.name, "sex": i.sex,
                                 "birth_date": i.birth_date, "birth_place": i.birth_place,
                                 "death_date": i.death_date, "death_place": i.death_place}
                                for i in all_data["persons"]],
                    "events": [{"id": i.id, "person_id": i.person_id,
                                "event_type": i.event_type, "date": i.date,
                                "place": i.place} for i in all_data["events"]],
                    "citations": [{"id": i.id, "person_id": i.person_id,
                                   "event_id": i.event_id, "source_id": i.source_id,
                                   "claim_text": i.claim_text, "evidence_level": i.evidence_level,
                                   "evidence_remark": i.evidence_remark} for i in all_data["citations"]],
                }

        elif cmd == "get":
            rtype = params.get("type", "")
            rid = params.get("id", "")
            if rtype == "source":
                item = store.get_source(rid)
                response["result"] = {"id": item.id, "repository": item.repository,
                                      "call_number": item.call_number, "citation_text": item.citation_text,
                                      "metadata": item.metadata} if item else {"error": "not found"}
            elif rtype == "person":
                item = store.get_person(rid)
                response["result"] = {"id": item.id, "name": item.name, "sex": item.sex,
                                      "birth_date": item.birth_date, "birth_place": item.birth_place,
                                      "death_date": item.death_date, "death_place": item.death_place,
                                      "sources": item.sources} if item else {"error": "not found"}
            elif rtype == "event":
                item = store.get_event(rid)
                response["result"] = {"id": item.id, "person_id": item.person_id,
                                      "event_type": item.event_type, "date": item.date,
                                      "place": item.place, "sources": item.sources} if item else {"error": "not found"}
            elif rtype == "citation":
                item = store.get_citation(rid)
                response["result"] = {"id": item.id, "person_id": item.person_id,
                                      "event_id": item.event_id, "source_id": item.source_id,
                                      "claim_text": item.claim_text, "evidence_level": item.evidence_level,
                                      "evidence_remark": item.evidence_remark} if item else {"error": "not found"}
            else:
                response["error"] = "invalid type"

        elif cmd == "search-claim":
            pattern = params.get("pattern", "")
            items = store.list_citations()
            matches = [{"id": c.id, "person_id": c.person_id, "event_id": c.event_id,
                        "source_id": c.source_id, "claim_text": c.claim_text,
                        "evidence_level": c.evidence_level, "evidence_remark": c.evidence_remark}
                       for c in items if pattern.lower() in c.claim_text.lower()]
            response["result"] = matches

        elif cmd == "draft-proof":
            pid = params.get("person_id")
            base_url = params.get("base_url", "http://localhost:11434")
            model = params.get("model", "llama3.1:8b")
            client = OllamaClient(base_url, model)
            if pid:
                proof = draft_proof_for_person(store, pid, client)
            else:
                proof = draft_proof_argument(store, client)
            response["result"] = {"proof_argument": proof}

        else:
            response["error"] = f"Unknown command: {cmd}"

    except Exception as e:
        response["error"] = str(e)

    print(json.dumps(response), flush=True)


def main():
    data_dir = str(Path(__file__).parent.parent / "data")
    store = JSONLStore(data_dir)
    handle_stdio(store)


if __name__ == "__main__":
    main()