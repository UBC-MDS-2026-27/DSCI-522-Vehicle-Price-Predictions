"""Fit and evaluate the vehicle-price regression model.

Read prepared training and test CSV files, compare linear regression with
a median-price baseline, and save tables, a figure, and the fitted pipeline.

Cross-validation uses deterministic, unshuffled folds, matching the report.
AI assistance: ChatGPT helped draft this refactor of the existing analysis.
"""

import pickle
from pathlib import Path

import click
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import cross_validate
from sklearn.pipeline import make_pipeline


@click.command()
@click.option(
    "--train-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the prepared training CSV file.",
)
@click.option(
    "--test-data",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    required=True,
    help="Path to the prepared test CSV file.",
)
@click.option(
    "--results-dir",
    type=click.Path(file_okay=False, path_type=Path),
    required=True,
    help="Directory where result tables, the figure, and model are saved.",
)
@click.option(
    "--cv-folds",
    type=click.IntRange(min=2),
    default=5,
    show_default=True,
    help="Number of cross-validation folds.",
)
def main(train_data, test_data, results_dir, cv_folds):
    """Train the regression pipeline and save its evaluation results."""
    # 1. Read the prepared data and identify predictors and target.
    train_df = pd.read_csv(train_data)
    test_df = pd.read_csv(test_data)

    features = ["year", "odometer"]
    target = "sellingprice"
    required_columns = features + [target]

    for label, frame in [("Training", train_df), ("Test", test_df)]:
        missing_columns = [
            column for column in required_columns if column not in frame.columns
        ]
        if missing_columns:
            raise click.ClickException(
                f"{label} data is missing columns: {missing_columns}"
            )

    if train_data.resolve() == test_data.resolve():
        raise click.ClickException("Training and test files must be different.")

    if train_df[target].isna().any():
        raise click.ClickException("Training selling prices contain missing values.")

    if len(train_df) < 2 * cv_folds:
        raise click.ClickException(
            "Each validation fold needs at least two rows to calculate R-squared."
        )

    X_train = train_df[features].copy()
    y_train = train_df[target].copy()

    # 2. Keep imputation inside the pipeline so each fold learns its own medians.
    linear_model = make_pipeline(
        SimpleImputer(strategy="median"),
        LinearRegression(),
    )

    scoring = {
        "mae": "neg_mean_absolute_error",
        "r2": "r2",
    }

    # Integer cv gives identical, unshuffled folds for both regression models.
    cv_results = cross_validate(
        linear_model,
        X_train,
        y_train,
        cv=cv_folds,
        scoring=scoring,
        error_score="raise",
    )

    cv_summary = pd.DataFrame(
        {
            "Fold": range(1, cv_folds + 1),
            "MAE (USD)": -cv_results["test_mae"],
            "R_squared": cv_results["test_r2"],
        }
    )

    cv_summary_stats = (
        cv_summary[["MAE (USD)", "R_squared"]]
        .agg(["mean", "std"])
        .rename_axis("Statistic")
        .reset_index()
    )

    # 3. Evaluate the median-price baseline using the same folds.
    baseline_model = DummyRegressor(strategy="median")

    baseline_cv_results = cross_validate(
        baseline_model,
        X_train,
        y_train,
        cv=cv_folds,
        scoring=scoring,
        error_score="raise",
    )

    model_comparison = pd.DataFrame(
        {
            "Model": ["Median baseline", "Linear regression"],
            "Mean CV MAE (USD)": [
                -baseline_cv_results["test_mae"].mean(),
                cv_summary["MAE (USD)"].mean(),
            ],
            "Mean CV R_squared": [
                baseline_cv_results["test_r2"].mean(),
                cv_summary["R_squared"].mean(),
            ],
        }
    )

    # 4. Fit on all training data and evaluate test rows with known prices.
    test_has_price = test_df[target].notna()
    excluded_rows = int((~test_has_price).sum())

    if test_has_price.sum() < 2:
        raise click.ClickException(
            "At least two test rows need known selling prices for evaluation."
        )

    X_test = test_df.loc[test_has_price, features].copy()
    y_test = test_df.loc[test_has_price, target].copy()

    linear_model.fit(X_train, y_train)
    test_predictions = linear_model.predict(X_test)

    test_results = pd.DataFrame(
        {
            "Model": ["Linear regression"],
            "MAE (USD)": [mean_absolute_error(y_test, test_predictions)],
            "R_squared": [r2_score(y_test, test_predictions)],
        }
    )

    # 5. Save the four tables using the report's table numbers.
    results_dir.mkdir(parents=True, exist_ok=True)

    cv_summary.to_csv(
        results_dir / "regression-cross-val-folds-table2.csv",
        index=False,
    )
    cv_summary_stats.round(2).to_csv(
        results_dir / "regression-cross-val-summary-table3.csv",
        index=False,
    )
    model_comparison.round(2).to_csv(
        results_dir / "model-comparison-table4.csv",
        index=False,
    )
    test_results.round(2).to_csv(
        results_dir / "regression-test-performance-table5.csv",
        index=False,
    )

    # 6. Save the predicted-versus-actual figure.
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(y_test, test_predictions, alpha=0.4, s=20)

    lower = min(y_test.min(), test_predictions.min())
    upper = max(y_test.max(), test_predictions.max())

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
    fig.savefig(
        results_dir / "predicted-vs-actual-figure4.png",
        dpi=300,
    )
    plt.close(fig)

    # Save the full pipeline, including the medians learned from training data.
    with (results_dir / "linear-regression-model.pkl").open("wb") as model_file:
        pickle.dump(linear_model, model_file)

    click.echo(f"Training rows: {len(train_df)}")
    click.echo(f"Test rows evaluated: {len(y_test)}")
    click.echo(f"Test rows excluded for missing selling price: {excluded_rows}")
    click.echo("\nCross-validation comparison:")
    click.echo(model_comparison.round(2).to_string(index=False))
    click.echo("\nTest performance:")
    click.echo(test_results.round(2).to_string(index=False))
    click.echo(
        f"\nSaved four CSV tables, one PNG figure, and one model to {results_dir}"
    )


if __name__ == "__main__":
    main()
