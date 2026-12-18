"""Integration tests for the MCP server interface."""
import json
import os
import tempfile
import pytest

from genealogy_mcp.jsonl_store import JSONLStore
from genealogy_mcp.server import handle_stdio


@pytest.fixture
def tmp_store():
    tmpdir = tempfile.mkdtemp()
    store = JSONLStore(tmpdir)
    yield store
    import shutil
    shutil.rmtree(tmpdir, ignore_errors=True)


def call_stdio(store, cmd, **params):
    req = json.dumps({"cmd": cmd, "params": params}) + "\n"
    import sys, io
    old_stdin = sys.stdin
    old_stdout = sys.stdout
    sys.stdin = io.StringIO(req)
    sys.stdout = io.StringIO()
    try:
        handle_stdio(store)
        output = sys.stdout.getvalue()
    finally:
        sys.stdin = old_stdin
        sys.stdout = old_stdout
    return json.loads(output.strip())


def test_add_source_via_stdio(tmp_store):
    resp = call_stdio(tmp_store, "add-source",
                      repository="NARA", call_number="T9-0283 p.14B",
                      citation_text="1880 US Census, Ohio")
    assert resp["error"] is None
    assert resp["result"]["repository"] == "NARA"
    assert resp["result"]["call_number"] == "T9-0283 p.14B"


def test_add_person_via_stdio(tmp_store):
    resp = call_stdio(tmp_store, "add-person",
                      name="John Smith", sex="M",
                      birth_date="1845-01-01", birth_place="Ohio")
    assert resp["error"] is None
    assert resp["result"]["name"] == "John Smith"


def test_add_event_via_stdio(tmp_store):
    p = call_stdio(tmp_store, "add-person", name="John Doe", sex="M")
    pid = p["result"]["id"]
    resp = call_stdio(tmp_store, "add-event",
                      person_id=pid, event_type="Birth",
                      date="1845-01-01", place="Ohio")
    assert resp["error"] is None
    assert resp["result"]["event_type"] == "Birth"


def test_add_citation_via_stdio(tmp_store):
    s = call_stdio(tmp_store, "add-source", repository="NARA",
                   call_number="T9-0283", citation_text="Census")
    sid = s["result"]["id"]
    p = call_stdio(tmp_store, "add-person", name="Jane", sex="F")
    pid = p["result"]["id"]
    resp = call_stdio(tmp_store, "add-citation",
                      person_id=pid, source_id=sid,
                      claim_text="Jane born 1848",
                      evidence_level="Direct",
                      evidence_remark="Census record")
    assert resp["error"] is None
    assert resp["result"]["claim_text"] == "Jane born 1848"
    assert resp["result"]["evidence_level"] == "Direct"


def test_list_via_stdio(tmp_store):
    call_stdio(tmp_store, "add-person", name="Alice", sex="F")
    call_stdio(tmp_store, "add-person", name="Bob", sex="M")
    resp = call_stdio(tmp_store, "list", type="person")
    assert resp["error"] is None
    assert len(resp["result"]) == 2


def test_get_via_stdio(tmp_store):
    p = call_stdio(tmp_store, "add-person", name="Carol", sex="F")
    pid = p["result"]["id"]
    resp = call_stdio(tmp_store, "get", type="person", id=pid)
    assert resp["error"] is None
    assert resp["result"]["name"] == "Carol"


def test_export_gedcom_via_stdio(tmp_store):
    call_stdio(tmp_store, "add-person", name="Test Person", sex="M")
    resp = call_stdio(tmp_store, "export-gedcom")
    assert resp["error"] is None
    assert resp["result"]["path"].endswith("output.ged")


def test_export_narrative_via_stdio(tmp_store):
    call_stdio(tmp_store, "add-person", name="Test Person", sex="M")
    resp = call_stdio(tmp_store, "export-narrative")
    assert resp["error"] is None
    assert resp["result"]["path"].endswith("narrative_report.txt")


def test_search_claim_via_stdio(tmp_store):
    s = call_stdio(tmp_store, "add-source", repository="Repo",
                   call_number="CALL", citation_text="Cite")
    sid = s["result"]["id"]
    call_stdio(tmp_store, "add-citation", source_id=sid,
               claim_text="Person born in Ohio in 1845")
    resp = call_stdio(tmp_store, "search-claim", pattern="Ohio")
    assert resp["error"] is None
    assert len(resp["result"]) == 1


def test_unknown_command(tmp_store):
    resp = call_stdio(tmp_store, "nonexistent-cmd")
    assert resp["error"] is not None


def test_full_workflow(tmp_store):
    src = call_stdio(tmp_store, "add-source",
                     repository="NARA", call_number="T9-0283 p.14B",
                     citation_text="1880 US Census, Ohio")
    sid = src["result"]["id"]

    person = call_stdio(tmp_store, "add-person",
                        name="John Smith", sex="M",
                        birth_date="1845-01-01", birth_place="Ohio",
                        death_date="1920-05-05", death_place="Ohio")
    pid = person["result"]["id"]

    event = call_stdio(tmp_store, "add-event",
                       person_id=pid, event_type="Birth",
                       date="1845-01-01", place="Ohio")
    eid = event["result"]["id"]

    cit = call_stdio(tmp_store, "add-citation",
                     person_id=pid, event_id=eid, source_id=sid,
                     claim_text="John Smith born 1845 in Ohio",
                     evidence_level="Direct",
                     evidence_remark="Census entry")
    cid = cit["result"]["id"]

    # Verify all linked
    got_person = call_stdio(tmp_store, "get", type="person", id=pid)
    assert got_person["result"]["name"] == "John Smith"

    got_cit = call_stdio(tmp_store, "get", type="citation", id=cid)
    assert got_cit["result"]["source_id"] == sid

    list_all = call_stdio(tmp_store, "list")
    assert len(list_all["result"]["persons"]) == 1
    assert len(list_all["result"]["sources"]) == 1
    assert len(list_all["result"]["events"]) == 1
    assert len(list_all["result"]["citations"]) == 1