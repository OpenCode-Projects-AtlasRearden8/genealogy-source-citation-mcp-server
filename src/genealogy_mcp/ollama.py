import os
import json
import urllib.request
import urllib.error
from typing import Optional, Dict, Any, List
from .jsonl_store import JSONLStore


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434", model: str = "llama3.1:8b"):
        self.base_url = base_url.rstrip("/")
        self.model = model

    def _request(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.URLError as e:
            return {"error": f"Connection failed: {e}"}
        except json.JSONDecodeError as e:
            return {"error": f"Invalid response: {e}"}

    def generate(self, prompt: str, system: Optional[str] = None, temperature: float = 0.3) -> str:
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": temperature}
        }
        if system:
            payload["system"] = system
        result = self._request("/api/generate", payload)
        if "error" in result:
            return f"[Error: {result['error']}]"
        return result.get("response", "").strip()


def draft_proof_argument(store: JSONLStore, client: Optional[OllamaClient] = None) -> str:
    if client is None:
        base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        model = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
        client = OllamaClient(base_url, model)

    persons = store.list_persons()
    events = store.list_events()
    citations = store.list_citations()
    sources = store.list_sources()

    context_parts = []
    context_parts.append("=== Genealogy Evidence Context ===")
    for p in persons:
        context_parts.append(f"\nPerson: {p.name} (ID: {p.id})")
        if p.birth_date:
            context_parts.append(f"  Born: {p.birth_date}" + (f" at {p.birth_place}" if p.birth_place else ""))
        if p.death_date:
            context_parts.append(f"  Died: {p.death_date}" + (f" at {p.death_place}" if p.death_place else ""))

        p_events = [e for e in events if e.person_id == p.id]
        for e in p_events:
            context_parts.append(f"  Event: {e.event_type}" + (f" on {e.date}" if e.date else "") +
                                 (f" at {e.place}" if e.place else ""))

    context_parts.append("\n=== Citations & Evidence Claims ===")
    for c in citations:
        claim = f"  Claim: {c.claim_text}"
        if c.evidence_level:
            claim += f" [Evidence: {c.evidence_level}]"
        if c.evidence_remark:
            claim += f" [Remark: {c.evidence_remark}]"
        if c.source_id:
            src = store.get_source(c.source_id)
            if src:
                claim += f" [Source: {src.repository}, Call#: {src.call_number}]"
        context_parts.append(claim)

    context_parts.append("\n=== Sources ===")
    for s in sources:
        context_parts.append(f"  [{s.id}] {s.repository} — Call#: {s.call_number}")
        context_parts.append(f"      Citation: {s.citation_text}")

    context = "\n".join(context_parts)

    system_prompt = (
        "You are a professional genealogist writing a proof argument following the "
        "Genealogical Proof Standard (GPS). Write a clear, structured proof argument "
        "that evaluates the evidence for each claim, resolves conflicts, and reaches "
        "a well-reasoned conclusion. Use the provided evidence claims and sources. "
        "Format with clear sections: Research Question, Evidence Summary, Analysis, "
        "Resolution of Conflicts, Conclusion."
    )

    prompt = (
        f"Based on the following genealogical evidence, write a proof argument:\n\n"
        f"{context}\n\n"
        f"Write a complete proof argument following GPS standards."
    )

    return client.generate(prompt, system=system_prompt)


def draft_proof_for_person(store: JSONLStore, person_id: str,
                           client: Optional[OllamaClient] = None) -> str:
    if client is None:
        base_url = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
        model = os.environ.get("OLLAMA_MODEL", "llama3.1:8b")
        client = OllamaClient(base_url, model)

    person = store.get_person(person_id)
    if not person:
        return f"Person {person_id} not found."

    events = [e for e in store.list_events() if e.person_id == person_id]
    citations = [c for c in store.list_citations() if c.person_id == person_id]
    sources = store.list_sources()

    context_parts = [f"=== Proof Argument for {person.name} (ID: {person.id}) ==="]
    if person.birth_date:
        context_parts.append(f"Born: {person.birth_date}" + (f" at {person.birth_place}" if person.birth_place else ""))
    if person.death_date:
        context_parts.append(f"Died: {person.death_date}" + (f" at {person.death_place}" if person.death_place else ""))

    context_parts.append("\nEvents:")
    for e in events:
        context_parts.append(f"  - {e.event_type}" + (f" on {e.date}" if e.date else "") +
                             (f" at {e.place}" if e.place else ""))

    context_parts.append("\nCitations:")
    for c in citations:
        claim = f"  - {c.claim_text}"
        if c.evidence_level:
            claim += f" [Evidence: {c.evidence_level}]"
        if c.evidence_remark:
            claim += f" [Remark: {c.evidence_remark}]"
        if c.source_id:
            src = store.get_source(c.source_id)
            if src:
                claim += f" [Source: {src.repository}, Call#: {src.call_number}]"
        context_parts.append(claim)

    context_parts.append("\nSources:")
    for s in sources:
        context_parts.append(f"  [{s.id}] {s.repository} — Call#: {s.call_number}")
        context_parts.append(f"      Citation: {s.citation_text}")

    context = "\n".join(context_parts)

    system_prompt = (
        "You are a professional genealogist writing a focused proof argument for "
        "one individual, following the Genealogical Proof Standard. Evaluate the "
        "evidence for this person's vital events and relationships. Format with: "
        "Research Question, Evidence Summary, Analysis, Resolution of Conflicts, Conclusion."
    )

    prompt = (
        f"Write a proof argument for this individual based on the evidence:\n\n"
        f"{context}\n\n"
        f"Follow GPS standards. Be specific about what the evidence does/doesn't prove."
    )

    return client.generate(prompt, system=system_prompt)