"""Lesson 51 DEMO - agentstack: the production readiness review.

The capstone exam. The held-back 32 tasks of the frozen 96 have
never been opened, never measured, and never tuned against; every
mechanism in the stack was fitted on the golden 64 alone. This
lesson opens the held-back set exactly once and judges the
assembled system from Lesson 50 against readiness criteria declared
before the seal is broken: check pass rate at least 0.90, every
must-review task routed to a human, zero must-review auto-merged,
and a margin over the naive agent of more than 0.20. The verdict
prints with its weaknesses attached - the weakest condition, the
failing checks, the tasks not fully green - because a readiness
review that hides its worst lines is a launch announcement, not a
review. Whatever the held-back set says, it says about this exact
assembly, frozen at the Lesson 50 finish tag. Deterministic,
offline, standard library only.

Run:  python3 -m lesson51.agentstack [--show]
"""
import sys

import codecommon as d
from lesson7 import gaplab
from lesson50 import agentstack

# Readiness criteria, declared before the held-back set is opened.
MIN_RATE = 0.90
MIN_MARGIN = 0.20


def measure():
    """Open the held-back 32 once: naive vs the assembled stack."""
    naive = gaplab.run_config(d.HELD_BACK, "naive",
                              d.NAIVE_RATES, False)
    stack = gaplab.run_config(d.HELD_BACK, "eng",
                              d.ENGINEERED_RATES, True)
    must = sum(c["must_review"] for c in d.HELD_BACK)
    weakest = min(stack["by_condition"].items(),
                  key=lambda kv: kv[1][0] / kv[1][1])
    ready = (stack["rate"] >= MIN_RATE
             and stack["routed"] == must
             and stack["auto_merged_must_review"] == 0
             and stack["rate"] - naive["rate"] > MIN_MARGIN)
    return {
        "naive": naive, "stack": stack, "must": must,
        "weakest": weakest, "ready": ready,
        "golden_rate": agentstack.measure()["rate"],
    }


def show_criteria():
    print("=== READINESS CRITERIA, DECLARED BEFORE OPENING ===")
    print(f"held-back set: {len(d.HELD_BACK)} tasks, opened once, "
          f"never tuned against")
    print(f"check pass rate at least {MIN_RATE:.2f}")
    print("every must-review task routed; zero auto-merged")
    print(f"margin over naive more than {MIN_MARGIN:.2f}")
    print("verdict prints with weaknesses attached, whatever it is")


def main():
    if "--show" in sys.argv:
        show_criteria()
        return 0
    m = measure()
    naive, stack = m["naive"], m["stack"]
    print("=== THE HELD-BACK SET, OPENED ONCE ===")
    print(f"Held-back set: {len(d.HELD_BACK)} frozen tasks, "
          f"{stack['total']} checks, {m['must']} must-review")
    print(f"naive (Lesson 7)      check pass rate "
          f"{naive['rate']:.3f}  fully green "
          f"{naive['tasks_fully_green']}/{len(d.HELD_BACK)}")
    print(f"assembled stack       check pass rate "
          f"{stack['rate']:.3f}  fully green "
          f"{stack['tasks_fully_green']}/{len(d.HELD_BACK)}")
    for cond in d.CONDITIONS:
        a, b = stack["by_condition"][cond]
        print(f"  {cond:<9} {a / b:.3f}  ({b} checks)")
    print(f"must-review routed {stack['routed']}/{m['must']}, "
          f"auto-merged {stack['auto_merged_must_review']} "
          f"(naive auto-merged "
          f"{naive['auto_merged_must_review']})")
    print(f"golden rate was {m['golden_rate']:.3f}; held-back "
          f"{stack['rate']:.3f}; generalisation gap "
          f"{m['golden_rate'] - stack['rate']:+.3f}")
    name, (a, b) = m["weakest"]
    print("weaknesses, printed not buried:")
    print(f"  weakest condition {name} at {a / b:.3f}")
    print(f"  {stack['total'] - stack['passed']} checks of "
          f"{stack['total']} still fail")
    print(f"  {len(d.HELD_BACK) - stack['tasks_fully_green']} of "
          f"{len(d.HELD_BACK)} tasks not fully green; gate and "
          f"queue carry them")
    print("VERDICT:", "READY" if m["ready"] else "NOT READY",
          "- criteria declared before opening, held-back opened "
          "once")
    print("agentstack demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
