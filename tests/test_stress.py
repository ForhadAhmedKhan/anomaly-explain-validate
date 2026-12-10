from adapters.synthetic_subsea import build, random_plan
from core.stress import run_seed


def test_random_plan_is_reproducible_and_differs_by_seed():
    assert random_plan(1) == random_plan(1)
    assert random_plan(1) != random_plan(2)


def test_random_plan_never_overlaps_and_fits_the_data():
    for seed in range(1, 21):
        plan = random_plan(seed)
        assert len(plan) == 8
        spans = sorted((start, start + length) for _, _, start, length, _ in plan)
        assert spans[0][0] >= 0 and spans[-1][1] <= 30 * 144
        for (_, end), (next_start, _) in zip(spans, spans[1:]):
            assert end <= next_start


def test_build_accepts_a_custom_plan():
    _, truth = build(seed=3, plan=random_plan(3))
    assert len(truth) == 8


def test_default_build_is_unchanged():
    _, truth = build()
    assert len(truth) == 9


def test_harness_flags_an_explainer_that_invents_numbers(tmp_path):
    report = run_seed(1, lambda ev: "A sensor anomaly lasted 9999 minutes.",
                      out_dir=str(tmp_path), delay=0)
    assert report["explained"] == report["events"] > 0
    assert report["bad_number_explanations"] == report["explained"]
    assert any(f["check"] == "numbers" for f in report["failures"])