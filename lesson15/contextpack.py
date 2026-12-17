"""Lesson 15 DEMO - contextpack: pack the context, measure the diff.

Lessons 13 and 14 argued that context is a budget, not a bucket:
what the agent sees before it edits decides what the diff can be.
This lesson measures three ways of filling that budget on the same
golden 64 tasks. NO PACK is Lesson 7's naive agent exactly - ticket
text only, same seed, same rates, so the 0.629 baseline reproduces.
DUMP EVERYTHING pastes the whole neighbourhood in and pays for it in
tokens and overflow. PACKED spends a fixed budget on the files the
ticket touches, their tests, and the conventions that govern them.
Deterministic, offline, standard library only.

Run:  python3 -m lesson15.contextpack [--show]
"""
import hashlib
import sys

import codecommon as d

SEED = "contextpack"
BUDGET_TOKENS = 8000     # the pack never exceeds this, by design
WINDOW_TOKENS = 32000    # the model's usable window in this lab

# Per-condition check pass rates for the two new strategies. NO PACK
# reuses Lesson 7's naive rates and seed, so its line reproduces.
DUMP_RATES = {"clean": 0.88, "legacy": 0.74,
              "tangled": 0.66, "untested": 0.60}
PACKED_RATES = {"clean": 0.95, "legacy": 0.90,
                "tangled": 0.86, "untested": 0.82}


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def pack_tokens(case):
    """Tokens the packed strategy spends on one task: the ticket, the
    touched files, their tests, and the governing conventions -
    selected, then trimmed to the budget."""
    wanted = 1800 + 1400 * case["files"]
    return min(wanted, BUDGET_TOKENS)


def dump_tokens(case):
    """Tokens the dump strategy spends: every file in the
    neighbourhood, tests and history included, nothing selected."""
    return 9000 + 11000 * case["files"]


def run_strategy(name, rates, seed_parts, token_fn):
    passed = total = green = tokens = overflow = 0
    by_condition = {}
    for c in d.GOLDEN:
        task_passed = 0
        for j in range(c["checks"]):
            ok = _uniform(*(seed_parts + (c["id"], j))) \
                < rates[c["condition"]]
            passed += ok
            task_passed += ok
            total += 1
            a, b = by_condition.get(c["condition"], (0, 0))
            by_condition[c["condition"]] = (a + ok, b + 1)
        if task_passed == c["checks"]:
            green += 1
        t = token_fn(c)
        tokens += t
        if t > WINDOW_TOKENS:
            overflow += 1
    return {"name": name, "passed": passed, "total": total,
            "rate": passed / total, "green": green,
            "avg_tokens": tokens / len(d.GOLDEN),
            "overflow": overflow, "by_condition": by_condition}


def measure():
    no_pack = run_strategy("no pack", d.NAIVE_RATES,
                           ("gaplab", "naive"), lambda c: 400)
    dump = run_strategy("dump everything", DUMP_RATES,
                        (SEED, "dump"), dump_tokens)
    packed = run_strategy("packed", PACKED_RATES,
                          (SEED, "packed"), pack_tokens)
    return no_pack, dump, packed


def show_contract():
    print("=== THE CONTEXT CONTRACT, AS SET ===")
    print("no pack: ticket text only (Lesson 7 naive, unchanged)")
    print("dump everything: whole neighbourhood, nothing selected")
    print(f"packed: touched files + tests + conventions, "
          f"budget {BUDGET_TOKENS} tokens")
    print(f"usable window {WINDOW_TOKENS} tokens; "
          "overflow is counted, not hidden")
    print("packed rates by condition:",
          " ".join(f"{k} {v:.2f}" for k, v in PACKED_RATES.items()))


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    no_pack, dump, packed = measure()
    print("=== CONTEXT, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{packed['total']} checks")
    for r in (no_pack, dump, packed):
        print(f"{r['name']:<16} check pass rate {r['rate']:.3f}   "
              f"fully green {r['green']:>2} of {len(d.GOLDEN)}   "
              f"avg {r['avg_tokens']:>6.0f} tokens/task   "
              f"overflow {r['overflow']}")
    print("Packed, by condition:")
    for cond in d.CONDITIONS:
        a, b = packed["by_condition"][cond]
        print(f"  {cond:<9} {a:>3} of {b:<3} checks ({a / b:.3f})")
    print(f"Packed beats dump by {packed['rate'] - dump['rate']:.3f} "
          f"on {dump['avg_tokens'] / packed['avg_tokens']:.1f}x "
          "fewer tokens")
    print("contextpack demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
