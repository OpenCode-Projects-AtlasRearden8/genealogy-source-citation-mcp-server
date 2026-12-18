class Source:
    def __init__(self, id, repository, call_number, citation_text, metadata=None):
        self.id = id
        self.repository = repository
        self.call_number = call_number
        self.citation_text = citation_text
        self.metadata = metadata or {}

    def to_dict(self):
        return {
            "id": self.id,
            "repository": self.repository,
            "call_number": self.call_number,
            "citation_text": self.citation_text,
            "metadata": self.metadata,
        }

    @staticmethod
    def from_dict(d):
        return Source(d["id"], d["repository"], d["call_number"], d["citation_text"], d.get("metadata"))


class Person:
    def __init__(self, id, name, sex="U", birth_date=None, birth_place=None, death_date=None, death_place=None, sources=None):
        self.id = id
        self.name = name
        self.sex = sex
        self.birth_date = birth_date
        self.birth_place = birth_place
        self.death_date = death_date
        self.death_place = death_place
        self.sources = sources or []

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "sex": self.sex,
            "birth_date": self.birth_date,
            "birth_place": self.birth_place,
            "death_date": self.death_date,
            "death_place": self.death_place,
            "sources": self.sources,
        }

    @staticmethod
    def from_dict(d):
        p = Person(d["id"], d["name"], sex=d.get("sex", "U"),
                   birth_date=d.get("birth_date"), birth_place=d.get("birth_place"),
                   death_date=d.get("death_date"), death_place=d.get("death_place"),
                   sources=d.get("sources", []))
        return p


class Event:
    def __init__(self, id, person_id, event_type, date=None, place=None, sources=None):
        self.id = id
        self.person_id = person_id
        self.event_type = event_type
        self.date = date
        self.place = place
        self.sources = sources or []

    def to_dict(self):
        return {
            "id": self.id,
            "person_id": self.person_id,
            "event_type": self.event_type,
            "date": self.date,
            "place": self.place,
            "sources": self.sources,
        }

    @staticmethod
    def from_dict(d):
        e = Event(d["id"], d["person_id"], event_type=d["event_type"],
                  date=d.get("date"), place=d.get("place"),
                  sources=d.get("sources", []))
        return e


class Citation:
    def __init__(self, id, person_id=None, event_id=None, source_id=None, claim_text="", evidence_level="", evidence_remark="", metadata=None):
        self.id = id
        self.person_id = person_id
        self.event_id = event_id
        self.source_id = source_id
        self.claim_text = claim_text
        self.evidence_level = evidence_level
        self.evidence_remark = evidence_remark
        self.metadata = metadata or {}

    def to_dict(self):
        return {
            "id": self.id,
            "person_id": self.person_id,
            "event_id": self.event_id,
            "source_id": self.source_id,
            "claim_text": self.claim_text,
            "evidence_level": self.evidence_level,
            "evidence_remark": self.evidence_remark,
            "metadata": self.metadata,
        }

    @staticmethod
    def from_dict(d):
        c = Citation(d["id"], person_id=d.get("person_id"), event_id=d.get("event_id"),
                     source_id=d.get("source_id"), claim_text=d.get("claim_text", ""),
                     evidence_level=d.get("evidence_level", ""), evidence_remark=d.get("evidence_remark", ""),
                     metadata=d.get("metadata", {}))
        return c