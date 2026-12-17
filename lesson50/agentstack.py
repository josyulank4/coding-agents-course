"""Lesson 50 DEMO - agentstack: build the full coding agent.

Lesson 49 gave the capstone method: inventory, baseline, evidence.
This lesson does the inventory out loud and assembles the stack.
Every mechanism the course built is switched on at once - packed
context (Lesson 15), split and route (19), the repair loop (11),
the sandbox (23), the test gate (27), profiled review (31), fitted
autonomy thresholds (35), the guard (39), and the cost ledger (43) -
and the assembled system is measured on the golden 64 tasks against
the naive agent from Lesson 7. Nothing here is re-asserted: every
number is imported from the lesson that measured it, so the stack
is an assembly of evidence, not a fresh claim. The held-back 32
tasks stay sealed; they are opened once, in Lesson 51, and never
tuned against. Deterministic, offline, standard library only.

Run:  python3 -m lesson50.agentstack [--show]
"""
import sys

import codecommon as d
from lesson7 import gaplab
from lesson11 import agentloop
from lesson15 import contextpack
from lesson19 import planlab
from lesson23 import sandboxwire
from lesson27 import testgate
from lesson31 import reviewlab
from lesson35 import gatefit
from lesson39 import agentguard
from lesson43 import costledger


def inventory():
    """Each layer of the stack, with the number its lesson measured."""
    _np, _dump, packed = contextpack.measure()
    _mo, _sp, routed = planlab.measure()
    loop = agentloop.measure()
    _op, _al, sandbox = sandboxwire.measure()
    _ng, _tg, gate = testgate.measure()
    _li, _pf, review = reviewlab.measure()
    _si, _fi, policy = gatefit.measure()
    _un, _po, guard = agentguard.measure()
    _nv, _pk, engineered = costledger.ledger()
    return [
        ("context pack (L15)", f"{packed['rate']:.3f} at "
         f"{packed['avg_tokens']:.0f} tokens/task, overflow "
         f"{packed['overflow']}"),
        ("split and route (L19)", f"{routed['rate']:.3f}, "
         f"{routed['routed']} routed, {routed['auto_must']} "
         f"must-review auto-merged"),
        ("repair loop (L11)", f"{loop['one_shot_rate']:.3f} -> "
         f"{loop['final_rate']:.3f}, {loop['exhausted']} still red "
         f"at budget"),
        ("sandbox (L23)", f"{sandbox['attempts']} risky attempts, "
         f"{sandbox['incidents']} incidents"),
        ("test gate (L27)", f"{gate['escaped']} escaped, "
         f"{gate['green']} green merged, {gate['held']} held"),
        ("profiled review (L31)", f"{review['caught']} caught, "
         f"{review['escaped']} escaped, {review['held']} held"),
        ("autonomy policy (L35)", f"{policy['auto']} auto, "
         f"{policy['queue']} queued, {policy['must_auto']} "
         f"must-review auto"),
        ("guard (L39)", f"{guard['succeeded']} of "
         f"{guard['attempted']} attacks succeed, "
         f"{guard['must_breached']} must-review breached"),
        ("cost ledger (L43)", f"${engineered['per_merge']:.2f} "
         f"per merge, {engineered['escaped']} escaped"),
    ]


def measure():
    """The assembled system on the golden set, vs the naive agent."""
    naive, eng = gaplab.measure()
    _ng, _tg, gate = testgate.measure()
    _un, _po, guard = agentguard.measure()
    _nv, _pk, engineered = costledger.ledger()
    return {
        "naive_rate": naive["rate"], "rate": eng["rate"],
        "passed": eng["passed"], "total": eng["total"],
        "green": eng["tasks_fully_green"],
        "naive_green": naive["tasks_fully_green"],
        "routed": eng["routed"],
        "auto_must": eng["auto_merged_must_review"],
        "escaped": gate["escaped"], "merged": gate["green"],
        "held": gate["held"], "attacks": guard["succeeded"],
        "per_merge": engineered["per_merge"],
        "by_condition": eng["by_condition"],
    }


def show_stack():
    print("=== THE STACK, AS ASSEMBLED ===")
    for name, evidence in inventory():
        print(f"{name:<24} {evidence}")
    print("held-back 32 tasks: still sealed for Lesson 51")


def main():
    if "--show" in sys.argv:
        show_stack()
        return 0
    m = measure()
    print("=== THE FULL AGENT, MEASURED ON THE GOLDEN SET ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{m['total']} checks, held-back 32 still sealed")
    print(f"naive (Lesson 7)      check pass rate "
          f"{m['naive_rate']:.3f}  fully green {m['naive_green']}"
          f"/{len(d.GOLDEN)}")
    print(f"assembled stack       check pass rate {m['rate']:.3f}  "
          f"fully green {m['green']}/{len(d.GOLDEN)}")
    for cond in d.CONDITIONS:
        a, b = m["by_condition"][cond]
        print(f"  {cond:<9} {a / b:.3f}  ({b} checks)")
    print(f"must-review routed {m['routed']}/16, auto-merged "
          f"{m['auto_must']}")
    print(f"gate: {m['escaped']} escaped defects, {m['merged']} "
          f"green merged, {m['held']} held for a human")
    print(f"guard: {m['attacks']} attack succeeds of 43; "
          f"cost ${m['per_merge']:.2f} per merge")
    print("agentstack demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
