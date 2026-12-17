"""Lesson 43 DEMO - costledger: the agent cost ledger.

Lessons 41 and 42 argued that cost is a stack - per task, per diff,
per merge - and that throughput without the ledger is just a faster
way to spend. This lesson builds the ledger and prices three
configurations of the same golden 64 tasks with declared unit
prices. NAIVE is the agent as found: 400 tokens a task, one turn,
no review, everything auto-merged. PACKED + LOOP is Lessons 15 and
11 switched on: a 5,300-token context pack and the repair loop at
2.89 turns a task, still no human in the path. ENGINEERED adds the
gate and the review queue: the same compute, sixteen must-review
tasks read by a human, the rest triaged, escaped defects held at
zero by the Lesson 27 test gate. Every count is imported from the
lesson that measured it - tokens from contextpack, turns from
agentloop, failed checks from gaplab, merges from testgate - so
the ledger prices evidence, not adjectives. The unit prices are
declared in the open, because a ledger with hidden prices is an
opinion with a dollar sign. Deterministic, offline, stdlib only.

Run:  python3 -m lesson43.costledger [--show]
"""
import sys

import codecommon as d
from lesson7 import gaplab
from lesson11 import agentloop
from lesson15 import contextpack
from lesson27 import testgate

# Declared unit prices. Change them and the ledger re-prices; the
# break-even line in the output says where the verdict flips.
TOKEN_PRICE = 6.0        # dollars per million tokens, blended
TURN_PRICE = 0.05        # sandbox + tool cost per agent turn
REVIEW_HOURLY = 90.0     # fully loaded human reviewer, per hour
DEFECT_PRICE = 40.0      # downstream cost of one escaped defect:
                         # triage, fix, retest, roughly 25 human min
REVIEW_MINUTES = 25      # a must-review task, read properly
TRIAGE_MINUTES = 5       # a gated task, skimmed at the queue


def ledger():
    naive, eng = gaplab.measure()
    _np, _dump, packed = contextpack.measure()
    loop = agentloop.measure()
    gate = testgate.measure()[-1]
    tasks = len(d.GOLDEN)
    routed = eng["routed"]
    rows = []
    specs = [
        # name, tokens/task, turns/task, review minutes total,
        # escaped defects, merges that stayed merged
        ("naive", _np["avg_tokens"], 1.0, 0,
         naive["total"] - naive["passed"], tasks),
        ("packed+loop", packed["avg_tokens"], loop["avg_turns"], 0,
         loop["total"] - round(loop["final_rate"] * loop["total"]),
         tasks),
        ("engineered", packed["avg_tokens"], loop["avg_turns"],
         routed * REVIEW_MINUTES
         + (tasks - routed) * TRIAGE_MINUTES,
         gate["escaped"], gate["green"]),
    ]
    for name, tokens, turns, review_min, escaped, merges in specs:
        compute = tasks * (tokens * turns * TOKEN_PRICE / 1e6
                           + turns * TURN_PRICE)
        review = review_min / 60 * REVIEW_HOURLY
        downstream = escaped * DEFECT_PRICE
        total = compute + review + downstream
        rows.append({
            "name": name, "tokens": tokens, "turns": turns,
            "compute": compute, "review": review,
            "downstream": downstream, "total": total,
            "escaped": escaped, "merges": merges,
            "per_task": compute / tasks,
            "per_diff": total / tasks,
            "per_merge": total / merges,
        })
    return rows


def breakeven(rows):
    """Escaped-defect price where engineered beats packed+loop
    per merge. Below it, review is a luxury; above it, a bargain."""
    packed, eng = rows[1], rows[2]
    fixed = eng["total"] / eng["merges"] * len(d.GOLDEN) \
        - packed["compute"]
    return fixed / packed["escaped"]


def show_contract():
    print("=== THE LEDGER, AS PRICED ===")
    print(f"tokens ${TOKEN_PRICE:.2f} per million blended, "
          f"sandbox/tool ${TURN_PRICE:.2f} per turn")
    print(f"human review ${REVIEW_HOURLY:.0f}/hour, "
          f"{REVIEW_MINUTES} min must-review, "
          f"{TRIAGE_MINUTES} min triage")
    print(f"escaped defect ${DEFECT_PRICE:.0f} downstream: triage, "
          f"fix, retest")
    print("counts imported, not asserted: tokens contextpack,")
    print("turns agentloop, failed checks gaplab, merges testgate")
    print("naive:        400 tokens, 1 turn, no review, auto-merge")
    print("packed+loop:  5,300 tokens, 2.89 turns, still no human")
    print("engineered:   same compute, gate + review queue on top")


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    rows = ledger()
    print("=== THE LEDGER, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"three configurations, one price list")
    for r in rows:
        print(f"{r['name']:<12} per-task ${r['per_task']:.3f}   "
              f"per-diff ${r['per_diff']:.2f}   "
              f"per-merge ${r['per_merge']:.2f}   "
              f"escaped {r['escaped']:>3}   merges {r['merges']:>2}")
    for r in rows:
        print(f"{r['name']:<12} total ${r['total']:,.0f} = compute "
              f"${r['compute']:.0f} + review ${r['review']:.0f} + "
              f"downstream ${r['downstream']:,.0f}")
    print(f"break-even: engineered wins per merge when an escaped "
          f"defect costs over ${breakeven(rows):.0f}")
    print("costledger demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
