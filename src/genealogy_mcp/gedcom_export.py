import json
from pathlib import Path
from typing import List, Optional
from .jsonl_store import JSONLStore, Source, Person, Event, Citation


def gedcom_level_map(event_type: str) -> int:
    return 0


def export_gedcom(store: JSONLStore, output_path: str) -> str:
    persons = store.list_persons()
    events = store.list_events()
    citations = store.list_citations()
    sources = store.list_sources()

    lines = []
    lines.append("0 HEAD")
    lines.append("1 CHAR UTF8")
    lines.append("0 @SUBM@ SUBM")
    lines.append("1 NAME Asdale Dynamics")
    lines.append("0 @CEM@ CEM")
    lines.append("1 SOURCE")

    pid_index = {}
    for p in persons:
        pid = p.id
        pid_index[pid] = p
        lines.append(f"0 @I{p.id}@ INDI")
        if p.name:
            lines.append(f"1 NAME {p.name}")
        if p.sex and p.sex != "U":
            lines.append(f"1 SEX {p.sex}")
        if p.birth_date:
            lines.append(f"1 BIRT")
            lines.append(f"2 DATE {p.birth_date}")
            if p.birth_place:
                lines.append(f"2 PLAC {p.birth_place}")
        if p.death_date:
            lines.append(f"1 DEAT")
            lines.append(f"2 DATE {p.death_date}")
            if p.death_place:
                lines.append(f"2 PLAC {p.death_place}")

    for pid, p in pid_index.items():
        for src_id in p.sources:
            src = store.get_source(src_id)
            if src:
                lines.append(f"0 @{src.id}@ SOUR")
                lines.append(f"1 REPO {src.repository}")
                if src.call_number:
                    lines.append(f"1 CALL {src.call_number}")
                if src.citation_text:
                    lines.append(f"1 NOTE {src.citation_text}")

    for e in events:
        lines.append(f"0 @{e.id}@ EVEN")
        if e.event_type:
            lines.append(f"1 TYPE {e.event_type}")
        if e.date:
            lines.append(f"1 DATE {e.date}")
        if e.place:
            lines.append(f"1 PLAC {e.place}")
        lines.append(f"1 SOUR")
        for src_id in e.sources:
            src = store.get_source(src_id)
            if src:
                lines.append(f"0 @{src.id}@ SOUR")

    lines.append("0 TRLR")
    lines.append("1 SOURCE")

    for c in citations:
        lines.append(f"0 @{c.id}@ REF")
        if c.person_id:
            lines.append(f"1 PIDI {c.person_id}")
        if c.event_id:
            lines.append(f"1 EVID {c.event_id}")
        if c.source_id:
            src = store.get_source(c.source_id)
            if src:
                lines.append(f"0 @{src.id}@ SOUR")
        if c.claim_text:
            lines.append(f"1 CLAI {c.claim_text}")
        if c.evidence_level:
            lines.append(f"1 EVID {c.evidence_level}")
        if c.evidence_remark:
            lines.append(f"1 NOTE {c.evidence_remark}")

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return output_path