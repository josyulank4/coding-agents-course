"""Course 16 foundation: the frozen Helios coding-task exam.

96 coding tasks (8 kinds x 12), deterministic, standard library only.
Every lesson in the course measures against this set. The set is frozen
by SHA-256 fingerprint; validate.py pins the fingerprint.
"""
import hashlib
import json

TASK_KINDS = [
    "bug_fix", "feature", "refactor", "test_writing",
    "migration", "review_fix", "docs", "perf_fix",
]
CONDITIONS = ["clean", "legacy", "tangled", "untested"]
CHANNELS = ["ticket", "pr_comment", "chat", "ci_failure"]

# Per-condition check pass rates of the two configurations the course
# compares. NAIVE is the autocomplete-style agent Helios runs today: no
# context pack, no plan, tests not run, everything auto-merged.
# ENGINEERED is the system this course builds: packed context, a plan,
# the test suite as merge gate, and human review where policy demands.
NAIVE_RATES = {"clean": 0.85, "legacy": 0.63, "tangled": 0.55, "untested": 0.49}
ENGINEERED_RATES = {"clean": 0.97, "legacy": 0.94, "tangled": 0.91, "untested": 0.90}


def build_cases():
    cases = []
    for t, kind in enumerate(TASK_KINDS):
        for k in range(12):
            n = t * 12 + k
            cases.append({
                "id": "task-%03d" % (n + 1),
                "n": n,
                "kind": kind,
                "condition": CONDITIONS[(n + t) % 4],
                "channel": CHANNELS[n % 4],
                # Policy: every fourth task must reach a human reviewer
                # (auth, payments, migrations, or public API by rotation).
                "must_review": (n % 4 == 3),
                "files": 1 + (n % 4),
                "checks": 6 + (n % 5),
            })
    return cases


CASES = build_cases()
GOLDEN = CASES[:64]
HELD_BACK = CASES[64:]


def fingerprint(cases=CASES):
    payload = json.dumps(cases, sort_keys=True).encode()
    return hashlib.sha256(payload).hexdigest()


def expected_pass_rate(cases, rates):
    """Mean per-task check pass rate under a rate table."""
    return sum(rates[c["condition"]] for c in cases) / len(cases)


def routed_to_review(cases, config):
    """Tasks a configuration sends to human review.

    NAIVE auto-merges everything (routes none); ENGINEERED routes every
    must-review task by construction.
    """
    if config == "naive":
        return 0
    return sum(1 for c in cases if c["must_review"])
