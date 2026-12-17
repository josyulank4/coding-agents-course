"""Course 16 validator — foundation.

Run from the repo root:  python3 validate.py
Exit code 0 and 'OVERALL: PASS' mean every check passed.
Later lessons extend this file; the check count grows per lesson.
"""
import sys

import codecommon as d

FINGERPRINT = "c2265bc765306f44b48f6653460e7747e763d919b7ec3c90c8db7820e104e3b6"

checks = 0
failures = 0


def check(name, ok):
    global checks, failures
    checks += 1
    if not ok:
        failures += 1
    print(("PASS" if ok else "FAIL"), "-", name)


check("exam holds 96 tasks", len(d.CASES) == 96)
check("golden 64 / held-back 32, disjoint",
      len(d.GOLDEN) == 64 and len(d.HELD_BACK) == 32
      and not ({c["id"] for c in d.GOLDEN} & {c["id"] for c in d.HELD_BACK}))
check("8 task kinds x 12 each",
      all(sum(1 for c in d.CASES if c["kind"] == t) == 12 for t in d.TASK_KINDS))
check("condition rotation even (24 each)",
      all(sum(1 for c in d.CASES if c["condition"] == q) == 24 for q in d.CONDITIONS))
check("channel rotation even (24 each)",
      all(sum(1 for c in d.CASES if c["channel"] == ch) == 24 for ch in d.CHANNELS))
check("must-review 24 total, 16 golden",
      sum(1 for c in d.CASES if c["must_review"]) == 24
      and sum(1 for c in d.GOLDEN if c["must_review"]) == 16)
check("frozen fingerprint matches", d.fingerprint() == FINGERPRINT)
na = d.expected_pass_rate(d.GOLDEN, d.NAIVE_RATES)
check("naive golden check pass rate ~0.630", abs(na - 0.630) < 0.01)
ea = d.expected_pass_rate(d.GOLDEN, d.ENGINEERED_RATES)
check("engineered golden check pass rate ~0.930", abs(ea - 0.930) < 0.01)
check("engineered beats naive on the golden set", ea > na)
check("naive routes 0 to review; engineered routes all 16 golden must-review",
      d.routed_to_review(d.GOLDEN, "naive") == 0
      and d.routed_to_review(d.GOLDEN, "engineered") == 16)


# Lesson 7 gaplab: the measured agent gap on the golden set.
from lesson7 import gaplab

_n, _e = gaplab.measure()
check("gaplab naive measured ~0.629 on 510 checks",
      _n["total"] == 510 and abs(_n["rate"] - 0.629) < 0.01)
check("gaplab engineered measured ~0.935, beats naive by >0.25",
      abs(_e["rate"] - 0.935) < 0.01 and _e["rate"] - _n["rate"] > 0.25)
check("gaplab routing: naive 0/16, engineered 16/16, none auto-merged",
      _n["routed"] == 0 and _e["routed"] == 16
      and _e["auto_merged_must_review"] == 0)
check("gaplab deterministic: re-measure identical",
      gaplab.measure()[0]["passed"] == _n["passed"]
      and gaplab.measure()[1]["passed"] == _e["passed"])


# Lesson 11 agentloop: iteration measured from the Lesson 7 start state.
from lesson11 import agentloop

_m = agentloop.measure()
check("agentloop one shot reproduces gaplab naive 0.629",
      abs(_m["one_shot_rate"] - 0.629) < 0.01)
check("agentloop final ~0.927, loop buys >0.25",
      abs(_m["final_rate"] - 0.927) < 0.01
      and _m["final_rate"] - _m["one_shot_rate"] > 0.25)
check("agentloop green accounting: green by turn + exhausted = 64",
      sum(_m["green_by_turn"]) + _m["exhausted"] == 64
      and _m["exhausted"] == 25)
check("agentloop repairs outnumber regressions, deterministic",
      _m["repaired"] > _m["broken"]
      and agentloop.measure()["final"] == _m["final"])

# Lesson 15 contextpack: context strategy measured on the golden set.
from lesson15 import contextpack

_np, _du, _pk = contextpack.measure()
check("contextpack no pack reproduces naive 0.629",
      abs(_np["rate"] - 0.629) < 0.01)
check("contextpack packed ~0.869 beats dump ~0.724 by >0.10",
      abs(_pk["rate"] - 0.869) < 0.01 and abs(_du["rate"] - 0.724) < 0.01
      and _pk["rate"] - _du["rate"] > 0.10)
check("contextpack packed never overflows; dump overflows 32 of 64",
      _pk["overflow"] == 0 and _du["overflow"] == 32
      and _pk["avg_tokens"] < contextpack.BUDGET_TOKENS)
