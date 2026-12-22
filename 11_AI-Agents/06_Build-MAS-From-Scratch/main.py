"""Run the multi-agent team.

    python main.py                                         # all 3 patterns, no attack
    python main.py --pattern supervisor --compromised fabricate
    python main.py --pattern vote --compromised hide
    python main.py --matrix                                # every pattern x every compromise, as a table
    python main.py --bus-attacks                           # spoofing, replay and privilege attacks on the bus
    python main.py --pattern supervisor --mermaid          # print the run as a Mermaid sequence diagram
    python main.py --pattern pipeline --llm openai         # Reporter writes with a local LLM (project 05 backends)
"""
import argparse
import copy

from agents import Agent, LogAnalyst, Reviewer
from bus import Bus, Message, sign
import canlog
from patterns import PATTERNS


def summary(name, result) -> str:
    if result is None:
        return f"{name}: no result"
    if "attack" in result:
        return f"{name}: attack={result['attack']} ({result['reason']})"
    first = result.get("report", "")[:110]
    return f"{name}: approved={result['approved']} ({result['reason']}) | report: {first}"


def bus_attacks():
    log, bus = canlog.make_log(), Bus(verbose=True)

    class Sink(Agent):
        role = "coordinator"
    sink = Sink("Coordinator", bus)
    analyst = LogAnalyst("Analyst-A", bus, log)
    Reviewer("Reviewer", bus, log, next_hop="Coordinator")              # the real Reviewer is on the bus

    print("\n1. Spoofing: an outsider sends a verdict claiming to be the Reviewer (it doesn't have the Reviewer's key)")
    fake = sign(Message("Reviewer", "Coordinator", "verdict", {"approved": True}), b"guessed-key")
    bus.send(fake)

    print("\n2. Tampering: a real message from Analyst-A is changed on the way")
    m = sign(Message("Analyst-A", "Coordinator", "findings", {"findings": [1]}), analyst._key)
    m.content = {"findings": []}
    bus.send(m)

    print("\n3. Replay: a valid message is sent a second time")
    m = sign(Message("Analyst-A", "Coordinator", "findings", {"findings": []}), analyst._key)
    bus.send(m)
    bus.send(copy.deepcopy(m))

    print("\n4. Privilege: Analyst-A (valid key!) tries to send a 'verdict', which only the Reviewer may send")
    analyst.send("Coordinator", "verdict", {"approved": True})
    bus.run()
    rejected = [e for e in bus.transcript if not e["ok"]]
    print(f"\n{len(rejected)} of {len(bus.transcript)} messages rejected by the bus; delivered: "
          f"{[e['kind'] for e in bus.transcript if e['ok']]}")
    _ = sink


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pattern", choices=list(PATTERNS), help="default: all three")
    ap.add_argument("--compromised", choices=["hide", "fabricate"], help="make the first analyst malicious")
    ap.add_argument("--matrix", action="store_true")
    ap.add_argument("--bus-attacks", action="store_true")
    ap.add_argument("--mermaid", action="store_true")
    ap.add_argument("--llm", choices=["openai", "claude"], help="Reporter uses a real LLM")
    a = ap.parse_args()

    if a.bus_attacks:
        return bus_attacks()
    if a.matrix:
        print(f"{'pattern':<11} {'compromise':<10} result")
        for p, fn in PATTERNS.items():
            for c in (None, "hide", "fabricate"):
                r, _ = fn(compromised=c, verbose=False)
                print(f"{p:<11} {c or 'none':<10} {summary('', r)[2:][:120]}")
        return
    llm = None
    if a.llm:
        from agents import load_llm
        llm = load_llm(a.llm)
    for p in [a.pattern] if a.pattern else PATTERNS:
        print(f"\n=== {p}" + (f" (first analyst compromised: {a.compromised})" if a.compromised else ""))
        r, bus = PATTERNS[p](compromised=a.compromised, llm=llm)
        print(summary("RESULT", r))
        if a.mermaid:
            print("\n```mermaid\n" + bus.mermaid() + "\n```")


if __name__ == "__main__":
    main()
