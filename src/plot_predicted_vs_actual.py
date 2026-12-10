from math import isfinite
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure


def plot_predicted_vs_actual(y_true, y_pred, output_path):
    """Save a predicted-versus-actual selling-price plot as a PNG.

    Parameters
    ----------
    y_true : one-dimensional array-like
        Actual selling prices in USD.
    y_pred : one-dimensional array-like
        Predicted selling prices in USD, in the same order as y_true.
        Negative predictions are allowed.
    output_path : str or pathlib.Path
        Destination ending in ".png". Parent directories are created
        if needed.

    Returns
    -------
    matplotlib.figure.Figure
        The saved figure, with actual prices on the x-axis and predicted
        prices on the y-axis. A dashed red line marks perfect predictions
        and spans the range of both actual and predicted prices.

    Raises
    ------
    ValueError
        If price inputs are not one-dimensional numeric sequences,
        have different lengths, are empty, contain missing or infinite
        values, or output_path is not a valid PNG path.
    OSError
        If the output directory cannot be created or the figure
        cannot be saved.
    """
    try:
        actual = pd.to_numeric(pd.Series(y_true), errors="raise").astype("float64")
        predicted = pd.to_numeric(pd.Series(y_pred), errors="raise").astype("float64")
    except (TypeError, ValueError) as error:
        raise ValueError("Prices must be one-dimensional numeric sequences.") from error

    if len(actual) != len(predicted):
        raise ValueError("Actual and predicted prices must have the same length.")

    if actual.empty:
        raise ValueError("At least one observation is required.")

    if not actual.map(isfinite).all() or not predicted.map(isfinite).all():
        raise ValueError("Prices must contain only finite values.")

    try:
        output = Path(output_path)
    except (TypeError, ValueError) as error:
        raise ValueError("output_path must be a valid PNG path.") from error

    if output.suffix.lower() != ".png":
        raise ValueError("output_path must end in '.png'.")

    output.parent.mkdir(parents=True, exist_ok=True)

    fig = Figure(figsize=(7, 5))
    ax = fig.subplots()
    ax.scatter(actual, predicted, alpha=0.4, s=20)

    lower = min(actual.min(), predicted.min())
    upper = max(actual.max(), predicted.max())
    ax.plot(
        [lower, upper],
        [lower, upper],
        color="red",
        linestyle="--",
        label="Perfect predictions",
    )

    ax.set_xlabel("Actual selling price (USD)")
    ax.set_ylabel("Predicted selling price (USD)")
    ax.set_title("Predicted versus actual vehicle selling prices")
    ax.legend()

    fig.tight_layout()
    fig.savefig(output, dpi=300)

    return fig