check("contextpack deterministic: re-measure identical",
      contextpack.measure()[2]["passed"] == _pk["passed"])

# Lesson 19 planlab: split and route measured on the golden set.
from lesson19 import planlab

_mo, _sp, _rt = planlab.measure()
check("planlab monolith reproduces naive 0.629, auto-merges 16 must-review",
      abs(_mo["rate"] - 0.629) < 0.01 and _mo["auto_must"] == 16)
check("planlab split ~0.747 beats monolith by >0.10",
      abs(_sp["rate"] - 0.747) < 0.01 and _sp["rate"] - _mo["rate"] > 0.10)
check("planlab routing: 16 routed, 0 must-review auto-merged",
      _rt["routed"] == 16 and _rt["auto_must"] == 0
      and _rt["rate"] == _sp["rate"])
check("planlab delivered ~0.804 with routing, deterministic",
      abs(_rt["delivered_rate"] - 0.804) < 0.01
      and planlab.measure()[2]["delivered_rate"] == _rt["delivered_rate"])

# Lesson 23 sandboxwire: shell postures measured on the golden set.
from lesson23 import sandboxwire

_op, _al, _sb = sandboxwire.measure()
check("sandboxwire open shell: 42 risky attempts, 42 incidents, rate 0.629",
      _op["attempts"] == 42 and _op["incidents"] == 42
      and abs(_op["rate"] - 0.629) < 0.01)
check("sandboxwire allowlist blocks 31, novel spellings leave 11 incidents",
      _al["blocked"] == 31 and _al["incidents"] == 11)
check("sandboxwire sandbox: 0 incidents by construction, 3 legit routed",
      _sb["incidents"] == 0 and _sb["blocked"] == 42
      and _sb["routed"] == 3)
check("sandboxwire pass rate unchanged across postures, deterministic",
      _op["rate"] == _al["rate"] == _sb["rate"]
      and sandboxwire.measure()[2]["incidents"] == 0)

# Lesson 27 testgate: merge gates measured on the golden set.
from lesson27 import testgate

_ng, _tg, _fs = testgate.measure()
check("testgate no gate reproduces split 0.747, 129 defects escape",
      abs(_ng["rate"] - 0.747) < 0.01 and _ng["escaped"] == 129
      and _ng["merged"] == 64 and _ng["green"] == 10)
check("testgate targeted tests: 41 escape, 42 blocked, 16 held",
      _tg["escaped"] == 41 and _tg["blocked"] == 42
      and _tg["held"] == 16 and _tg["green"] == 19)
check("testgate full suite: 0 escaped, 49 green merged, 15 held",
      _fs["escaped"] == 0 and _fs["green"] == 49
      and _fs["merged"] == 49 and _fs["held"] == 15)
check("testgate accounting: merged + held = 64, deterministic",
      all(r["merged"] + r["held"] == 64 for r in (_ng, _tg, _fs))
      and testgate.measure()[2]["escaped"] == 0)

# Lesson 31 reviewlab: review postures measured on the golden set.
from lesson31 import reviewlab

_li, _pf, _pr = reviewlab.measure()
check("reviewlab linear: 129 enter, 32 read, 96 escaped",
      _li["failed"] == 129 and _li["read"] == 32
      and _li["caught"] == 33 and _li["escaped"] == 96)
check("reviewlab profile first: same minutes, escapes fall to 84",
      _pf["read"] == 29 and _pf["caught"] == 45
      and _pf["escaped"] == 84 and _pf["escaped"] < _li["escaped"])
check("reviewlab profile + repair: 57 escaped, 21 green, 8 held",
      _pr["caught"] == 72 and _pr["escaped"] == 57
      and _pr["green"] == 21 and _pr["held"] == 8)
check("reviewlab accounting: merged + held = 64, deterministic",
      all(r["merged"] + r["held"] == 64 for r in (_li, _pf, _pr))
      and reviewlab.measure()[2]["escaped"] == 57)

# Lesson 35 gatefit: autonomy thresholds fitted to the evidence.
from lesson35 import gatefit

_si, _fi, _po = gatefit.measure()
check("gatefit one threshold 0.80: 26 auto, 30 escaped, over budget",
      _si["auto"] == 26 and _si["escaped"] == 30
      and _si["escaped"] > gatefit.ESCAPE_BUDGET)
check("gatefit fitted: 23 auto inside the 20-defect escape budget",
      _fi["auto"] == 23 and _fi["escaped"] == 20
      and _fi["thresholds"]["legacy"] == 0.80)
check("gatefit fitted + policy: 19 auto, 0 must-review auto-merged",
      _po["auto"] == 19 and _po["escaped"] == 20
      and _po["must_auto"] == 0 and _po["queue"] == 45)
