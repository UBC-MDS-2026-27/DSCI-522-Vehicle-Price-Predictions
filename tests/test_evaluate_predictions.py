import pandas as pd
import pytest

from src.evaluate_predictions import evaluate_predictions


def test_known_prediction_errors():
    """Normal case: calculate independently known MAE and R-squared."""
    result = evaluate_predictions(
        [10000, 20000, 30000],
        [12000, 18000, 33000],
    )

    assert result.shape == (1, 3)
    assert list(result.columns) == ["Model", "MAE (USD)", "R_squared"]
    assert result.loc[0, "Model"] == "Linear regression"
    assert result.loc[0, "MAE (USD)"] == pytest.approx(7000 / 3)
    assert result.loc[0, "R_squared"] == pytest.approx(0.915)


def test_series_input_and_custom_model_name():
    """Normal case: accept a pandas Series and a custom model label."""
    actual = pd.Series([10000, 20000, 30000])
    predicted = [20000, 20000, 20000]

    result = evaluate_predictions(actual, predicted, model_name="Median baseline")

    assert result.loc[0, "Model"] == "Median baseline"
    assert result.loc[0, "MAE (USD)"] == pytest.approx(20000 / 3)
    assert result.loc[0, "R_squared"] == pytest.approx(0.0)


def test_perfect_predictions_with_two_observations():
    """Edge case: perfect predictions at the minimum supported size."""
    result = evaluate_predictions([10000, 20000], [10000, 20000])

    assert result.loc[0, "MAE (USD)"] == pytest.approx(0.0)
    assert result.loc[0, "R_squared"] == pytest.approx(1.0)


@pytest.mark.parametrize(
    "actual,predicted",
    [
        ([10000, 20000], [10000]),
        ([], []),
        ([10000], [10000]),
        ([[10000, 20000]], [[10000, 20000]]),
        ([10000, float("nan")], [10000, 20000]),
        ([10000, 20000], [10000, float("inf")]),
        (["invalid", 20000], [10000, 20000]),
    ],
)
def test_invalid_prices_raise_value_error(actual, predicted):
    """Error cases: reject inputs that cannot support valid metrics."""
    with pytest.raises(ValueError):
        evaluate_predictions(actual, predicted)


@pytest.mark.parametrize("model_name", ["", "   ", None, 42])
def test_invalid_model_names_raise_value_error(model_name):
    """Error cases: require a non-empty string model label."""
    with pytest.raises(ValueError):
        evaluate_predictions(
            [10000, 20000],
            [11000, 19000],
            model_name=model_name,
        )
