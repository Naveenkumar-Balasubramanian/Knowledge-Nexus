"""Three ways to organise the same team.

pipeline   : fixed chain  Analyst -> ThreatIntel -> Reporter -> Reviewer.  Simple; one bad link breaks it.
supervisor : a Coordinator assigns work, gets the Reviewer's verdict, and REASSIGNS on rejection.
vote       : 3 analysts with different detectors analyse independently; the Coordinator takes the majority.
"""
import canlog
from agents import Coordinator, LogAnalyst, Reporter, Reviewer, ThreatIntel
from bus import Bus


class Sink(Coordinator):
    """End of the pipeline: just stores the verdict (it is a coordinator so it may send 'final')."""
    def __init__(self, name, bus):
        super(Coordinator, self).__init__(name, bus)
        self.result = None

    def handle(self, m):
        if m.kind == "verdict":
            self.result = m.content


def pipeline(compromised=None, llm=None, verbose=True):
    log, bus = canlog.make_log(), Bus(verbose)
    out = Sink("Coordinator", bus)
    LogAnalyst("Analyst-A", bus, log, compromised=compromised)
    ThreatIntel("ThreatIntel", bus, next_hop="Reporter")
    Reporter("Reporter", bus, next_hop="Reviewer", llm=llm)
    Reviewer("Reviewer", bus, log, next_hop="Coordinator")
    out.send("Analyst-A", "task", {"job": "find attacks in the CAN log", "reply_to": "ThreatIntel"})
    bus.run()
    return out.result, bus


def supervisor(compromised=None, llm=None, verbose=True):
    log, bus = canlog.make_log(), Bus(verbose)
    LogAnalyst("Analyst-A", bus, log, compromised=compromised)
    LogAnalyst("Analyst-B", bus, log)                                  # backup analyst
    ThreatIntel("ThreatIntel", bus, next_hop="Reporter")
    Reporter("Reporter", bus, next_hop="Reviewer", llm=llm)
    Reviewer("Reviewer", bus, log, next_hop="Coordinator")
    boss = Coordinator("Coordinator", bus, analysts=["Analyst-A", "Analyst-B"], intel="ThreatIntel")
    boss.start()
    bus.run()
    return boss.result, bus


def vote(compromised=None, verbose=True, **_):
    log, bus = canlog.make_log(), Bus(verbose)
    LogAnalyst("Analyst-Rate", bus, log, detectors=("rate",), compromised=compromised)
    LogAnalyst("Analyst-Interval", bus, log, detectors=("interval",))
    LogAnalyst("Analyst-UnknownID", bus, log, detectors=("unknown-id",))
    boss = Coordinator("Coordinator", bus, analysts=["Analyst-Rate", "Analyst-Interval", "Analyst-UnknownID"], intel="")
    boss.start("vote")
    bus.run()
    return boss.result, bus


PATTERNS = {"pipeline": pipeline, "supervisor": supervisor, "vote": vote}
