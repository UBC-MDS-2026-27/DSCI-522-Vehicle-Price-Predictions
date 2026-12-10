# Predicting Vehicle Selling Prices

Authors: Jerry John Doviavu, Vaibhav Sharma, and Ceilidh Torrance.

## Project summary

How well can vehicle year and odometer readings predict selling prices? Using a reproducible sample of 5,000 records from the Vehicle Sales Data dataset, we compared linear regression with a baseline that predicts the median training price. Linear regression reduced mean cross-validation mean absolute error (MAE) by approximately 26.3%, from 7,092.95 USD to 5,229.50 USD. On the held-out test set, MAE was 5,319.82 USD and R² was approximately 0.40.

Vehicle year and odometer readings provide useful predictive information, but substantial errors remain. The model underestimates expensive vehicles and produces some unrealistic negative predictions, limiting its usefulness for precise individual valuations. Test performance was evaluated only for vehicles with recorded selling prices.

## Report

[Read the published analysis report](https://ubc-mds-2026-27.github.io/DSCI-522-Vehicle-Price-Predictions/).

The [Quarto source](analysis/vehicle-price-prediction.qmd) and [rendered HTML](analysis/vehicle-price-prediction.html) are included in this repository. To reproduce the report locally, follow the instructions below.

## Data

The analysis uses [Vehicle Sales Data on Kaggle](https://www.kaggle.com/datasets/syedanwarafridi/vehicle-sales-data), specifically `car_prices.csv`.

The analysis scripts download the CSV into `data/raw/`, select 5,000 records using random seed 522, and split them into 4,000 training observations and 1,000 test observations before exploratory analysis or learned preprocessing. The prepared splits are saved as `data/processed/car_train.csv` and `data/processed/car_test.csv`. Exploratory figures, summary tables, model evaluation results, and the fitted model are saved in `results/`.

The predictors are vehicle year and odometer reading, and the target is selling price. Missing predictor values are handled with median imputation inside the modelling pipeline. Imputation values are learned only from the relevant training data, including within each cross-validation fold.

## Dependencies

We run the analysis in a Docker container, so everyone uses the same software and package versions. [Git](https://git-scm.com/downloads) and [Docker](https://www.docker.com/) are the only programs you need to install to run the analysis. The image is built from the [Dockerfile](Dockerfile) in this repository. It installs Python 3.12, Quarto 1.11.9, and uv 0.13.7, and then the Python packages declared in [pyproject.toml](pyproject.toml), with the exact versions locked in [uv.lock](uv.lock). The image is published on Docker Hub at [ceilidhmtorrance/dsci-522-vehicle-price-predictions](https://hub.docker.com/r/ceilidhmtorrance/dsci-522-vehicle-price-predictions).

The direct Python dependencies include Click, Pandera, pandas, scikit-learn, matplotlib, Jupyter, kagglehub, ipykernel, nbclient, and pyyaml. Exact direct requirements are declared in [pyproject.toml](pyproject.toml), and resolved versions are recorded in [uv.lock](uv.lock). The container installs these packages, so you do not need to install Python, uv, or Quarto yourself.

## How to run the analysis

### Set up Docker and clone the repository

The first time you run the project, install [Git](https://git-scm.com/downloads) and [Docker](https://www.docker.com/get-started/), and start Docker Desktop and wait until it shows that Docker is running. Then clone the repository and move into it:

```bash
git clone https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions.git
cd DSCI-522-Vehicle-Price-Predictions
```

Run all the commands below from the root of this repository.

### 1. Make an ssh key

The container needs your public key at exactly `~/.ssh/id_ed25519.pub`, because `docker-compose.yml` mounts that file. A key with another name will not work. If you do not have this key yet, make one. The command asks three questions (where to save the key and a passphrase twice). Press the Enter key at each question without typing anything, and do not type the next command until the terminal shows its normal prompt again:

```bash
ssh-keygen -t ed25519
```

If you have never used Git on this computer, also run `git config --global user.name "Your Name"` once, so that the `~/.gitconfig` file exists. The container uses your ssh key to let you log in. If you skip this step, Docker creates a *folder* named `~/.ssh/id_ed25519.pub` instead, and connecting to the container over ssh fails until you delete that folder and make the key.

### 2. Download the image

```bash
docker compose pull
```

### 3. Download the raw data

Run the following commands in order from the repository root, using a terminal on your computer.

Download `car_prices.csv` from Kaggle and save it to `data/raw/car_prices.csv`. This step requires an internet connection.

```bash
docker compose run --rm analysis-env uv run --locked python scripts/download_data.py --dataset syedanwarafridi/vehicle-sales-data --file-name car_prices.csv --write-to data/raw/car_prices.csv
```

### 4. Prepare the training and test data

The preparation script corrects known transmission-entry errors and validates the raw data with Pandera. It samples 5,000 records using seed 522, reserves 20% for testing, checks that no vehicle identification number appears in both splits, and checks correlations using only the training data.

```bash
docker compose run --rm analysis-env uv run --locked python scripts/clean_validate_split.py --raw-data data/raw/car_prices.csv --train-out data/processed/car_train.csv --test-out data/processed/car_test.csv --sample-size 5000 --test-size 0.2 --seed 522
```

This writes `data/processed/car_train.csv` and `data/processed/car_test.csv`, which supply the inputs for the remaining analysis steps.

### 5. Generate the exploratory figures and table

Use the training data to create a summary statistics table and three figures showing the selling-price distribution, selling price against odometer reading, and selling price by model year.

```bash
docker compose run --rm analysis-env uv run --locked python scripts/eda.py --train-data data/processed/car_train.csv --write-to results
```

The summary CSV and three PNG figures are saved in `results/`. Exploratory analysis uses the training data only.

### 6. Fit and evaluate the model

Compare linear regression with a median-price baseline using five-fold cross-validation on the training data, then evaluate the fitted regression pipeline on the held-out test data.

```bash
docker compose run --rm analysis-env uv run --locked python scripts/model_and_evaluate.py --train-data data/processed/car_train.csv --test-data data/processed/car_test.csv --results-dir results --cv-folds 5
```

The script saves four CSV tables, a predicted-versus-actual PNG figure, and the fitted pipeline as `results/linear-regression-model.pkl`. It reports how many test observations were evaluated and how many were excluded because their selling price was missing.

### 7. Render the report

After generating the analysis outputs, render the Quarto report inside the container.

```bash
docker compose run --rm analysis-env uv run --locked quarto render analysis/vehicle-price-prediction.qmd
```

This creates the self-contained report at `analysis/vehicle-price-prediction.html`. Open that file in a browser to read the report.

### 8. Refresh the GitHub Pages copy

After every render, copy the HTML report to the publication location.

```bash
docker compose run --rm analysis-env cp analysis/vehicle-price-prediction.html docs/index.html
```

This updates the local publication copy at `docs/index.html`. To update the live website, submit the changed report files through a reviewed pull request into `main`, following [CONTRIBUTING.md](CONTRIBUTING.md). GitHub Pages publishes the report from the `/docs` folder on `main`.

Each `docker compose run --rm` command removes its temporary container when it finishes. Files written inside the shared project folder remain available on your computer.

## Running the tests

From the repository root, run the pytest suite inside the project container:

```bash
docker compose run --rm analysis-env uv run --locked python -m pytest
```

The modelling helper tests check evaluation metrics, cross-validation summaries, and predicted-versus-actual plots. They cover normal inputs, edge cases, and invalid inputs using small synthetic datasets and temporary directories.

## Contributing

If you want to change the analysis, add a package, or update the published report, please see [CONTRIBUTING.md](CONTRIBUTING.md).

## Project organisation

| Location | Purpose |
|---|---|
| `analysis/vehicle-price-prediction.qmd` | Quarto report source |
| `scripts/` | Command-line scripts for downloading data, preparing splits, exploratory analysis, and modelling |
| `results/` | Generated CSV tables, PNG figures, and the fitted model |
| `analysis/vehicle-price-prediction.html` | Rendered report |
| `data/raw/` | Original downloaded data |
| `data/processed/` | Saved training and test splits |
| `pyproject.toml` | Python requirements and direct dependencies |
| `uv.lock` | Resolved dependency versions |
| `.python-version` | Python version request |
| `CODE_OF_CONDUCT.md` | Community participation expectations |
| `README.md` | Project overview and reproduction instructions |
| `LICENSE.md` | Code and report licenses |
| `CONTRIBUTING.md` | Contribution and review guidelines |
| `.gitignore` | Patterns excluding local and temporary files from tracking |
| `Dockerfile` | Recipe for the container image |
| `docker-compose.yml` | Settings to run the published image |
| `.github/workflows/publish-dockerhub.yml` | GitHub Actions workflow that builds and publishes the image |
| `docs/index.html` | Copy of the rendered report, published with GitHub Pages |


## Licenses

The software code is licensed under the MIT License. The analysis report is licensed under Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0). See [LICENSE.md](LICENSE.md) for the project’s licensing documentation.

The Vehicle Sales Data dataset is listed on [Kaggle](https://www.kaggle.com/datasets/syedanwarafridi/vehicle-sales-data) under the MIT License. Its licensing is separate from the licenses applied to this project's code and report.

## AI use statement

### Vaibhav Sharma

I used ChatGPT as a supporting tool during this project to help understand some concepts, debug errors, and get suggestions for improving my code. I reviewed the AI-generated suggestions, made changes where needed, and tested the code myself to make sure it worked correctly. The final implementation and decisions were made by me.

### Jerry John Doviavu

I used ChatGPT to assist with Python environment setup, Git and GitHub command explanations, analysis code, debugging, interpretation of model results, and drafting documentation and review feedback. Generated suggestions were checked through local execution and teammate review where applicable. Team members performed the GitHub issue, pull request, review, and merge actions themselves.

Example requests included:

- “Before fitting it, what are some other ways of replacing the missing values?”
- “Check if we got it right”—asking ChatGPT to inspect the revised data-download code.
- “Can we include the errors and the solutions in the review, in a way of suggestion?”—asking for help drafting actionable review feedback.

### Ceilidh Torrance

I used ChatGPT to assist with outlining, editing, and validating the report. The actual writing was completed by me, and all pull requests were reviewed, approved, and merged by team members themselves. 

Example requests include:

- "Could you provide the scaffolding for writing the summary."
- "Can you please compare this section to the report outline and let me know what needs to be revisited and what points are missing."

## References

Anwar, S. (n.d.). *Vehicle Sales Data* [Dataset]. Kaggle. https://www.kaggle.com/datasets/syedanwarafridi/vehicle-sales-data. Accessed November 21, 2026.
