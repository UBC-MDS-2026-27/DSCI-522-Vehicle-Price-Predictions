"""Create exploratory figures and tables from the training data.

Reads the training CSV from --train-data and saves one summary table (.csv)
and three figures (.png) to the --write-to folder, creating it if needed.

Example:
    uv run python scripts/eda.py \
        --train-data data/processed/car_train.csv \
        --write-to results
"""

from pathlib import Path

import click
import matplotlib

matplotlib.use("Agg")  # no display needed, so this also works in the container
import matplotlib.pyplot as plt
import pandas as pd

MODEL_COLUMNS = ["year", "odometer", "sellingprice"]


@click.command()
@click.option(
    "--train-data",
    required=True,
    type=click.Path(exists=True),
    help="Path to the training CSV, e.g. data/processed/car_train.csv.",
)
@click.option(
    "--write-to",
    required=True,
    type=click.Path(),
    help="Folder where the figures and tables are saved, e.g. results.",
)
def main(train_data, write_to):
    """Read the training data and save EDA figures and tables to --write-to."""
    out_dir = Path(write_to)
    out_dir.mkdir(parents=True, exist_ok=True)

    train_df = pd.read_csv(train_data)

    click.echo("Training column types:")
    click.echo(train_df[MODEL_COLUMNS].dtypes)
    click.echo("\nMissing training values:")
    click.echo(train_df[MODEL_COLUMNS].isna().sum())

    # Table 1: summary statistics of the numeric features
    summary = train_df[MODEL_COLUMNS].describe()
    summary.to_csv(out_dir / "summary-statistics-table1.csv", index_label="statistic")

    # Figure 1: distribution of selling prices
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(train_df["sellingprice"], bins=50)
    ax.set_xlabel("Selling price (USD)")
    ax.set_ylabel("Number of cars")
    ax.set_title("Distribution of selling prices")
    fig.tight_layout()
    fig.savefig(out_dir / "selling-price-distribution-figure1.png", dpi=300)
    plt.close(fig)

    # Figure 2: selling price against odometer reading
    odometer_df = train_df.dropna(subset=["odometer"])
    click.echo(
        "Rows left out of the odometer plot because odometer is missing: "
        f"{len(train_df) - len(odometer_df)}"
    )

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(odometer_df["odometer"], odometer_df["sellingprice"], alpha=0.2, s=8)
    ax.set_xlabel("Odometer reading (miles)")
    ax.set_ylabel("Selling price (USD)")
    ax.set_title("Selling price vs. odometer reading")
    fig.tight_layout()
    fig.savefig(out_dir / "selling-price-vs-odometer-figure2.png", dpi=300)
    plt.close(fig)

    # Figure 3: selling price by model year
    years = sorted(train_df["year"].unique())
    prices_by_year = [
        train_df.loc[train_df["year"] == y, "sellingprice"] for y in years
    ]

    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.boxplot(
        prices_by_year,
        tick_labels=years,
        flierprops=dict(markersize=2, alpha=0.3),
    )
    ax.tick_params(axis="x", rotation=90)
    ax.set_xlabel("Model year")
    ax.set_ylabel("Selling price (USD)")
    ax.set_title("Selling price by model year")
    fig.tight_layout()
    fig.savefig(out_dir / "selling-price-by-year-figure3.png", dpi=300)
    plt.close(fig)

    # Table of values quoted in the report text, so the report doesn't read raw data
    median_by_year = train_df.groupby("year")["sellingprice"].median()
    latest_year = int(median_by_year.index.max())

    eda_text_values = pd.DataFrame(
        [
            {
                "first_year": int(median_by_year.index.min()),
                "latest_year": latest_year,
                "early_median_max": median_by_year.loc[:2000].max(),
                "latest_median": median_by_year.loc[latest_year],
                "n_pre2000": int((train_df["year"] < 2000).sum()),
                "n_latest_year": int((train_df["year"] == latest_year).sum()),
                "n_low_odo": int((train_df["odometer"] < 100).sum()),
            }
        ]
    )
    eda_text_values.to_csv(out_dir / "eda-text-values.csv", index=False)

    click.echo(f"Saved EDA figures and tables to {out_dir}")


if __name__ == "__main__":
    main()
