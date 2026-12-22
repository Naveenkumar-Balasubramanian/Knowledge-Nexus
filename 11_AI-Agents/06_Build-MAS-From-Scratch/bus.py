"""The message bus: the only way agents talk to each other.

Every message is signed by its sender (HMAC-SHA256 with that agent's own key). Before delivery the bus checks:
  1. sender registered?          (no unknown agents)
  2. signature valid?            (no spoofing "I am the Reviewer", no tampering on the way)
  3. message id never seen?      (no replay of an old "approved" message)
  4. not too old?                (stale messages are dropped)
  5. role allowed to send this kind of message?   (only the Reviewer may send a verdict)
Every message, delivered or rejected, goes into the transcript: the audit trail.
"""
import hashlib
import hmac
import itertools
import json
import os
import time
from collections import deque
from dataclasses import asdict, dataclass, field

# Which message kinds each role may send (least privilege).
ACL = {
    "coordinator": {"task", "final"},
    "analyst": {"findings", "vote"},
    "intel": {"intel"},
    "reporter": {"report"},
    "reviewer": {"verdict"},
}
MAX_AGE_S = 30.0
_ids = itertools.count(1)


@dataclass
class Message:
    sender: str
    to: str
    kind: str
    content: dict
    id: str = field(default_factory=lambda: f"m{next(_ids)}")
    ts: float = field(default_factory=time.time)
    sig: str = ""

    def body(self) -> bytes:
        d = asdict(self)
        d.pop("sig")
        return json.dumps(d, sort_keys=True).encode()


def sign(msg: Message, key: bytes) -> Message:
    msg.sig = hmac.new(key, msg.body(), hashlib.sha256).hexdigest()
    return msg


class Bus:
    def __init__(self, verbose: bool = True):
        self.agents, self.keys, self.roles = {}, {}, {}
        self.queue: deque[Message] = deque()
        self.seen: set[str] = set()
        self.transcript: list[dict] = []
        self.verbose = verbose

    def register(self, agent) -> bytes:
        """Give the agent its own secret key. Only the bus and that agent know it."""
        key = os.urandom(32)
        self.agents[agent.name], self.keys[agent.name], self.roles[agent.name] = agent, key, agent.role
        return key

    def _check(self, m: Message) -> str | None:
        if m.sender not in self.keys:
            return "unknown sender"
        good = hmac.new(self.keys[m.sender], m.body(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(good, m.sig):
            return "bad signature (spoofed or tampered)"
        if m.id in self.seen:
            return "replayed message id"
        if time.time() - m.ts > MAX_AGE_S:
            return "message too old"
        if m.kind not in ACL.get(self.roles[m.sender], set()):
            return f"role '{self.roles[m.sender]}' may not send '{m.kind}'"
        if m.to not in self.agents:
            return "unknown recipient"
        return None

    def send(self, m: Message) -> bool:
        reason = self._check(m)
        self.transcript.append({"id": m.id, "from": m.sender, "to": m.to, "kind": m.kind,
                                "ok": reason is None, "reason": reason, "content": m.content})
        if reason:
            if self.verbose:
                print(f"  BUS REJECTED {m.sender} -> {m.to} [{m.kind}]: {reason}")
            return False
        self.seen.add(m.id)
        self.queue.append(m)
        if self.verbose:
            print(f"  {m.sender:>17} -> {m.to:<17} [{m.kind}] {json.dumps(m.content)[:80]}")
        return True

    def run(self, max_messages: int = 100) -> None:
        """Deliver messages one by one until the queue is empty (or the safety limit is hit)."""
        n = 0
        while self.queue and n < max_messages:
            m = self.queue.popleft()
            self.agents[m.to].receive(m)
            n += 1

    def mermaid(self) -> str:
        """The run as a Mermaid sequence diagram (paste into the README or mermaid.live)."""
        lines = ["sequenceDiagram"]
        for e in self.transcript:
            arrow = "->>" if e["ok"] else "--x"
            note = e["kind"] if e["ok"] else f"{e['kind']} REJECTED by bus: {e['reason']}"
            if e["ok"] and "approved" in e["content"]:
                note += ": approved" if e["content"]["approved"] else ": NOT approved (evidence fails re-check)"
            if e["ok"] and "findings" in e["content"] and e["kind"] == "findings":
                note += f" ({len(e['content']['findings'])})"
            lines.append(f"    {e['from']}{arrow}{e['to']}: {note}")
        return "\n".join(lines)
