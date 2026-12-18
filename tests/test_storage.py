"""Tests for schema validation and JSONL storage layer."""
import json
import os
import tempfile
import pytest

from genealogy_mcp.storage import Source, Person, Event, Citation
from genealogy_mcp.jsonl_store import JSONLStore


@pytest.fixture
def tmp_store():
    tmpdir = tempfile.mkdtemp()
    store = JSONLStore(tmpdir)
    yield store
    import shutil
    shutil.rmtree(tmpdir, ignore_errors=True)


def test_add_and_get_source(tmp_store):
    src = tmp_store.add_source(
        repository="NARA",
        call_number="T9-0283 p.14B",
        citation_text="1880 US Census, Ohio",
        metadata={"year": 1880},
    )
    assert src.id is not None
    got = tmp_store.get_source(src.id)
    assert got is not None
    assert got.repository == "NARA"
    assert got.call_number == "T9-0283 p.14B"
    assert got.citation_text == "1880 US Census, Ohio"
    assert got.metadata == {"year": 1880}


def test_list_sources(tmp_store):
    tmp_store.add_source("Repo A", "CALL1", "Citation 1")
    tmp_store.add_source("Repo B", "CALL2", "Citation 2")
    items = tmp_store.list_sources()
    assert len(items) == 2


def test_update_source(tmp_store):
    src = tmp_store.add_source("Repo", "CALL", "Cite")
    src.citation_text = "Updated citation"
    assert tmp_store.update_source(src)
    got = tmp_store.get_source(src.id)
    assert got.citation_text == "Updated citation"


def test_delete_source(tmp_store):
    src = tmp_store.add_source("Repo", "CALL", "Cite")
    assert tmp_store.delete_source(src.id)
    assert tmp_store.get_source(src.id) is None


def test_add_and_get_person(tmp_store):
    p = tmp_store.add_person(
        name="John Smith", sex="M", birth_date="1845-01-01", birth_place="Ohio",
        death_date="1920-05-05", death_place="Ohio",
    )
    assert p.id is not None
    got = tmp_store.get_person(p.id)
    assert got is not None
    assert got.name == "John Smith"
    assert got.sex == "M"


def test_list_persons(tmp_store):
    tmp_store.add_person("Alice", "F")
    tmp_store.add_person("Bob", "M")
    items = tmp_store.list_persons()
    assert len(items) == 2


def test_add_event(tmp_store):
    p = tmp_store.add_person("John Doe", "M")
    e = tmp_store.add_event(p.id, "Birth", "1845-01-01", "Ohio")
    assert e.id is not None
    assert e.person_id == p.id
    assert e.event_type == "Birth"


def test_list_events_by_person(tmp_store):
    p = tmp_store.add_person("John Doe", "M")
    tmp_store.add_event(p.id, "Birth", "1845-01-01", "Ohio")
    tmp_store.add_event(p.id, "Death", "1920-01-01", "Ohio")
    events = tmp_store.list_events(p.id)
    assert len(events) == 2


def test_add_and_get_citation(tmp_store):
    p = tmp_store.add_person("John Doe", "M")
    s = tmp_store.add_source("NARA", "T9-0283", "1880 Census")
    c = tmp_store.add_citation(
        person_id=p.id, event_id=None, source_id=s.id,
        claim_text="John born 1845", evidence_level="Direct",
        evidence_remark="Multiple sources agree",
    )
    assert c.id is not None
    got = tmp_store.get_citation(c.id)
    assert got is not None
    assert got.claim_text == "John born 1845"
    assert got.evidence_level == "Direct"
    assert got.source_id == s.id


def test_list_citations_by_source(tmp_store):
    s = tmp_store.add_source("NARA", "T9-0283", "1880 Census")
    p1 = tmp_store.add_person("Alice", "F")
    p2 = tmp_store.add_person("Bob", "M")
    tmp_store.add_citation(person_id=p1.id, source_id=s.id, claim_text="Alice born 1845")
    tmp_store.add_citation(person_id=p2.id, source_id=s.id, claim_text="Bob born 1848")
    citations = tmp_store.list_citations(source_id=s.id)
    assert len(citations) == 2


def test_delete_citation(tmp_store):
    c = tmp_store.add_citation(source_id="test", claim_text="test claim")
    assert tmp_store.delete_citation(c.id)
    assert tmp_store.get_citation(c.id) is None


def test_get_all_data(tmp_store):
    tmp_store.add_source("Repo", "CALL", "Cite")
    tmp_store.add_person("Person", "M")
    tmp_store.add_event("person_id", "Birth")
    tmp_store.add_citation(source_id="src_id", claim_text="claim")
    data = tmp_store.get_all_data()
    assert len(data["sources"]) == 1
    assert len(data["persons"]) == 1
    assert len(data["events"]) == 1
    assert len(data["citations"]) == 1


def test_storage_roundtrip(tmp_store):
    src = tmp_store.add_source("Repo", "CALL", "Cite")
    p = tmp_store.add_person("Person", "F")
    e = tmp_store.add_event(p.id, "Birth", "1845-01-01", "Ohio")
    c = tmp_store.add_citation(p.id, e.id, src.id, "Born 1845", "Direct", "Census")

    # Re-open store from same dir
    store2 = JSONLStore(tmp_store.data_dir)
    got_src = store2.get_source(src.id)
    got_p = store2.get_person(p.id)
    got_e = store2.get_event(e.id)
    got_c = store2.get_citation(c.id)

    assert got_src.repository == "Repo"
    assert got_p.name == "Person"
    assert got_e.event_type == "Birth"
    assert got_c.claim_text == "Born 1845"
    assert got_c.evidence_level == "Direct"