# plant_bad_data.py
# Author: Vaibhav Sharma
# Date: 2026-11-30
"""Test that each data validation check really fails when the data is bad.

For every one of the 11 checks, this script makes a copy of a good sample of
the data, plants one problem in it, and confirms that the matching check fails.
It first confirms that the good data passes.

Example:
    uv run python tests/plant_bad_data.py --raw-data data/raw/car_prices.csv
"""

import sys
import tempfile
import warnings
from pathlib import Path

import click
import pandas as pd
import pandera.pandas as pa

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import clean_validate_split as cvs  # noqa: E402


def failed_checks(df):
    """Return the names of the raw data checks that fail on `df`."""
    try:
        cvs.build_raw_schema().validate(df, lazy=True)
    except pa.errors.SchemaErrors as errors:
        return " | ".join(errors.failure_cases["check"].astype(str))
    return ""


def expect_failure(name, message_part, df):
    """Confirm that the raw data checks fail with a message containing a text."""
    found = failed_checks(df)
    assert message_part in found, f"{name}: expected '{message_part}', got: {found!r}"
    print(f"PASS  {name}: the check failed on the planted problem")


@click.command()
@click.option(
    "--raw-data",
    type=click.Path(exists=True),
    required=True,
    help="Path to the raw CSV file, e.g. data/raw/car_prices.csv.",
)
def main(raw_data):
    """Plant one problem per check and confirm that each check fails."""
    good = cvs.clean_raw_data(cvs.check_file_format(raw_data))
    good = good.sample(n=5000, random_state=1).reset_index(drop=True)
    assert failed_checks(good) == "", "The good data should pass every check."
    print("PASS  good data passes the raw data checks")

    # 1. File format: a file that is not a .csv.
    with tempfile.TemporaryDirectory() as folder:
        bad_path = Path(folder) / "cars.txt"
        good.to_csv(bad_path, index=False)
        try:
            cvs.check_file_format(bad_path)
        except ValueError:
            print("PASS  1 file format: a .txt file was rejected")
        else:
            raise AssertionError("1 file format: a .txt file was accepted")

    # 2. Column names: a renamed column.
    bad = good.rename(columns={"year": "yr"})
    expect_failure("2 column names", "column_in_dataframe", bad)

    # 3. Empty observations: a row where every value is missing.
    bad = good.copy()
    bad.loc[0, :] = pd.NA
    assert failed_checks(bad) != "", "3 empty observations: schema did not fail"
    assert not cvs.no_empty_rows(bad).all(), "3 empty observations: check passed"
    print("PASS  3 empty observations: the check failed on the planted problem")

    # 4. Missingness: 5% of the odometer readings are missing.
    bad = good.copy()
    bad.loc[bad.sample(frac=0.05, random_state=1).index, "odometer"] = pd.NA
    expect_failure("4 missingness", "odometer is more than", bad)

    # 5. Data types: the year column holds text.
    bad = good.copy()
    bad["year"] = bad["year"].astype(str)
    expect_failure("5 data types", "dtype", bad)

    # 6. Duplicates: one row repeated.
    bad = pd.concat([good, good.iloc[[0]]], ignore_index=True)
    assert failed_checks(bad) != "", "6 duplicates: schema did not fail"
    assert not cvs.no_duplicate_rows(bad).all(), "6 duplicates: check passed"
    print("PASS  6 duplicates: the check failed on the planted problem")

    # 7. Anomalous values: an impossible year and an impossible odometer reading.
    bad = good.copy()
    bad.loc[0, "year"] = 1850
    bad.loc[1, "odometer"] = 5_000_000
    expect_failure("7 anomalous values", "in_range", bad)

    # 8. Category levels: a transmission type that does not exist.
    bad = good.copy()
    bad.loc[0, "transmission"] = "cvt"
    expect_failure("8 category levels", "isin", bad)

    # 9. Target distribution: prices 100 times too large.
    bad = good.copy()
    bad[cvs.TARGET] = bad[cvs.TARGET] * 100
    expect_failure("9 target distribution", "median", bad)

    # 10. Target and feature correlation: odometer almost equal to the price.
    train = good.copy()
    train["odometer"] = train[cvs.TARGET] * 2 + 1
    try:
        cvs.check_train_data(train)
    except ValueError:
        print("PASS  10 target-feature correlation: the check stopped the script")
    else:
        raise AssertionError("10 target-feature correlation: no error raised")

    # 11. Feature and feature correlation: year almost equal to the odometer.
    train = good.copy()
    train["year"] = train["odometer"].fillna(0) * 3 + 1
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        cvs.check_train_data(train)
    assert any("highly correlated" in str(w.message) for w in caught), "11: no warning"
    print("PASS  11 feature-feature correlation: the check warned")

    # Extra: the same vehicle in both the training and the test data.
    try:
        cvs.check_no_shared_vehicles(good.iloc[:100], good.iloc[:100])
    except ValueError:
        print("PASS  shared vehicles: the check stopped the script")
    else:
        raise AssertionError("shared vehicles: no error raised")

    print("\nAll planted problems were caught.")


if __name__ == "__main__":
    main()
