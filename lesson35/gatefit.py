"""Lesson 35 DEMO - gatefit: fit the autonomy thresholds.

Lessons 33 and 34 argued that autonomy is a routing decision, not
a setting, and that the review queue must be ordered by what
humans should see first. This lesson fits the routing thresholds
to evidence and measures three policies on the same golden 64
tasks, with the agent at Lesson 19's split rates, so 129 failed
checks sit behind the gate. Every task carries a confidence score
centred on its condition's split rate. ONE THRESHOLD applies the
round number every team picks, 0.80, to all conditions alike.
FITTED THRESHOLDS chooses a threshold per condition from the
evidence: the loosest grid that keeps escaped defects inside a
declared budget of 20 while auto-merging as much as possible.
FITTED + POLICY refits under the standing rule that must-review
work - auth, payments, migrations, public API - always reaches a
human, whatever the confidence says. Fitting on the golden set is
in-sample by construction; the held-back 32 are the true test, at
the capstone. Deterministic, offline, standard library only.

Run:  python3 -m lesson35.gatefit [--show]
"""
import hashlib
import itertools
import sys

import codecommon as d
from lesson19.planlab import SPLIT_RATES

SEED = "gatefit"
ESCAPE_BUDGET = 20            # defects the organisation will absorb
GRID = [0.55, 0.60, 0.65, 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 1.01]


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def confidence(case):
    """The agent's stated confidence, centred on its condition rate."""
    raw = SPLIT_RATES[case["condition"]] + \
        (_uniform(SEED, "conf", case["id"]) - 0.5) * 0.5
    return max(0.05, min(0.99, raw))


def failed_checks(case):
    return sum(1 for j in range(case["checks"])
               if _uniform("planlab", "split", case["id"], j)
               >= SPLIT_RATES[case["condition"]])


FACTS = [(c, confidence(c), failed_checks(c)) for c in d.GOLDEN]


def evaluate(thresholds, must_review_human=False):
    auto = escaped = queue = green = must_auto = 0
    for case, conf, fails in FACTS:
        if conf >= thresholds[case["condition"]] and not (
                must_review_human and case["must_review"]):
            auto += 1
            escaped += fails
            green += fails == 0
            must_auto += case["must_review"]
        else:
            queue += 1
    return {"auto": auto, "escaped": escaped, "queue": queue,
            "green": green, "must_auto": must_auto,
            "thresholds": thresholds}


def fit(must_review_human=False):
    """Loosest per-condition grid inside the escape budget."""
    best = None
    for combo in itertools.product(GRID, repeat=len(d.CONDITIONS)):
        row = evaluate(dict(zip(d.CONDITIONS, combo)),
                       must_review_human)
        if row["escaped"] <= ESCAPE_BUDGET and (
                best is None
                or (row["auto"], -row["escaped"])
                > (best["auto"], -best["escaped"])):
            best = row
    return best


def measure():
    single = evaluate({c: 0.80 for c in d.CONDITIONS})
    single["name"] = "one threshold 0.80"
    fitted = fit()
    fitted["name"] = "fitted thresholds"
    policy = fit(must_review_human=True)
    policy["name"] = "fitted + policy"
    return single, fitted, policy


def show_contract():
    print("=== THE GATE, AS SET ===")
    print(f"escape budget: {ESCAPE_BUDGET} defects, declared before "
          "fitting; thresholds fitted per condition on the grid")
    print("one threshold:    0.80 for every condition, the round "
          "number")
    print("fitted:           loosest per-condition grid inside the "
          "budget,")
    print("                  most auto-merged work wins")
    print("fitted + policy:  refit with must-review always human")
    print("confidence is centred on the condition split rate;",
          " ".join(f"{k} {v:.2f}" for k, v in SPLIT_RATES.items()))
    for row in measure()[1:]:
        print(row["name"] + ":",
              " ".join(f"{k} {row['thresholds'][k]:.2f}"
                       for k in d.CONDITIONS))


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    rows = measure()
    print("=== THE GATE, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{sum(f for _c, _s, f in FACTS)} failed checks behind "
          f"the gate, escape budget {ESCAPE_BUDGET}")
    for r in rows:
        print(f"{r['name']:<19} auto-merged {r['auto']:>2}   "
              f"escaped {r['escaped']:>3}   human queue {r['queue']:>2}"
              f"   green auto {r['green']:>2}   "
              f"must-review auto {r['must_auto']:>2}")
    print("gatefit demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
