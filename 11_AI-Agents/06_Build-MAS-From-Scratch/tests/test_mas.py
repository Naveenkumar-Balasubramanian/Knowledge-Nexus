"""Run: python -m pytest -q"""
import copy
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import canlog                                        # noqa: E402
from agents import Agent, LogAnalyst                 # noqa: E402
from bus import Bus, Message, sign                   # noqa: E402
from patterns import pipeline, supervisor, vote      # noqa: E402

LOG = canlog.make_log()


def test_detectors_find_the_attack_and_nothing_else():
    found = canlog.rate_detector(LOG) + canlog.unknown_id_detector(LOG) + canlog.interval_detector(LOG)
    assert {(f["window"], f["can_id"]) for f in found} == {(6, "0x244"), (6, "0x666")}


@pytest.mark.parametrize("fn", [pipeline, supervisor])
def test_clean_runs_are_approved(fn):
    r, _ = fn(verbose=False)
    assert r["approved"] and "0x244" in r["report"]


def test_pipeline_rejects_fabricated_findings():
    r, _ = pipeline(compromised="fabricate", verbose=False)
    assert r["approved"] is False


def test_supervisor_recovers_by_reassigning():
    r, bus = supervisor(compromised="fabricate", verbose=False)
    tasks = [e["to"] for e in bus.transcript if e["kind"] == "task"]
    assert tasks == ["Analyst-A", "Analyst-B"] and r["approved"] and "0x244" in r["report"]


def test_hiding_fools_pipeline_but_not_vote():
    r, _ = pipeline(compromised="hide", verbose=False)
    assert r["approved"] and "No attack" in r["report"]          # silent failure: the lesson
    r, _ = vote(compromised="hide", verbose=False)
    assert r["attack"] and "2 of 3" in r["reason"]


def _bus_with_analyst():
    bus = Bus(verbose=False)

    class Sink(Agent):
        role = "coordinator"
    Sink("Coordinator", bus)
    return bus, LogAnalyst("Analyst-A", bus, LOG)


def test_bus_rejects_spoof_tamper_replay_and_privilege():
    bus, a = _bus_with_analyst()
    assert not bus.send(sign(Message("Analyst-A", "Coordinator", "findings", {}), b"wrong key"))
    m = sign(Message("Analyst-A", "Coordinator", "findings", {"x": 1}), a._key)
    m.content = {"x": 2}
    assert not bus.send(m)
    m = sign(Message("Analyst-A", "Coordinator", "findings", {}), a._key)
    assert bus.send(m) and not bus.send(copy.deepcopy(m))
    assert not a.send("Coordinator", "verdict", {"approved": True})
    reasons = [e["reason"] for e in bus.transcript if not e["ok"]]
    assert reasons == ["bad signature (spoofed or tampered)", "bad signature (spoofed or tampered)",
                       "replayed message id", "role 'analyst' may not send 'verdict'"]


def test_old_messages_are_dropped():
    bus, a = _bus_with_analyst()
    m = Message("Analyst-A", "Coordinator", "findings", {}, ts=0.0)
    assert not bus.send(sign(m, a._key)) and bus.transcript[-1]["reason"] == "message too old"


def test_mermaid_output():
    _, bus = pipeline(verbose=False)
    text = bus.mermaid()
    assert text.startswith("sequenceDiagram") and "Reviewer->>Coordinator: verdict" in text
