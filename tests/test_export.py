"""Tests for GEDCOM and narrative export."""
import json
import os
import tempfile
import pytest

from genealogy_mcp.storage import Source, Person, Event, Citation
from genealogy_mcp.jsonl_store import JSONLStore
from genealogy_mcp.gedcom_export import export_gedcom
from genealogy_mcp.narrative_export import export_narrative_report


@pytest.fixture
def tmp_store():
    tmpdir = tempfile.mkdtemp()
    store = JSONLStore(tmpdir)
    yield store
    import shutil
    shutil.rmtree(tmpdir, ignore_errors=True)


def seed_store(store):
    s = store.add_source(
        "NARA", "T9-0283 p.14B",
        "1880 US Census, Ohio",
        metadata={"year": 1880, "series": "T9"},
    )
    p = store.add_person("John Smith", "M", "1845-01-01", "Ohio", "1920-05-05", "Ohio")
    e = store.add_event(p.id, "Birth", "1845-01-01", "Ohio")
    c = store.add_citation(
        person_id=p.id, event_id=e.id, source_id=s.id,
        claim_text="John Smith born 1845 in Ohio",
        evidence_level="Direct",
        evidence_remark="Listed as son of head of household",
    )
    return s, p, e, c


def test_export_gedcom(tmp_store):
    seed_store(tmp_store)
    out = os.path.join(tmp_store.data_dir, "output.ged")
    export_gedcom(tmp_store, out)
    assert os.path.exists(out)
    content = open(out, encoding="utf-8").read()
    assert "HEAD" in content
    assert "TRLR" in content


def test_export_narrative_report(tmp_store):
    seed_store(tmp_store)
    out = os.path.join(tmp_store.data_dir, "narrative_report.txt")
    export_narrative_report(tmp_store, out)
    assert os.path.exists(out)
    content = open(out, encoding="utf-8").read()
    assert "NARRATIVE REPORT" in content
    assert "John Smith" in content


def test_gedcom_output_format(tmp_store):
    seed_store(tmp_store)
    out = os.path.join(tmp_store.data_dir, "format_test.ged")
    export_gedcom(tmp_store, out)
    content = open(out, encoding="utf-8").read()
    lines = content.strip().split("\n")
    assert lines[0] == "0 HEAD"
    assert lines[-1] == "0 TRLR" or "0 TRLR" in content