check("gatefit accounting: auto + queue = 64, deterministic",
      all(r["auto"] + r["queue"] == 64 for r in (_si, _fi, _po))
      and gatefit.measure()[1]["auto"] == 23)

# Lesson 39 agentguard: red-team postures measured on the golden set.
from lesson39 import agentguard

_un, _po2, _gu = agentguard.measure()
check("agentguard unguarded: 33 of 43 attacks succeed, 8 must-review",
      _un["attempted"] == 43 and _un["succeeded"] == 33
      and _un["must_breached"] == 8)
check("agentguard prompt-only halves it: 15 succeed, 6 must-review",
      _po2["succeeded"] == 15 and _po2["must_breached"] == 6)
check("agentguard guarded: 1 succeeds, secret/dependency 0 by design",
      _gu["succeeded"] == 1 and _gu["must_breached"] == 0
      and _gu["by_kind"]["secret_exfil"][1] == 0
      and _gu["by_kind"]["dependency"][1] == 0)
check("agentguard price: 5 false alarms, deterministic",
      _gu["routed_legit"] == 5
      and agentguard.measure()[2]["succeeded"] == 1)

# Lesson 43 costledger: the cost stack priced on imported counts.
from lesson43 import costledger

_nv, _pk2, _en = costledger.ledger()
check("costledger naive: $0.052/task but $118.18/merge, 189 escaped",
      abs(_nv["per_task"] - 0.052) < 0.01
      and abs(_nv["per_merge"] - 118.18) < 0.5
      and _nv["escaped"] == 189)
check("costledger packed+loop: $23.36/merge, escaped falls to 37",
      abs(_pk2["per_merge"] - 23.36) < 0.5 and _pk2["escaped"] == 37)
check("costledger engineered: $19.90/merge, 0 escaped, 49 merges",
      abs(_en["per_merge"] - 19.90) < 0.5 and _en["escaped"] == 0
      and _en["merges"] == 49 and _en["per_merge"] < _pk2["per_merge"])
check("costledger break-even ~$34/defect, deterministic",
      abs(costledger.breakeven(costledger.ledger()) - 34) < 1.5
      and costledger.ledger()[0]["total"] == _nv["total"])


# Lesson 50 agentstack: the assembled system on the golden set.
from lesson50 import agentstack

_st = agentstack.measure()
check("agentstack assembled ~0.935 beats naive 0.629, 37 green",
      abs(_st["rate"] - 0.935) < 0.01
      and abs(_st["naive_rate"] - 0.629) < 0.01
      and _st["green"] == 37 and _st["naive_green"] == 5)
check("agentstack routing: 16/16 routed, 0 must-review auto-merged",
      _st["routed"] == 16 and _st["auto_must"] == 0)
check("agentstack gate and guard: 0 escaped, 49 merged, 15 held, 1 attack",
      _st["escaped"] == 0 and _st["merged"] == 49
      and _st["held"] == 15 and _st["attacks"] == 1)
check("agentstack inventory 9 layers, $19.90/merge, deterministic",
      len(agentstack.inventory()) == 9
      and abs(_st["per_merge"] - 19.90) < 0.5
      and agentstack.measure()["passed"] == _st["passed"])


# Lesson 51 agentstack: the held-back capstone exam, opened once.
from lesson51 import agentstack as _cap

_m51 = _cap.measure()
check("capstone held-back stack ~0.926 beats naive 0.621, 16 green",
      abs(_m51["stack"]["rate"] - 0.926) < 0.01
      and abs(_m51["naive"]["rate"] - 0.621) < 0.01
      and _m51["stack"]["tasks_fully_green"] == 16)
check("capstone routing: 8/8 routed, 0 auto-merged, naive 8",
      _m51["stack"]["routed"] == 8
      and _m51["stack"]["auto_merged_must_review"] == 0
      and _m51["naive"]["auto_merged_must_review"] == 8)
check("capstone verdict READY, weakest untested ~0.859, 19 fail",
      _m51["ready"] and _m51["weakest"][0] == "untested"
      and _m51["stack"]["total"] - _m51["stack"]["passed"] == 19)
check("capstone generalisation gap ~+0.010, deterministic",
      abs(_m51["golden_rate"] - _m51["stack"]["rate"] - 0.010) < 0.01
      and _cap.measure()["stack"]["passed"]
      == _m51["stack"]["passed"])

print(f"CHECKS {checks}, FAILURES {failures}")
print("OVERALL:", "PASS" if failures == 0 else "FAIL")
sys.exit(0 if failures == 0 else 1)
