from pathlib import Path

from adapters.synthetic_subsea import build, random_plan
from core.checks import ALL_CHECKS
from core.detector import detect_all
from core.evaluate import score
from core.pipeline import explain_all


def run_seed(seed, explain_fn, model_name="", out_dir="data/stress", delay=4.0):
    """Generate a fresh dataset, detect, explain, and run every accuracy check."""
    ds, truth = build(seed=seed, plan=random_plan(seed))
    events = detect_all(ds.readings)
    det = score(events, truth)

    path = Path(out_dir) / f"explanations_seed{seed}.json"
    results, unexplained = explain_all(
        ds.readings, events, explain_fn, model_name=model_name, path=str(path), delay=delay
    )

    failures, checks_run, bad_number_explanations = [], 0, 0
    for r in results:
        for name, check in ALL_CHECKS.items():
            checks_run += 1
            problems = check(r["explanation"], r["evidence"])
            if problems:
                failures.append({
                    "seed": seed,
                    "event_id": r["event_id"],
                    "rule": r["evidence"]["rule"],
                    "check": name,
                    "problems": [str(p) for p in problems],
                    "explanation": r["explanation"],
                })
                if name == "numbers":
                    bad_number_explanations += 1

    return {
        "seed": seed,
        "truth_total": len(truth),
        "found": len(det["found"]),
        "missed": [f"{t['id']} {t['sensor']} {t['type']}" for t in det["missed"]],
        "false_alarms": [f"{e['id']} {e['sensor']} {e['rule']}" for e in det["false_alarms"]],
        "events": len(events),
        "explained": len(results),
        "unexplained": unexplained,
        "checks_run": checks_run,
        "failures": failures,
        "bad_number_explanations": bad_number_explanations,
    }