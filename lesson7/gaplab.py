"""Lesson 7 DEMO - gaplab: the agent gap, measured.

Helios runs an autocomplete-style coding agent today: no context pack,
no plan, tests not run, everything auto-merged (NAIVE). This course
builds the engineered alternative: packed context, a plan, the test
suite as merge gate, human review where policy demands (ENGINEERED).

This tool measures both configurations on the golden 64 tasks of the
frozen exam - 510 checks in total - deterministically, offline, so the
gap is a number with an address, not an opinion.

Run:  python3 -m lesson7.gaplab [--show]
"""
import hashlib
import sys

import codecommon as d

SEED = "gaplab"


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def run_config(cases, name, rates, route_must_review):
    """One deterministic pass of a configuration over the cases.

    Each check passes with the configuration's per-condition rate,
    decided by a seeded hash of (seed, config, task, check) - the same
    run every time, on every machine. Returns the measured record.
    """
    passed = total = 0
    by_condition = {}
    routed = auto_merged_must_review = 0
    tasks_fully_green = 0
    for c in cases:
        task_passed = 0
        for j in range(c["checks"]):
            ok = _uniform(SEED, name, c["id"], j) < rates[c["condition"]]
            passed += ok
            task_passed += ok
            total += 1
            a, b = by_condition.get(c["condition"], (0, 0))
            by_condition[c["condition"]] = (a + ok, b + 1)
        if task_passed == c["checks"]:
            tasks_fully_green += 1
        if c["must_review"]:
            if route_must_review:
                routed += 1
            else:
                auto_merged_must_review += 1
    return {
        "name": name,
        "passed": passed,
        "total": total,
        "rate": passed / total,
        "by_condition": by_condition,
        "routed": routed,
        "auto_merged_must_review": auto_merged_must_review,
        "tasks_fully_green": tasks_fully_green,
    }


def measure():
    naive = run_config(d.GOLDEN, "naive", d.NAIVE_RATES, False)
    engineered = run_config(d.GOLDEN, "eng", d.ENGINEERED_RATES, True)
    return naive, engineered


def show_configs():
    print("=== THE TWO CONFIGURATIONS, AS SET ===")
    print("NAIVE (the agent Helios runs today):")
    print("  context: none packed   plan: none   tests: not run")
    print("  merge: everything auto-merged, must-review included")
    print("  check pass rates by condition:",
          " ".join(f"{k} {v:.2f}" for k, v in d.NAIVE_RATES.items()))
    print("ENGINEERED (the system this course builds):")
    print("  context: packed   plan: split and routed   tests: merge gate")
    print("  merge: must-review tasks routed to a human, always")
    print("  check pass rates by condition:",
          " ".join(f"{k} {v:.2f}" for k, v in d.ENGINEERED_RATES.items()))


def main():
    if "--show" in sys.argv:
        show_configs()
        return 0
    naive, eng = measure()
    must_review = sum(c["must_review"] for c in d.GOLDEN)
    print("=== THE AGENT GAP, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{must_review} must-review, {naive['total']} checks")
    print(f"naive (as found)             check pass rate "
          f"{naive['rate']:.3f}  routed to review "
          f"{naive['routed']}/{must_review}")
    print(f"engineered (this course)     check pass rate "
          f"{eng['rate']:.3f}  routed to review "
          f"{eng['routed']}/{must_review}")
    print("The gap by codebase condition:")
    for cond in d.CONDITIONS:
        na, nb = naive["by_condition"][cond]
        ea, eb = eng["by_condition"][cond]
        print(f"  {cond:<9} naive {na / nb:.3f}   "
              f"engineered {ea / eb:.3f}   ({nb} checks)")
    print(f"Checks failing, of {naive['total']}: naive "
          f"{naive['total'] - naive['passed']}, engineered "
          f"{eng['total'] - eng['passed']}")
    print(f"Tasks fully green: naive {naive['tasks_fully_green']}"
          f"/{len(d.GOLDEN)}, engineered "
          f"{eng['tasks_fully_green']}/{len(d.GOLDEN)}")
    print(f"Must-review tasks auto-merged with no human: naive "
          f"{naive['auto_merged_must_review']}, engineered "
          f"{eng['auto_merged_must_review']}")
    print("gaplab demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
