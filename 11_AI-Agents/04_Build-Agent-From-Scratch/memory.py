"""Memory.

Short-term memory = the message list of the current task (the LLM sees it every step).
Long-term memory  = facts saved to a JSON file, found again by keyword overlap on later runs.
Real systems use embeddings and a vector database; the idea is the same.
"""
import json
import re
from pathlib import Path


def _words(s: str) -> set[str]:
    return set(re.findall(r"[a-z0-9]{3,}", s.lower()))


class LongTermMemory:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.facts: list[str] = json.loads(self.path.read_text()) if self.path.exists() else []

    def remember(self, fact: str) -> str:
        fact = fact.strip()[:300]                              # keep facts short: they go into every prompt
        if fact and fact not in self.facts:
            self.facts.append(fact)
            self.path.write_text(json.dumps(self.facts, indent=2))
        return f"remembered: {fact}"

    def recall(self, query: str, k: int = 3) -> list[str]:
        q = _words(query)
        scored = sorted(((len(q & _words(f)), f) for f in self.facts), reverse=True)
        return [f for s, f in scored[:k] if s > 0]

    def clear(self) -> None:
        self.facts = []
        self.path.unlink(missing_ok=True)
