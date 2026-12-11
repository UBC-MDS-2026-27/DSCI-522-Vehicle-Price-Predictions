from collections.abc import Mapping
from math import isfinite

import pandas as pd


def summarise_cv(cv_results):
    """Create fold-level and summary tables from cross-validation results.

    Parameters
    ----------
    cv_results : mapping
        Results containing "test_mae" and "test_r2".
        Both values must be one-dimensional numeric sequences of the
        same length, with at least two folds and no missing or infinite
        values. "test_mae" contains non-positive scores from
        "neg_mean_absolute_error". Additional entries are ignored.

    Returns
    -------
    tuple of pandas.DataFrame
        The first table contains "Fold", "MAE (USD)", and "R_squared".
        Fold numbering starts at one, and MAE values are non-negative.

        The second table contains "Statistic", "MAE (USD)", and
        "R_squared", with rows for "mean" and "std". Standard deviation
        uses the sample definition (ddof=1).

        Neither table is rounded. Negative R-squared values are retained.

    Raises
    ------
    ValueError
        If cv_results is not a mapping, required keys are missing,
        score sequences are invalid, or any "test_mae" score is positive.
    """
    if not isinstance(cv_results, Mapping):
        raise ValueError("cv_results must be a mapping of score names to values.")

    missing_keys = {"test_mae", "test_r2"}.difference(cv_results)
    if missing_keys:
        raise ValueError(f"Missing required score keys: {sorted(missing_keys)}")

    try:
        mae_scores = pd.to_numeric(
            pd.Series(cv_results["test_mae"]), errors="raise"
        ).astype("float64")
        r2_scores = pd.to_numeric(
            pd.Series(cv_results["test_r2"]), errors="raise"
        ).astype("float64")
    except (TypeError, ValueError) as error:
        raise ValueError("Scores must be one-dimensional numeric sequences.") from error

    if len(mae_scores) != len(r2_scores):
        raise ValueError("MAE and R-squared scores must have the same length.")

    if len(mae_scores) < 2:
        raise ValueError("At least two cross-validation folds are required.")

    if not mae_scores.map(isfinite).all() or not r2_scores.map(isfinite).all():
        raise ValueError("Scores must contain only finite values.")

    if (mae_scores > 0).any():
        raise ValueError("test_mae must contain non-positive negative-MAE scores.")

    folds = pd.DataFrame(
        {
            "Fold": range(1, len(mae_scores) + 1),
            "MAE (USD)": -mae_scores.to_numpy(),
            "R_squared": r2_scores.to_numpy(),
        }
    )

    summary = (
        folds[["MAE (USD)", "R_squared"]]
        .agg(["mean", "std"])
        .rename_axis("Statistic")
        .reset_index()
    )

    return folds, summary
