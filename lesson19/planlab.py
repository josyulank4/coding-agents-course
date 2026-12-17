"""Lesson 19 DEMO - planlab: split the ticket, route the work.

Lessons 17 and 18 argued that a ticket is a protocol and that blurred
tasks must be split before an agent touches them. This lesson measures
three ways of handing work over on the same golden 64 tasks.
MONOLITH is Lesson 7's naive agent exactly - one ticket, one attempt,
everything auto-merged, same seed and rates, so 0.629 reproduces.
SPLIT ONLY decomposes each ticket into per-file subtasks with their
own acceptance checks, but still auto-merges everything. SPLIT AND
ROUTE adds the routing rule: must-review work - auth, payments,
migrations, public API - goes to a human, and only the rest may
auto-merge. Deterministic, offline, standard library only.

Run:  python3 -m lesson19.planlab [--show]
"""
import hashlib
import sys

import codecommon as d

SEED = "planlab"
HUMAN_RATE = 0.97   # a routed task, completed under human review

# Per-condition check pass rates once a ticket is split into subtasks
# the agent can hold one at a time. MONOLITH reuses Lesson 7's naive
# rates and seed, so its line reproduces.
SPLIT_RATES = {"clean": 0.90, "legacy": 0.80,
               "tangled": 0.72, "untested": 0.66}


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def subtasks(case):
    """Subtasks a split ticket becomes: one per touched file, plus
    the acceptance pass that ties them back together."""
    return case["files"] + 1


def run_strategy(name, rates, seed_parts, route_must_review):
    passed = total = green = routed = auto_must = subs = 0
    delivered = 0
    for c in d.GOLDEN:
        task_passed = 0
        for j in range(c["checks"]):
            ok = _uniform(*(seed_parts + (c["id"], j))) \
                < rates[c["condition"]]
            task_passed += ok
            total += 1
        passed += task_passed
        if task_passed == c["checks"]:
            green += 1
        subs += subtasks(c)
        if c["must_review"] and route_must_review:
            routed += 1
            # The human completes the routed task under review; its
            # delivered checks are counted separately, never blended
            # into the agent's own rate.
            delivered += sum(
                _uniform(SEED, "human", c["id"], j) < HUMAN_RATE
                for j in range(c["checks"]))
        else:
            delivered += task_passed
            if c["must_review"]:
                auto_must += 1
    return {"name": name, "passed": passed, "total": total,
            "rate": passed / total, "green": green,
            "routed": routed, "auto_must": auto_must,
            "avg_subtasks": subs / len(d.GOLDEN),
            "delivered_rate": delivered / total}


def measure():
    monolith = run_strategy("monolith", d.NAIVE_RATES,
                            ("gaplab", "naive"), False)
    split = run_strategy("split only", SPLIT_RATES,
                         (SEED, "split"), False)
    routed = run_strategy("split and route", SPLIT_RATES,
                          (SEED, "split"), True)
    return monolith, split, routed


def show_contract():
    print("=== THE PLANNING CONTRACT, AS SET ===")
    print("monolith: one ticket, one attempt, everything auto-merged")
    print("split only: per-file subtasks + acceptance pass,")
    print("            still everything auto-merged")
    print("split and route: must-review work goes to a human;")
    print("            only the rest may auto-merge")
    print(f"routed work completes under review at {HUMAN_RATE:.2f};")
    print("delivered rate counts it, agent rate never does")
    print("split rates by condition:",
          " ".join(f"{k} {v:.2f}" for k, v in SPLIT_RATES.items()))


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    monolith, split, routed = measure()
    print("=== PLANNING, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{split['total']} checks")
    for r in (monolith, split, routed):
        print(f"{r['name']:<16} agent check pass rate {r['rate']:.3f}   "
              f"fully green {r['green']:>2} of {len(d.GOLDEN)}   "
              f"routed {r['routed']:>2}   "
              f"must-review auto-merged {r['auto_must']}")
    print(f"Split tickets average {split['avg_subtasks']:.2f} "
          "subtasks each")
    print(f"Delivered rate with routing: "
          f"{routed['delivered_rate']:.3f} "
          f"(agent alone {routed['rate']:.3f})")
    print("planlab demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
