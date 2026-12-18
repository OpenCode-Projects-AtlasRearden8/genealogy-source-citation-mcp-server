from pathlib import Path
from typing import List, Dict, Any
from .jsonl_store import JSONLStore, Person, Event, Citation, Source


def export_narrative_report(store: JSONLStore, output_path: str) -> str:
    persons = store.list_persons()
    events = store.list_events()
    citations = store.list_citations()
    sources = store.list_sources()

    person_map: Dict[str, Person] = {p.id: p for p in persons}

    lines: List[str] = []
    lines.append("=" * 72)
    lines.append("NARRATIVE REPORT — Evidence-Based Family Tree")
    lines.append(f"Generated: {__import__('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append("=" * 72)
    lines.append("")

    for p in persons:
        lines.append(f"Person: {p.name}")
        if p.sex and p.sex != "U":
            lines.append(f"  Sex: {p.sex}")
        if p.birth_date:
            lines.append(f"  Born: {p.birth_date}" + (f" at {p.birth_place}" if p.birth_place else ""))
        if p.death_date:
            lines.append(f"  Died: {p.death_date}" + (f" at {p.death_place}" if p.death_place else ""))
        lines.append("")

        relevant_events = [e for e in events if e.person_id == p.id]
        if relevant_events:
            lines.append("  Events & Evidence:")
            for e in relevant_events:
                lines.append(f"    - {e.event_type}" + (f" on {e.date}" if e.date else "") + (
                                   f" at {e.place}" if e.place else ""))
                src_ids = [s for s in e.sources]
                for src_id in src_ids:
                    src = store.get_source(src_id)
                    if src:
                        lines.append(f"      Source: {src.repository}, Call#: {src.call_number}")
                        lines.append(f"        Citation: {src.citation_text}")
                rel_citations = [c for c in citations if c.person_id == p.id or c.event_id == e.id]
                for rc in rel_citations:
                    lines.append(f"        Claim: {rc.claim_text}")
                    if rc.evidence_level:
                        lines.append(f"        Evidence: {rc.evidence_level}")
                    if rc.evidence_remark:
                        lines.append(f"        Remark: {rc.evidence_remark}")
        lines.append("")

    for c in citations:
        lines.append(f"Citation [{c.id}]:")
        if c.claim_text:
            lines.append(f"  Claim: {c.claim_text}")
        if c.evidence_level:
            lines.append(f"  Evidence Level: {c.evidence_level}")
        if c.evidence_remark:
            lines.append(f"  Remark: {c.evidence_remark}")
        if c.source_id:
            src = store.get_source(c.source_id)
            if src:
                lines.append(f"  Source: {src.repository}, Call#: {src.call_number}")
        lines.append("")

    lines.append("=" * 72)
    lines.append("Sources referenced:")
    lines.append("=" * 72)
    for s in sources:
        lines.append(f"  [{s.id}] {s.repository} — {s.call_number}")
        if s.citation_text:
            lines.append(f"      Citation: {s.citation_text}")
    lines.append("=" * 72)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return output_path