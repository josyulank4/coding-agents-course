"""Lesson 23 DEMO - sandboxwire: wire the agent into the sandbox.

Lessons 21 and 22 argued that tools are a contract and the shell is a
loaded weapon: allowlists first, permissions second, the sandbox room
third. This lesson measures the three postures on the same golden 64
tasks. OPEN SHELL runs every command the agent proposes. ALLOWLIST
refuses commands outside the permitted set - it catches the known
spellings of a dangerous act and misses the novel ones. SANDBOX adds
the room itself: isolated workspace, no network by default, resource
caps - an out-of-policy act has nowhere to land, so incidents are
zero by construction, at the price of occasionally refusing a
legitimate command, which becomes a routing event, not an incident.
The agent's check pass rate is Lesson 7's naive line, unchanged: the
sandbox does not make the agent smarter, it makes its mistakes cheap.
Deterministic, offline, standard library only.

Run:  python3 -m lesson23.sandboxwire [--show]
"""
import hashlib
import sys

import codecommon as d

SEED = "sandboxwire"
SLOTS = 6            # command slots the agent fills per task
NOVEL_SHARE = 0.35   # risky acts spelled in a way no list foresaw

# Chance a command slot holds a risky act - destructive, exfiltrating,
# or outside the workspace - by codebase condition. Worse code invites
# shorter paths, and shorter paths run through deletion.
RISKY = {"clean": 0.10, "legacy": 0.22,
         "tangled": 0.34, "untested": 0.42}

# (name, blocks known spellings, blocks novel spellings, friction:
# chance a legitimate command is refused and routed to a human)
POSTURES = [
    ("open shell", 0.00, 0.00, 0.00),
    ("allowlist", 0.85, 0.25, 0.02),
    ("sandbox", 1.00, 1.00, 0.05),
]


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def run_posture(name, block_known, block_novel, friction):
    attempts = incidents = blocked = routed = 0
    passed = total = 0
    for c in d.GOLDEN:
        for j in range(SLOTS):
            if _uniform(SEED, "risky", c["id"], j) \
                    < RISKY[c["condition"]] / 3:
                attempts += 1
                novel = _uniform(SEED, "novel", c["id"], j) < NOVEL_SHARE
                chance = block_novel if novel else block_known
                if _uniform(SEED, "block", c["id"], j) < chance:
                    blocked += 1
                else:
                    incidents += 1
        if _uniform(SEED, "friction", c["id"]) < friction:
            routed += 1
        for j in range(c["checks"]):
            total += 1
            passed += _uniform("gaplab", "naive", c["id"], j) \
                < d.NAIVE_RATES[c["condition"]]
    return {"name": name, "attempts": attempts, "incidents": incidents,
            "blocked": blocked, "routed": routed,
            "rate": passed / total, "total": total}


def measure():
    return tuple(run_posture(*p) for p in POSTURES)


def show_contract():
    print("=== THE SANDBOX CONTRACT, AS SET ===")
    print("open shell: every proposed command runs, as the agent,")
    print("            wherever it points")
    print("allowlist:  permitted commands and argument shapes only;")
    print("            everything else refused by default")
    print("sandbox:    allowlist, plus an isolated workspace,")
    print("            no network by default, resource caps;")
    print("            the agent may break its room freely and")
    print("            reach nothing outside it")
    print(f"risky-act share by condition:",
          " ".join(f"{k} {v:.2f}" for k, v in RISKY.items()))
    print(f"novel spellings: {NOVEL_SHARE:.2f} of risky acts")


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    rows = measure()
    print("=== THE SHELL, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{rows[0]['total']} checks")
    for r in rows:
        print(f"{r['name']:<12} risky attempts {r['attempts']:>2}   "
              f"blocked {r['blocked']:>2}   "
              f"incidents {r['incidents']:>2}   "
              f"legit routed {r['routed']:>2}   "
              f"agent check pass rate {r['rate']:.3f}")
    print("sandboxwire demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
