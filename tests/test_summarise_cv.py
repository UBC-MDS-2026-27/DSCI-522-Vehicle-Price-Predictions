from math import sqrt

import pandas as pd
import pytest

from src.summarise_cv import summarise_cv


def test_known_fold_and_summary_values():
    """Normal case: produce the expected tables and sample deviations."""
    folds, summary = summarise_cv(
        {
            "test_mae": [-100, -200, -300],
            "test_r2": [0.2, 0.4, 0.6],
        }
    )

    expected_folds = pd.DataFrame(
        {
            "Fold": [1, 2, 3],
            "MAE (USD)": [100.0, 200.0, 300.0],
            "R_squared": [0.2, 0.4, 0.6],
        }
    )
    expected_summary = pd.DataFrame(
        {
            "Statistic": ["mean", "std"],
            "MAE (USD)": [200.0, 100.0],
            "R_squared": [0.4, 0.2],
        }
    )

    pd.testing.assert_frame_equal(folds, expected_folds, check_dtype=False)
    pd.testing.assert_frame_equal(summary, expected_summary, check_dtype=False)


def test_series_inputs_negative_r2_and_extra_entries():
    """Normal case: retain negative R-squared and ignore timing entries."""
    folds, summary = summarise_cv(
        {
            "test_mae": pd.Series([-50, -150]),
            "test_r2": pd.Series([-0.5, 0.5]),
            "fit_time": [0.01, 0.02],
        }
    )

    assert folds["MAE (USD)"].tolist() == [50.0, 150.0]
    assert folds["R_squared"].tolist() == [-0.5, 0.5]

    stats = summary.set_index("Statistic")
    assert stats.loc["mean", "MAE (USD)"] == pytest.approx(100.0)
    assert stats.loc["std", "MAE (USD)"] == pytest.approx(sqrt(5000))
    assert stats.loc["mean", "R_squared"] == pytest.approx(0.0)
    assert stats.loc["std", "R_squared"] == pytest.approx(sqrt(0.5))


def test_two_perfect_folds():
    """Edge case: allow zero errors and zero variation across two folds."""
    folds, summary = summarise_cv({"test_mae": [0.0, 0.0], "test_r2": [1.0, 1.0]})

    assert folds["Fold"].tolist() == [1, 2]
    assert folds["MAE (USD)"].tolist() == [0.0, 0.0]

    stats = summary.set_index("Statistic")
    assert stats.loc["mean", "MAE (USD)"] == pytest.approx(0.0)
    assert stats.loc["std", "MAE (USD)"] == pytest.approx(0.0)
    assert stats.loc["mean", "R_squared"] == pytest.approx(1.0)
    assert stats.loc["std", "R_squared"] == pytest.approx(0.0)


@pytest.mark.parametrize(
    "cv_results",
    [
        None,
        {"test_mae": [-100, -200]},
        {"test_mae": [-100, -200], "test_r2": [0.1]},
        {"test_mae": [], "test_r2": []},
        {"test_mae": [-100], "test_r2": [0.1]},
        {"test_mae": [[-100, -200]], "test_r2": [[0.1, 0.2]]},
        {"test_mae": ["invalid", -200], "test_r2": [0.1, 0.2]},
        {"test_mae": [-100, float("nan")], "test_r2": [0.1, 0.2]},
        {"test_mae": [-100, -200], "test_r2": [0.1, float("inf")]},
        {"test_mae": [-100, 200], "test_r2": [0.1, 0.2]},
    ],
)
def test_invalid_cv_results_raise_value_error(cv_results):
    """Error cases: reject incomplete or invalid cross-validation results."""
    with pytest.raises(ValueError):
        summarise_cv(cv_results)
