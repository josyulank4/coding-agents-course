"""Lesson 27 DEMO - testgate: gate the merge on the suite.

Lessons 25 and 26 argued that a test is a promise and that a suite
which disagrees with itself must be audited, not ignored. This lesson
measures three merge postures on the same golden 64 tasks, with the
agent at Lesson 19's split rates, so the no-gate line reproduces
0.747 and 129 failed checks. NO GATE merges every diff as written.
TARGETED TESTS run only the checks near the change: they catch what
they cover, the agent repairs what they catch, and everything outside
the targeted set escapes unseen. FULL SUITE runs every check before
merge: a diff merges only when the suite is green, a repair that
still fails is held for a human, and escaped defects are zero by
construction. The cost column is held work: diffs the gate refuses
until a human looks. Deterministic, offline, standard library only.

Run:  python3 -m lesson27.testgate [--show]
"""
import hashlib
import sys

import codecommon as d
from lesson19.planlab import SPLIT_RATES

SEED = "testgate"

# (name, share of failed checks the gate can see, chance the agent
# repairs a caught failure on the retry the gate forces)
GATES = [
    ("no gate", 0.00, 0.00),
    ("targeted tests", 0.55, 0.75),
    ("full suite", 1.00, 0.85),
]


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def run_gate(name, coverage, repair):
    escaped = blocked = merged = green = held = 0
    failed = total = 0
    for c in d.GOLDEN:
        fails = [j for j in range(c["checks"])
                 if _uniform("planlab", "split", c["id"], j)
                 >= SPLIT_RATES[c["condition"]]]
        total += c["checks"]
        failed += len(fails)
        if not fails:
            green += 1
            merged += 1
            continue
        caught = [j for j in fails
                  if _uniform(SEED, "cover", c["id"], j) < coverage]
        if not caught:
            # The gate saw nothing, so the diff merges as written,
            # carrying every failed check with it.
            escaped += len(fails)
            merged += 1
            continue
        blocked += 1
        fixed = sum(1 for j in caught
                    if _uniform(SEED, "repair", c["id"], j) < repair)
        if fixed < len(caught):
            # Still red after the forced retry: held for a human,
            # never merged on a promise.
            held += 1
        else:
            merged += 1
            escaped += len(fails) - len(caught)
            if len(fails) == len(caught):
                green += 1
    return {"name": name, "escaped": escaped, "blocked": blocked,
            "merged": merged, "green": green, "held": held,
            "failed": failed, "total": total,
            "rate": (total - failed) / total}


def measure():
    return tuple(run_gate(*g) for g in GATES)


def show_contract():
    print("=== THE MERGE GATE, AS SET ===")
    print("no gate:        every diff merges as written")
    print("targeted tests: checks near the change run before merge;")
    print("                caught failures are repaired on retry,")
    print("                everything outside the set escapes unseen")
    print("full suite:     every check runs before merge; a diff")
    print("                merges only when the suite is green,")
    print("                still-red work is held for a human")
    print("agent at Lesson 19 split rates:",
          " ".join(f"{k} {v:.2f}" for k, v in SPLIT_RATES.items()))


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    rows = measure()
    print("=== THE GATE, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{rows[0]['total']} checks, "
          f"agent check pass rate {rows[0]['rate']:.3f}")
    for r in rows:
        print(f"{r['name']:<15} escaped defects {r['escaped']:>3}   "
              f"blocked {r['blocked']:>2}   merged {r['merged']:>2}   "
              f"green merged {r['green']:>2}   held {r['held']:>2}")
    print("testgate demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
