"""Download the vehicle sales data set from Kaggle.

Downloads one file from a Kaggle data set and saves it to --write-to,
creating the output folder if needed.

Example:
    uv run python scripts/download_data.py \
        --dataset syedanwarafridi/vehicle-sales-data \
        --file-name car_prices.csv \
        --write-to data/raw/car_prices.csv
"""

from pathlib import Path

import click
import kagglehub


@click.command()
@click.option(
    "--dataset",
    required=True,
    help="Kaggle data set identifier. Format: 'owner/dataset-name'.",
)
@click.option(
    "--file-name",
    required=True,
    help="Name of the file to download from the Kaggle data set.",
)
@click.option(
    "--write-to",
    required=True,
    type=click.Path(),
    help="Path where the downloaded CSV is saved, e.g. data/raw/car_prices.csv.",
)
def main(dataset, file_name, write_to):
    """Download one file from a Kaggle data set and save it to --write-to."""
    write_to = Path(write_to)
    write_to.parent.mkdir(parents=True, exist_ok=True)

    download_path = Path(
        kagglehub.dataset_download(
            dataset,
            path=file_name,
            output_dir=str(write_to.parent),
            force_download=True,
        )
    )
    if download_path.resolve() != write_to.resolve():
        download_path.replace(write_to)

    click.echo(f"Downloaded {dataset}/{file_name} to {write_to}")


if __name__ == "__main__":
    main()
