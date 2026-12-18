import json
import os
import uuid
from pathlib import Path
from typing import List, Optional, Dict, Any
from .storage import Source, Person, Event, Citation


class JSONLStore:
    def __init__(self, data_dir: str):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.sources_file = self.data_dir / "sources.jsonl"
        self.persons_file = self.data_dir / "persons.jsonl"
        self.events_file = self.data_dir / "events.jsonl"
        self.citations_file = self.data_dir / "citations.jsonl"
        self._init_files()

    def _init_files(self):
        for f in [self.sources_file, self.persons_file, self.events_file, self.citations_file]:
            if not f.exists():
                f.touch()

    def _read_all(self, filepath: Path) -> List[Dict[str, Any]]:
        items = []
        if filepath.exists():
            with open(filepath, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        items.append(json.loads(line))
        return items

    def _write_all(self, filepath: Path, items: List[Dict[str, Any]]):
        with open(filepath, "w", encoding="utf-8") as f:
            for item in items:
                f.write(json.dumps(item, ensure_ascii=False) + "\n")

    def _append(self, filepath: Path, item: Dict[str, Any]):
        with open(filepath, "a", encoding="utf-8") as f:
            f.write(json.dumps(item, ensure_ascii=False) + "\n")

    def _update(self, filepath: Path, id_key: str, item_id: str, item_dict: Dict[str, Any]) -> bool:
        items = self._read_all(filepath)
        for i, item in enumerate(items):
            if item.get(id_key) == item_id:
                items[i] = item_dict
                self._write_all(filepath, items)
                return True
        return False

    def _delete(self, filepath: Path, id_key: str, item_id: str) -> bool:
        items = self._read_all(filepath)
        filtered = [item for item in items if item.get(id_key) != item_id]
        if len(filtered) != len(items):
            self._write_all(filepath, filtered)
            return True
        return False

    def generate_id(self) -> str:
        return str(uuid.uuid4())[:8]

    # Sources
    def add_source(self, repository: str, call_number: str, citation_text: str, metadata: Optional[Dict] = None) -> Source:
        source_id = self.generate_id()
        source = Source(source_id, repository, call_number, citation_text, metadata)
        self._append(self.sources_file, source.to_dict())
        return source

    def get_source(self, source_id: str) -> Optional[Source]:
        for item in self._read_all(self.sources_file):
            if item["id"] == source_id:
                return Source.from_dict(item)
        return None

    def list_sources(self) -> List[Source]:
        return [Source.from_dict(item) for item in self._read_all(self.sources_file)]

    def update_source(self, source: Source) -> bool:
        return self._update(self.sources_file, "id", source.id, source.to_dict())

    def delete_source(self, source_id: str) -> bool:
        return self._delete(self.sources_file, "id", source_id)

    # Persons
    def add_person(self, name: str, sex: str = "U", birth_date: Optional[str] = None,
                   birth_place: Optional[str] = None, death_date: Optional[str] = None,
                   death_place: Optional[str] = None, sources: Optional[List[str]] = None) -> Person:
        person_id = self.generate_id()
        person = Person(person_id, name, sex, birth_date, birth_place, death_date, death_place, sources)
        self._append(self.persons_file, person.to_dict())
        return person

    def get_person(self, person_id: str) -> Optional[Person]:
        for item in self._read_all(self.persons_file):
            if item["id"] == person_id:
                return Person.from_dict(item)
        return None

    def list_persons(self) -> List[Person]:
        return [Person.from_dict(item) for item in self._read_all(self.persons_file)]

    def update_person(self, person: Person) -> bool:
        return self._update(self.persons_file, "id", person.id, person.to_dict())

    def delete_person(self, person_id: str) -> bool:
        return self._delete(self.persons_file, "id", person_id)

    # Events
    def add_event(self, person_id: str, event_type: str, date: Optional[str] = None,
                  place: Optional[str] = None, sources: Optional[List[str]] = None) -> Event:
        event_id = self.generate_id()
        event = Event(event_id, person_id, event_type, date, place, sources)
        self._append(self.events_file, event.to_dict())
        return event

    def get_event(self, event_id: str) -> Optional[Event]:
        for item in self._read_all(self.events_file):
            if item["id"] == event_id:
                return Event.from_dict(item)
        return None

    def list_events(self, person_id: Optional[str] = None) -> List[Event]:
        events = [Event.from_dict(item) for item in self._read_all(self.events_file)]
        if person_id:
            events = [e for e in events if e.person_id == person_id]
        return events

    def update_event(self, event: Event) -> bool:
        return self._update(self.events_file, "id", event.id, event.to_dict())

    def delete_event(self, event_id: str) -> bool:
        return self._delete(self.events_file, "id", event_id)

    # Citations
    def add_citation(self, person_id: Optional[str] = None, event_id: Optional[str] = None,
                     source_id: Optional[str] = None, claim_text: str = "",
                     evidence_level: str = "", evidence_remark: str = "",
                     metadata: Optional[Dict] = None) -> Citation:
        citation_id = self.generate_id()
        citation = Citation(citation_id, person_id, event_id, source_id, claim_text,
                            evidence_level, evidence_remark, metadata)
        self._append(self.citations_file, citation.to_dict())
        return citation

    def get_citation(self, citation_id: str) -> Optional[Citation]:
        for item in self._read_all(self.citations_file):
            if item["id"] == citation_id:
                return Citation.from_dict(item)
        return None

    def list_citations(self, person_id: Optional[str] = None, event_id: Optional[str] = None,
                       source_id: Optional[str] = None) -> List[Citation]:
        citations = [Citation.from_dict(item) for item in self._read_all(self.citations_file)]
        if person_id:
            citations = [c for c in citations if c.person_id == person_id]
        if event_id:
            citations = [c for c in citations if c.event_id == event_id]
        if source_id:
            citations = [c for c in citations if c.source_id == source_id]
        return citations

    def update_citation(self, citation: Citation) -> bool:
        return self._update(self.citations_file, "id", citation.id, citation.to_dict())

    def delete_citation(self, citation_id: str) -> bool:
        return self._delete(self.citations_file, "id", citation_id)

    # Export helpers
    def get_all_data(self) -> Dict[str, List]:
        return {
            "sources": self.list_sources(),
            "persons": self.list_persons(),
            "events": self.list_events(),
            "citations": self.list_citations(),
        }