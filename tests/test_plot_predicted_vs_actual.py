import pandas as pd
import pytest
from matplotlib.figure import Figure
from matplotlib.image import imread

from src.plot_predicted_vs_actual import plot_predicted_vs_actual


def test_saves_readable_plot_with_correct_data(tmp_path):
    """Normal case: save a real image with correctly labelled data."""
    output = tmp_path / "predictions.png"
    fig = plot_predicted_vs_actual(
        [10000, 20000, 30000],
        [12000, 18000, 33000],
        output,
    )

    assert isinstance(fig, Figure)
    image = imread(output)
    assert image.size > 0
    assert image[:, :, :3].std() > 0

    ax = fig.axes[0]
    points = ax.collections[0].get_offsets()
    assert points[:, 0].tolist() == [10000, 20000, 30000]
    assert points[:, 1].tolist() == [12000, 18000, 33000]
    assert ax.get_xlabel() == "Actual selling price (USD)"
    assert ax.get_ylabel() == "Predicted selling price (USD)"


def test_nested_path_and_negative_predictions(tmp_path):
    """Normal case: create directories and retain negative predictions."""
    output = tmp_path / "nested" / "predictions.png"
    fig = plot_predicted_vs_actual(
        pd.Series([100, 400, 600]),
        pd.Series([-200, 300, 700]),
        str(output),
    )

    assert output.is_file()

    ax = fig.axes[0]
    points = ax.collections[0].get_offsets()
    assert points[:, 1].tolist() == [-200, 300, 700]

    reference = ax.lines[0]
    assert reference.get_xdata().tolist() == [-200, 700]
    assert reference.get_ydata().tolist() == [-200, 700]
    assert reference.get_linestyle() == "--"
    assert reference.get_color() == "red"


def test_single_perfect_prediction(tmp_path):
    """Edge case: plot one observation with identical actual/predicted values."""
    output = tmp_path / "single.png"
    fig = plot_predicted_vs_actual([1000], [1000], output)

    assert output.is_file()
    ax = fig.axes[0]
    assert ax.collections[0].get_offsets().shape == (1, 2)
    assert ax.lines[0].get_xdata().tolist() == [1000, 1000]
    assert ax.lines[0].get_ydata().tolist() == [1000, 1000]


@pytest.mark.parametrize(
    "actual,predicted",
    [
        ([], []),
        ([100, 200], [100]),
        ([[100, 200]], [[100, 200]]),
        ([100, float("nan")], [100, 200]),
        ([100, 200], [100, float("inf")]),
        (["invalid", 200], [100, 200]),
    ],
)
def test_invalid_prices_raise_value_error(tmp_path, actual, predicted):
    """Error cases: reject invalid data before saving an image."""
    output = tmp_path / "invalid.png"

    with pytest.raises(ValueError):
        plot_predicted_vs_actual(actual, predicted, output)

    assert not output.exists()


@pytest.mark.parametrize(
    "filename", ["predictions.pdf", "predictions", "predictions.csv"]
)
def test_output_requires_png_extension(tmp_path, filename):
    """Error cases: require a PNG destination."""
    with pytest.raises(ValueError):
        plot_predicted_vs_actual([100, 200], [110, 190], tmp_path / filename)


def test_output_directory_failure_raises_oserror(tmp_path):
    """Error case: a file cannot be used as an output directory."""
    blocked = tmp_path / "blocked"
    blocked.write_text("This is a file.")

    with pytest.raises(OSError):
        plot_predicted_vs_actual([100, 200], [110, 190], blocked / "predictions.png")
