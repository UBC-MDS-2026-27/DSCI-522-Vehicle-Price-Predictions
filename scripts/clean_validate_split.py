# clean_validate_split.py
# Author: Vaibhav Sharma
# Date: 2026-11-30
"""Read the raw vehicle sales data, take a sample and split it.

The script reads the raw CSV file, draws a random sample, splits the sample
into training and test data, and writes the two split files.

Example:
    uv run python scripts/clean_validate_split.py \
        --raw-data data/raw/car_prices.csv \
        --train-out data/processed/car_train.csv \
        --test-out data/processed/car_test.csv \
        --seed 522
"""

from pathlib import Path

import click
import pandas as pd
from sklearn.model_selection import train_test_split


def check_no_shared_vehicles(train, test):
    """Stops if the same vehicle (VIN) is in both the training and test data."""
    shared = set(train["vin"].dropna()) & set(test["vin"].dropna())
    if shared:
        raise ValueError(f"{len(shared)} vehicles appear in both train and test.")


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(),
    required=True,
    help="Path to the raw CSV file, e.g. data/raw/car_prices.csv.",
)
@click.option(
    "--train-out",
    type=click.Path(),
    required=True,
    help="Path to write the training data CSV file.",
)
@click.option(
    "--test-out",
    type=click.Path(),
    required=True,
    help="Path to write the test data CSV file.",
)
@click.option(
    "--sample-size",
    type=int,
    default=5000,
    show_default=True,
    help="Number of rows to sample from the raw data.",
)
@click.option(
    "--test-size",
    type=float,
    default=0.2,
    show_default=True,
    help="Share of the sample that goes to the test data.",
)
@click.option(
    "--seed",
    type=int,
    default=522,
    show_default=True,
    help="Random seed for the sample and the split.",
)
def main(raw_data, train_out, test_out, sample_size, test_size, seed):
    """Read the raw data, sample it, split it, and write train and test files."""
    raw = pd.read_csv(raw_data, low_memory=False)
    print(f"Read the raw data: {raw.shape[0]} rows, {raw.shape[1]} columns.")

    sample = raw.sample(n=sample_size, random_state=seed).copy()
    train, test = train_test_split(sample, test_size=test_size, random_state=seed)

    check_no_shared_vehicles(train, test)

    Path(train_out).parent.mkdir(parents=True, exist_ok=True)
    Path(test_out).parent.mkdir(parents=True, exist_ok=True)
    train.to_csv(train_out, index=False)
    test.to_csv(test_out, index=False)
    print(f"Wrote {len(train)} training rows to {train_out}")
    print(f"Wrote {len(test)} test rows to {test_out}")


if __name__ == "__main__":
    main()
