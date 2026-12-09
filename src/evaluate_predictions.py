from math import isfinite

import pandas as pd
from sklearn.metrics import mean_absolute_error, r2_score


def evaluate_predictions(y_true, y_pred, model_name="Linear regression"):
    """Calculate regression metrics and return a one-row results table.

    Parameters
    ----------
    y_true : one-dimensional array-like
        Actual selling prices in USD.
    y_pred : one-dimensional array-like
        Predicted selling prices in USD, in the same order as y_true.
    model_name : str, optional
        Non-empty model label. Defaults to "Linear regression".

    Returns
    -------
    pandas.DataFrame
        One row with columns "Model", "MAE (USD)", and "R_squared".
        Metric values are returned without rounding.

    Raises
    ------
    ValueError
        If the price inputs are not one-dimensional numeric sequences,
        have different lengths, contain fewer than two observations,
        contain missing or infinite values, or model_name is invalid.
    """
    if not isinstance(model_name, str) or not model_name.strip():
        raise ValueError("model_name must be a non-empty string.")

    try:
        actual = pd.to_numeric(pd.Series(y_true), errors="raise").astype("float64")
        predicted = pd.to_numeric(pd.Series(y_pred), errors="raise").astype("float64")
    except (TypeError, ValueError) as error:
        raise ValueError("Prices must be one-dimensional numeric sequences.") from error

    if len(actual) != len(predicted):
        raise ValueError("Actual and predicted prices must have the same length.")

    if len(actual) < 2:
        raise ValueError("At least two observations are required.")

    if not actual.map(isfinite).all() or not predicted.map(isfinite).all():
        raise ValueError("Prices must contain only finite values.")

    return pd.DataFrame(
        {
            "Model": [model_name],
            "MAE (USD)": [mean_absolute_error(actual, predicted)],
            "R_squared": [r2_score(actual, predicted)],
        }
    )
