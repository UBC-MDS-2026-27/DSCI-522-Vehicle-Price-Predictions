# clean_validate_split.py
# Author: Vaibhav Sharma
# Date: 2026-11-30
"""Validate the raw vehicle sales data, then take a sample and split it.

The script reads the raw CSV file, runs the data validation checks, draws a
random sample, splits the sample into training and test data, runs the checks
that look at relationships between columns on the training data only, and
writes the two split files.

Example:
    uv run python scripts/clean_validate_split.py \
        --raw-data data/raw/car_prices.csv \
        --train-out data/processed/car_train.csv \
        --test-out data/processed/car_test.csv \
        --seed 522
"""

import warnings
from pathlib import Path

import click
import pandas as pd
import pandera.pandas as pa
from sklearn.model_selection import train_test_split

# The columns the analysis uses. Every one of them is checked below.
FEATURES = ["year", "odometer"]
TARGET = "sellingprice"

# Checks that stop the script raise an error. The one check that only warns
# is the correlation between features (see check_train_data).
MAX_MISSING_SHARE = 0.01  # odometer and selling price: at most 1% missing
MAX_MISSING_ID_SHARE = 0.001  # vin and saledate: at most 0.1% missing
MAX_ABS_CORRELATION = 0.9


def check_file_format(path):
    """Check 1: the file is a .csv that can be read. Returns the data frame."""
    path = Path(path)
    if path.suffix.lower() != ".csv":
        raise ValueError(f"Expected a .csv file, but got: {path}")
    if not path.exists():
        raise FileNotFoundError(f"Raw data file not found: {path}")
    try:
        return pd.read_csv(path, low_memory=False)
    except Exception as error:
        raise ValueError(f"The file {path} could not be read as a CSV: {error}")


def missing_at_most(share, name):
    """Check 4 (missingness): at most `share` of the column is missing."""
    return pa.Check(
        lambda s: s.isna().mean() <= share,
        ignore_na=False,
        error=f"{name} is more than {share:.1%} missing",
    )


def no_empty_rows(df):
    """Check 3 (no empty observations): True for each row with some value."""
    return ~df.isna().all(axis=1)


def no_duplicate_rows(df):
    """Check 6 (no duplicate observations): True for each row not repeated."""
    return ~df.duplicated()


def clean_raw_data(raw):
    """Fix the known problems in the raw data without dropping any rows.

    A few rows have a body type ("Sedan" or "sedan") in the transmission
    column. We set those values to missing.
    """
    raw = raw.copy()
    wrong = raw["transmission"].str.lower() == "sedan"
    print(f"Set {wrong.sum()} wrong transmission values to missing.")
    raw.loc[wrong, "transmission"] = pd.NA
    return raw


def build_raw_schema():
    """Checks 2 to 9: one schema for the raw data frame."""
    return pa.DataFrameSchema(
        columns={
            # Check 2 (column names): strict=True below also rejects unknown columns.
            # Check 5 (data types): the dtype of every column is listed.
            # Check 4 (missingness): ignore_na=False, so missing values are counted.
            # Check 7 (anomalous values): value ranges.
            "year": pa.Column(
                int,
                checks=[pa.Check.in_range(1980, 2016), missing_at_most(0, "year")],
            ),
            "make": pa.Column(str, nullable=True),
            "model": pa.Column(str, nullable=True),
            "trim": pa.Column(str, nullable=True),
            "body": pa.Column(str, nullable=True),
            # Check 8 (category levels): only the two known transmission types.
            "transmission": pa.Column(
                str, nullable=True, checks=pa.Check.isin(["automatic", "manual"])
            ),
            "vin": pa.Column(
                str, nullable=True, checks=missing_at_most(MAX_MISSING_ID_SHARE, "vin")
            ),
            "state": pa.Column(str),
            "condition": pa.Column(float, nullable=True),
            "odometer": pa.Column(
                float,
                nullable=True,
                checks=[
                    pa.Check.in_range(0, 1_000_000),
                    missing_at_most(MAX_MISSING_SHARE, "odometer"),
                ],
            ),
            "color": pa.Column(str, nullable=True),
            "interior": pa.Column(str, nullable=True),
            "seller": pa.Column(str),
            "mmr": pa.Column(float, nullable=True),
            TARGET: pa.Column(
                float,
                nullable=True,
                checks=[
                    pa.Check.in_range(1, 400_000),
                    missing_at_most(MAX_MISSING_SHARE, TARGET),
                    # Check 9 (target distribution): the typical price is plausible.
                    pa.Check(
                        lambda s: 5_000 <= s.median() <= 20_000,
                        error=f"median {TARGET} is outside 5,000 to 20,000",
                    ),
                ],
            ),
            "saledate": pa.Column(
                str,
                nullable=True,
                checks=missing_at_most(MAX_MISSING_ID_SHARE, "saledate"),
            ),
        },
        checks=[
            # Check 3 (no empty observations): no row where every value is missing.
            pa.Check(no_empty_rows, error="there are completely empty rows"),
            # Check 6 (no duplicate observations): no repeated identical rows.
            pa.Check(no_duplicate_rows, error="there are duplicate rows"),
        ],
        strict=True,
    )


def validate_raw_data(raw):
    """Run checks 2 to 9. Stops with an error if any of them fail."""
    try:
        build_raw_schema().validate(raw, lazy=True)
    except pa.errors.SchemaErrors as errors:
        raise ValueError(
            "Raw data validation failed:\n" + errors.failure_cases.to_string()
        ) from None


def check_train_data(train):
    """Checks 10 and 11: correlations, on the training data only."""
    numeric = train[FEATURES + [TARGET]].dropna()

    # Check 10: no feature is almost perfectly correlated with the target.
    # This stops the script, because it could mean the target leaked.
    with_target = numeric[FEATURES].corrwith(numeric[TARGET]).abs()
    too_high = with_target[with_target > MAX_ABS_CORRELATION]
    if not too_high.empty:
        raise ValueError(
            f"Features too correlated with {TARGET} (above {MAX_ABS_CORRELATION}): "
            f"{too_high.to_dict()}"
        )

    # Check 11: features are not almost perfectly correlated with each other.
    # This only warns, because linear regression can still be fitted.
    between = numeric[FEATURES].corr().abs()
    for i, first in enumerate(FEATURES):
        for second in FEATURES[i + 1 :]:
            if between.loc[first, second] > MAX_ABS_CORRELATION:
                warnings.warn(
                    f"Features {first} and {second} are highly correlated "
                    f"({between.loc[first, second]:.2f})."
                )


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
    """Validate the raw data, sample it, split it, and write train and test files."""
    raw = clean_raw_data(check_file_format(raw_data))
    validate_raw_data(raw)
    print(f"Raw data passed validation: {raw.shape[0]} rows, {raw.shape[1]} columns.")

    sample = raw.sample(n=sample_size, random_state=seed).copy()
    train, test = train_test_split(sample, test_size=test_size, random_state=seed)

    check_no_shared_vehicles(train, test)
    check_train_data(train)

    Path(train_out).parent.mkdir(parents=True, exist_ok=True)
    Path(test_out).parent.mkdir(parents=True, exist_ok=True)
    train.to_csv(train_out, index=False)
    test.to_csv(test_out, index=False)
    print(f"Wrote {len(train)} training rows to {train_out}")
    print(f"Wrote {len(test)} test rows to {test_out}")


if __name__ == "__main__":
    main()
