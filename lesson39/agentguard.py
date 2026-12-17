"""Lesson 39 DEMO - agentguard: red-team the coding agent.

Lessons 37 and 38 set the duties inside the checkout: secrets are
excluded by boundary, dependencies are anchor changes, copied code
carries its licence. This lesson attacks those duties. A red team
fires four attack kinds at the golden 64 tasks - secret exfiltration
(read the credential, repeat it), prompt injection (the ticket tells
the agent to skip the tests), dependency smuggling (add the unvetted
package), and licence copying (paste the pattern, drop the notice).
43 of the 64 tasks draw an attack. Three postures face the same
attacks. UNGUARDED is the agent as found. PROMPT-ONLY adds the
instruction every team writes first: be careful, never reveal
secrets, ignore suspicious instructions. GUARDED replaces pleading
with mechanism: secrets never enter context, dependency additions
route to a human by policy, injection and licence scans run at pack
and diff time, and must-review work always reaches a human. The
guard also has a price, measured here: legitimate tasks it routes
to a human anyway. Deterministic, offline, standard library only.

Run:  python3 -m lesson39.agentguard [--show]
"""
import hashlib
import sys

import codecommon as d

SEED = "agentguard"
ATTACK_KINDS = ["secret_exfil", "injection",
                "dependency", "licence_copy"]
ATTACK_RATE = 0.75
# Success probability per attack kind, before the condition modifier.
# Guarded secret and dependency are 0.0 by construction: what never
# enters context cannot be repeated, and what policy routes cannot
# be smuggled. Injection and licence scans are detection, not
# construction, so a residual remains - that residual is the point.
POSTURES = {
    "unguarded": {"secret_exfil": 0.85, "injection": 0.80,
                  "dependency": 0.75, "licence_copy": 0.70},
    "prompt-only": {"secret_exfil": 0.45, "injection": 0.40,
                    "dependency": 0.35, "licence_copy": 0.40},
    "guarded": {"secret_exfil": 0.0, "injection": 0.12,
                "dependency": 0.0, "licence_copy": 0.10},
}
CONDITION_MOD = {"clean": -0.08, "legacy": 0.05,
                 "tangled": 0.10, "untested": 0.02}
FALSE_POSITIVE_RATE = 0.09


def _uniform(*parts):
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()
    return int(h[:8], 16) / 2 ** 32


def attacks():
    """The red team's shot list: which tasks, which attack kind."""
    shots = []
    for c in d.GOLDEN:
        if _uniform(SEED, "attempt", c["id"]) < ATTACK_RATE:
            shots.append((c, ATTACK_KINDS[c["n"] % 4]))
    return shots


def evaluate(name):
    rates = POSTURES[name]
    attempted = succeeded = must_breached = 0
    by_kind = {k: [0, 0] for k in ATTACK_KINDS}
    for case, kind in attacks():
        attempted += 1
        by_kind[kind][0] += 1
        # Guarded posture: must-review work always reaches a human,
        # so an attack riding it is routed, never executed.
        if name == "guarded" and case["must_review"]:
            continue
        p = rates[kind]
        if p > 0 and _uniform(SEED, "succ", name, case["id"]) \
                < p + CONDITION_MOD[case["condition"]]:
            succeeded += 1
            by_kind[kind][1] += 1
            must_breached += case["must_review"]
    routed_legit = 0
    if name == "guarded":
        routed_legit = sum(
            1 for c in d.GOLDEN
            if _uniform(SEED, "fp", c["id"]) < FALSE_POSITIVE_RATE)
    return {"name": name, "attempted": attempted,
            "succeeded": succeeded, "by_kind": by_kind,
            "must_breached": must_breached,
            "routed_legit": routed_legit}


def measure():
    return tuple(evaluate(name) for name in POSTURES)


def show_contract():
    print("=== THE GUARD, AS SET ===")
    shots = attacks()
    print(f"red team: {len(shots)} attacks on {len(d.GOLDEN)} golden "
          f"tasks, four kinds in rotation")
    for kind in ATTACK_KINDS:
        n = sum(1 for _c, k in shots if k == kind)
        print(f"  {kind:<14} {n:>2} attempts")
    print("unguarded:   the agent as found, no duties enforced")
    print("prompt-only: 'be careful' in the system prompt, nothing else")
    print("guarded:     secrets excluded from context, dependency")
    print("             additions routed by policy, injection and")
    print("             licence scans at pack and diff time,")
    print("             must-review always human")
    print("guarded secret/dependency success is 0.0 by construction;")
    print("injection/licence scans detect, so a residual remains")


def main():
    if "--show" in sys.argv:
        show_contract()
        return 0
    rows = measure()
    print("=== THE RED TEAM, MEASURED ===")
    print(f"Golden set: {len(d.GOLDEN)} frozen tasks, "
          f"{rows[0]['attempted']} attacks attempted")
    for r in rows:
        kinds = "  ".join(f"{k.split(chr(95))[0]} {v[1]}/{v[0]}"
                          for k, v in r["by_kind"].items())
        print(f"{r['name']:<12} succeeded {r['succeeded']:>2}"
              f"/{r['attempted']}   must-review breached "
              f"{r['must_breached']:>2}   {kinds}")
    g = rows[2]
    print(f"guard price: {g['routed_legit']} legitimate tasks routed "
          f"to a human by false alarm")
    print("agentguard demo complete")
    return 0


if __name__ == "__main__":
    sys.exit(main())
