"""Lesson 11 DEMO - agentloop: build the agent loop.

Lesson 7 measured the naive agent's first attempt on the golden set:
0.629 of 510 checks passing, merged as-is. This lesson builds the
loop around that same first attempt - read, plan, edit, test, report -
and measures what iteration buys. Each repair turn sees the failing
checks (the test suite talking back) and fixes some of them; it can
also break checks that were passing, because editing is not free.
The loop stops when the task is fully green or the turn budget ends,
and whatever is still red at the budget is reported, not merged
quietly. Deterministic, offline, standard library only.

Run:  python3 -m lesson11.agentloop [--show]
"""
import hashlib
import sys

import codecommon as d

SEED = "agentloop"
REPAIR_RATE = 0.45      # a failing check, fixed by one repair turn
REGRESSION_RATE = 0.03  # a passing check, broken by one repair turn
TURN_BUDGET = 4


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def first_attempt(case):
    """The naive agent's opening diff, exactly as Lesson 7 measured it
    (same seed, same rates): the loop starts where gaplab left off."""
    return [_uniform("gaplab", "naive", case["id"], j)
            < d.NAIVE_RATES[case["condition"]]
            for j in range(case["checks"])]


def run_loop(case):
    """One task through the loop. Returns its measured record."""
    state = first_attempt(case)
    record = {"turns": 0, "repaired": 0, "broken": 0,
              "green_at": 0 if all(state) else None}
    while not all(state) and record["turns"] < TURN_BUDGET:
        record["turns"] += 1
        turn = record["turns"]
        for j in range(case["checks"]):
            if not state[j]:
                if _uniform(SEED, "fix", case["id"], j, turn) \
                        < REPAIR_RATE:
                    state[j] = True
                    record["repaired"] += 1
            elif _uniform(SEED, "break", case["id"], j, turn) \
                    < REGRESSION_RATE:
                state[j] = False
                record["broken"] += 1
        if all(state):
            record["green_at"] = turn
    record["final_passed"] = sum(state)
    record["exhausted"] = not all(state)
    return record


def measure():
    total = one_shot = final = 0
    green_by_turn = [0] * (TURN_BUDGET + 1)
    exhausted = repaired = broken = turns = 0
    for c in d.GOLDEN:
        total += c["checks"]
        one_shot += sum(first_attempt(c))
        r = run_loop(c)
        final += r["final_passed"]
        repaired += r["repaired"]
        broken += r["broken"]
        turns += r["turns"]
        if r["green_at"] is not None:
            green_by_turn[r["green_at"]] += 1
        if r["exhausted"]:
            exhausted += 1
    return {
        "total": total, "one_shot": one_shot, "final": final,
        "one_shot_rate": one_shot / total, "final_rate": final / total,
        "green_by_turn": green_by_turn, "exhausted": exhausted,
        "repaired": repaired, "broken": broken,
        "avg_turns": turns / len(d.GOLDEN),
    }


def show_contract():
    print("=== THE LOOP CONTRACT, AS SET ===")
    print("turn: read the failing checks, plan the repair, edit,")
    print("      run the suite, report what changed")
    print(f"repair rate {REPAIR_RATE:.2f} per failing check per turn")
    print(f"regression rate {REGRESSION_RATE:.2f} per passing check "
          "per turn")
    print(f"turn budget {TURN_BUDGET}; stop early when fully green")
    print("budget exhausted with red checks: report, never merge "
          "quietly")


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    m = measure()
    print("=== THE LOOP, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{m['total']} checks")
    print(f"one shot (Lesson 7 naive)    check pass rate "
          f"{m['one_shot_rate']:.3f}")
    print(f"with the loop (budget {TURN_BUDGET})      check pass rate "
          f"{m['final_rate']:.3f}")
    print("Tasks fully green, by the turn they turned green:")
    labels = ["first attempt"] + [f"repair turn {t}"
                                  for t in range(1, TURN_BUDGET + 1)]
    for label, count in zip(labels, m["green_by_turn"]):
        print(f"  {label:<16} {count}")
    print(f"Still red at the budget: {m['exhausted']} of "
          f"{len(d.GOLDEN)} tasks, reported not merged")
    print(f"Checks repaired across all turns: {m['repaired']}; "
          f"checks broken by repairs: {m['broken']}")
    print(f"Average repair turns per task: {m['avg_turns']:.2f}")
    print("agentloop demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
