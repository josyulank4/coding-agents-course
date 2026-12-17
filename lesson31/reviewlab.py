"""Lesson 31 DEMO - reviewlab: profile and repair the diff.

Lessons 29 and 30 argued that a diff is data - size, shape, and
anchors, readable before a line is judged - and that hallucinated
APIs are the unruly ten percent review exists to catch. This lesson
measures three ways of spending the same 420 reviewer minutes on
the same golden 64 diffs, with the agent at Lesson 19's split
rates, so 129 failed checks enter review. LINEAR reads in arrival
order until the minutes run out; the rest merge unread. PROFILE
FIRST reads the same way, but orders the queue by a risk profile -
expected failures, size, shape sprawl, hallucinated API, and
must-review policy - computed before anyone reads a line. PROFILE
AND REPAIR keeps that order and adds anchors: the profile points
the reviewer at the risky hunks, caught defects go back for
repair, and a repair that does not complete is held, never merged
on a promise. Deterministic, offline, standard library only.

Run:  python3 -m lesson31.reviewlab [--show]
"""
import hashlib
import sys

import codecommon as d
from lesson19.planlab import SPLIT_RATES

SEED = "reviewlab"
BUDGET_MINUTES = 420          # one reviewer-week of diff attention
LINES_PER_MINUTE = 25         # careful reading, comments included
API_RISK = {"clean": 0.04, "legacy": 0.10,
            "tangled": 0.16, "untested": 0.12}
# (name, queue order, catch chance small diff, catch chance large
# diff, repair chance for a caught defect; 0 = author fixes inline)
POSTURES = [
    ("linear review", "arrival", 0.80, 0.45, 0.00),
    ("profile first", "risk", 0.80, 0.45, 0.00),
    ("profile + repair", "risk", 0.95, 0.85, 0.90),
]


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def profile(case):
    """The diff as data: size, shape, and the risk score they make."""
    lines = 40 + int(_uniform(SEED, "lines", case["id"]) * 560)
    files = case["files"] + int(_uniform(SEED, "files", case["id"]) * 6)
    sprawl = _uniform(SEED, "sprawl", case["id"])
    hallucinated = _uniform(SEED, "api", case["id"]) < \
        API_RISK[case["condition"]]
    expected = case["checks"] * (1 - SPLIT_RATES[case["condition"]])
    risk = (expected + lines / 600 + sprawl * 0.5
            + (0.8 if hallucinated else 0.0)
            + (0.6 if case["must_review"] else 0.0))
    return {"lines": lines, "files": files, "sprawl": sprawl,
            "hallucinated": hallucinated, "risk": risk}


def failed_checks(case):
    return [j for j in range(case["checks"])
            if _uniform("planlab", "split", case["id"], j)
            >= SPLIT_RATES[case["condition"]]]


def run_posture(name, order, catch_small, catch_large, repair):
    queue = list(d.GOLDEN)
    if order == "risk":
        queue.sort(key=lambda c: -profile(c)["risk"])
    minutes = read = caught = escaped = 0
    merged = green = held = failed = 0
    for case in queue:
        fails = failed_checks(case)
        failed += len(fails)
        prof = profile(case)
        cost = prof["lines"] / LINES_PER_MINUTE
        if minutes + cost > BUDGET_MINUTES:
            # The minutes ran out. Under delivery pressure the diff
            # merges unread, carrying every failed check with it.
            escaped += len(fails)
            merged += 1
            green += not fails
            continue
        minutes += cost
        read += 1
        chance = catch_small if prof["lines"] <= 200 else catch_large
        found = [j for j in fails
                 if _uniform(SEED, "catch", case["id"], j) < chance]
        caught += len(found)
        escaped += len(fails) - len(found)
        if repair and found:
            fixed = sum(1 for j in found
                        if _uniform(SEED, "fix", case["id"], j) < repair)
            if fixed < len(found):
                held += 1
                continue
        merged += 1
        green += len(found) == len(fails)
    return {"name": name, "minutes": round(minutes), "read": read,
            "caught": caught, "escaped": escaped, "merged": merged,
            "green": green, "held": held, "failed": failed}


def measure():
    return tuple(run_posture(*p) for p in POSTURES)


def show_contract():
    print("=== THE REVIEW, AS SET ===")
    print(f"budget: {BUDGET_MINUTES} reviewer minutes, "
          f"{LINES_PER_MINUTE} lines a minute, same in every posture")
    print("linear review:    arrival order; unread diffs merge as-is")
    print("profile first:    risk order - expected failures, size,")
    print("                  shape sprawl, hallucinated API, policy")
    print("profile + repair: anchors raise the catch; caught defects")
    print("                  are repaired and verified, or held")
    print("agent at Lesson 19 split rates:",
          " ".join(f"{k} {v:.2f}" for k, v in SPLIT_RATES.items()))


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    rows = measure()
    print("=== THE REVIEW, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen diffs, "
          f"{rows[0]['failed']} failed checks entering review, "
          f"{BUDGET_MINUTES} reviewer minutes")
    for r in rows:
        print(f"{r['name']:<17} read {r['read']:>2}   "
              f"caught {r['caught']:>3}   escaped {r['escaped']:>3}   "
              f"merged {r['merged']:>2}   green merged {r['green']:>2}"
              f"   held {r['held']:>2}")
    print("reviewlab demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
