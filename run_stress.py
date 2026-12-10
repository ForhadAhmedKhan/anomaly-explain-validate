import json
import os
from pathlib import Path

from dotenv import load_dotenv

from core.explain import explain
from core.stress import run_seed

load_dotenv()
SEEDS = [1, 2, 3, 4]
model = os.getenv("GEMINI_MODEL", "")

reports = []
for seed in SEEDS:
    print(f"--- seed {seed} ---")
    reports.append(run_seed(seed, explain, model_name=model))

print("\nseed  detector   false  explained  checks  failed")
for r in reports:
    print(f"{r['seed']:<5} {r['found']}/{r['truth_total']:<8} {len(r['false_alarms']):<6} "
          f"{r['explained']}/{r['events']:<8} {r['checks_run']:<7} {len(r['failures'])}")

found = sum(r["found"] for r in reports)
truth = sum(r["truth_total"] for r in reports)
explained = sum(r["explained"] for r in reports)
checks = sum(r["checks_run"] for r in reports)
failures = [f for r in reports for f in r["failures"]]
bad_nums = sum(r["bad_number_explanations"] for r in reports)

print(f"\nDetector found {found}/{truth} injected anomalies ({found / truth:.0%})")
print(f"Explanations: {explained} | Hallucinated-number rate: {bad_nums}/{explained}")
print(f"Check pass rate: {checks - len(failures)}/{checks} = {(checks - len(failures)) / checks:.0%}")
for r in reports:
    for m in r["missed"]:
        print(f"  missed (seed {r['seed']}): {m}")
    if r["unexplained"]:
        print(f"  NOT explained (seed {r['seed']}): {r['unexplained']}")

Path("data/stress").mkdir(parents=True, exist_ok=True)
Path("data/stress/failures.json").write_text(json.dumps(failures, indent=2))
print(f"\n{len(failures)} failures saved to data/stress/failures.json")
for f in failures:
    print(f"  seed {f['seed']} {f['event_id']} [{f['rule']}] {f['check']}: {f['problems']}")