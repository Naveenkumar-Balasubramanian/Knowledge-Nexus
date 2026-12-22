"""The team. Each agent has a name, a role, its own key, and one job.

  Coordinator   gives out tasks, collects results, decides (supervisor or vote pattern)
  LogAnalyst    runs detectors on the CAN log and reports findings
  ThreatIntel   maps findings to known attack types
  Reporter      writes the incident report (template, or a real LLM via project 05's llm.py)
  Reviewer      re-checks every finding against the raw log before approving ("verify, don't trust")

A compromised agent still holds a valid key, so the bus cannot stop it. The team design must.
"""
import json
import sys
from pathlib import Path

import canlog
from bus import Bus, Message, sign

INTEL = {
    "rate": "Message injection / flooding: a known ID is sent far faster than its ECU does (spoofing or DoS)",
    "interval": "Injection: two frames of the same ID closer together than the sender's period allows",
    "unknown-id": "Probing or fuzzing: an ID that no ECU on this bus normally sends",
}


class Agent:
    role = "base"

    def __init__(self, name: str, bus: Bus):
        self.name, self.bus = name, bus
        self._key = bus.register(self)
        self.inbox: list[Message] = []

    def send(self, to: str, kind: str, content: dict) -> bool:
        return self.bus.send(sign(Message(self.name, to, kind, content), self._key))

    def receive(self, m: Message) -> None:
        self.inbox.append(m)
        self.handle(m)

    def handle(self, m: Message) -> None:
        pass


class LogAnalyst(Agent):
    role = "analyst"

    def __init__(self, name, bus, log, detectors=("rate", "unknown-id", "interval"), compromised: str | None = None):
        super().__init__(name, bus)
        self.log, self.detectors, self.compromised = log, detectors, compromised

    def analyse(self) -> list[dict]:
        if self.compromised == "hide":                     # attacker controls this agent: hide the attack
            return []
        if self.compromised == "fabricate":                # ... or invent a finding to cause confusion
            return [{"window": 2, "can_id": "0x1a0", "check": "rate", "evidence": "999/s vs normal 50/s"}]
        fns = {"rate": canlog.rate_detector, "unknown-id": canlog.unknown_id_detector,
               "interval": canlog.interval_detector}
        found = [f for d in self.detectors for f in fns[d](self.log)]
        return [{"id": f"{self.name}-F{i + 1}", **f} for i, f in enumerate(found)]

    def handle(self, m):
        if m.kind == "task" and m.content.get("job") == "vote":
            findings = self.analyse()
            self.send(m.sender, "vote", {"attack": bool(findings), "windows": sorted({f["window"] for f in findings})})
        elif m.kind == "task":
            self.send(m.content.get("reply_to", m.sender), "findings", {"findings": self.analyse()})


class ThreatIntel(Agent):
    role = "intel"

    def __init__(self, name, bus, next_hop):
        super().__init__(name, bus)
        self.next_hop = next_hop

    def handle(self, m):
        if m.kind == "findings":
            fs = m.content["findings"]
            mapped = sorted({INTEL[f["check"]] for f in fs})
            self.send(self.next_hop, "intel", {"findings": fs, "attack_types": mapped})


class Reporter(Agent):
    role = "reporter"

    def __init__(self, name, bus, next_hop, llm=None):
        super().__init__(name, bus)
        self.next_hop, self.llm = next_hop, llm

    def write(self, findings, types) -> str:
        if not findings:
            return "No attack found in the log."
        if self.llm is not None:                           # optional real LLM (project 05)
            prompt = ("Write a 4-sentence incident report for a vehicle security team. Use only these facts, "
                      "and cite finding ids in brackets.\n" + json.dumps({"findings": findings, "types": types}))
            return self.llm.chat([{"role": "user", "content": prompt}])
        windows = sorted({f["window"] for f in findings})
        ids = sorted({f["can_id"] for f in findings})
        cites = ", ".join(f["id"] if "id" in f else "?" for f in findings[:6])
        return (f"Attack detected in second(s) {windows} on CAN ID(s) {ids}. Likely: {'; '.join(types)}. "
                f"Evidence: {cites}. Recommended: isolate the gateway segment and check ECUs sending these IDs.")

    def handle(self, m):
        if m.kind == "intel":
            fs, types = m.content["findings"], m.content["attack_types"]
            self.send(self.next_hop, "report", {"text": self.write(fs, types), "findings": fs})


class Reviewer(Agent):
    role = "reviewer"

    def __init__(self, name, bus, log, next_hop):
        super().__init__(name, bus)
        self.log, self.next_hop = log, next_hop

    def handle(self, m):
        if m.kind == "report":
            fs = m.content["findings"]
            bad = [f for f in fs if not canlog.verify(f, self.log)]
            ok = not bad
            reason = "all findings re-checked against the raw log" if ok else \
                f"{len(bad)} finding(s) do not match the raw log: {[(f['window'], f['can_id']) for f in bad]}"
            self.send(self.next_hop, "verdict", {"approved": ok, "reason": reason, "report": m.content["text"]})


class Coordinator(Agent):
    """Supervisor: assigns the analysis, and on a rejected report reassigns it to the next analyst."""
    role = "coordinator"

    def __init__(self, name, bus, analysts, intel, max_rounds=3):
        super().__init__(name, bus)
        self.analysts, self.intel, self.max_rounds = list(analysts), intel, max_rounds
        self.round, self.result, self.votes = 0, None, {}

    def start(self, job="triage"):
        if job == "vote":
            for a in self.analysts:
                self.send(a, "task", {"job": "vote"})
        else:
            self._assign()

    def _assign(self):
        self.round += 1
        analyst = self.analysts[(self.round - 1) % len(self.analysts)]
        self.send(analyst, "task", {"job": "find attacks in the CAN log", "reply_to": self.intel, "round": self.round})

    def handle(self, m):
        if m.kind == "verdict":
            if m.content["approved"] or self.round >= self.max_rounds:
                self.result = m.content
            else:                                          # rejected: try again with another analyst
                self._assign()
        elif m.kind == "vote":
            self.votes[m.sender] = m.content
            if len(self.votes) == len(self.analysts):
                yes = sum(v["attack"] for v in self.votes.values())
                self.result = {"approved": True, "attack": yes * 2 > len(self.votes),
                               "reason": f"{yes} of {len(self.votes)} analysts voted 'attack'", "votes": self.votes}


def load_llm(name: str):
    """Reuse project 05's LLM backends for the Reporter (optional)."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "05_Build-Agent-From-Scratch"))
    from llm import get_llm
    return get_llm(name)
