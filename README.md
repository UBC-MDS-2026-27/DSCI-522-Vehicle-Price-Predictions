# Predicting Vehicle Selling Prices

Authors: Jerry John Doviavu, Vaibhav Sharma, and Ceilidh Torrance.

## Project summary

How well can vehicle year and odometer readings predict selling prices? Using a reproducible sample of 5,000 records from the Vehicle Sales Data dataset, we compared linear regression with a baseline that predicts the median training price. Linear regression reduced mean cross-validation mean absolute error (MAE) by approximately 26.3%, from 7,092.95 USD to 5,229.50 USD. On the held-out test set, MAE was 5,319.82 USD and R² was approximately 0.40.

Vehicle year and odometer readings provide useful predictive information, but substantial errors remain. The model underestimates expensive vehicles and produces some unrealistic negative predictions, limiting its usefulness for precise individual valuations. Test performance was evaluated only for vehicles with recorded selling prices.

## Report

The project website is published at <https://ubc-mds-2026-27.github.io/DSCI-522-Vehicle-Price-Predictions/>. This URL is now the website of the project, and it replaces the earlier link that opened the report directly. The website has a homepage (this README), the report, and an About page. Read the report as [HTML](https://ubc-mds-2026-27.github.io/DSCI-522-Vehicle-Price-Predictions/analysis/vehicle-price-prediction.html) or as a [PDF](https://ubc-mds-2026-27.github.io/DSCI-522-Vehicle-Price-Predictions/analysis/vehicle-price-prediction.pdf).

The [Quarto source](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/blob/main/analysis/vehicle-price-prediction.qmd) of the report is included in this repository. Following the reproduction instructions below builds the whole website, including both versions of the report, in the `docs/` folder.

## Data

The analysis uses [Vehicle Sales Data on Kaggle](https://www.kaggle.com/datasets/syedanwarafridi/vehicle-sales-data), specifically `car_prices.csv`.

The analysis scripts download the CSV into `data/raw/`, select 5,000 records using random seed 522, and split them into 4,000 training observations and 1,000 test observations before exploratory analysis or learned preprocessing. The prepared splits are saved as `data/processed/car_train.csv` and `data/processed/car_test.csv`. Exploratory figures, summary tables, model evaluation results, and the fitted model are saved in `results/`.

The predictors are vehicle year and odometer reading, and the target is selling price. Missing predictor values are handled with median imputation inside the modeling pipeline. Imputation values are learned only from the relevant training data, including within each cross-validation fold.

## Dependencies

We run the analysis in a Docker container, so everyone uses the same software and package versions. [Git](https://git-scm.com/downloads) and [Docker](https://www.docker.com/) are the only programs you need to install to run the analysis. The image is built from the [Dockerfile](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/blob/main/Dockerfile) in this repository. It installs Python 3.12, Quarto 1.11.9, and uv 0.13.7, followed by the Python packages declared in [pyproject.toml](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/blob/main/pyproject.toml), with the exact versions locked in [uv.lock](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/blob/main/uv.lock). The image is published on Docker Hub at [ceilidhmtorrance/dsci-522-vehicle-price-predictions](https://hub.docker.com/r/ceilidhmtorrance/dsci-522-vehicle-price-predictions).

The direct Python dependencies include Click, Pandera, pandas, scikit-learn, matplotlib, Jupyter, kagglehub, ipykernel, nbclient, pyyaml, and pytest. The container installs these packages, so you do not need to install Python, uv, or Quarto yourself.

## How to run the analysis

The first run requires an internet connection to download the Kaggle data.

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

### 3. Run the complete analysis

Run the complete workflow inside the Docker container:

```bash
docker compose run --rm analysis-env make all
```

The Makefile coordinates data download, validation, training/test splitting, exploratory analysis, model fitting, evaluation, and the building of the website. This one command builds everything, from the data download to the finished website in `docs/`. The website consists of the homepage, the report as HTML and PDF, and the About page.

Prepared data are saved in `data/processed/`. Figures, tables, and the fitted model are saved in `results/`. Open `docs/index.html` in your browser to see the website that you built, and open `docs/analysis/vehicle-price-prediction.html` to read the report. The PDF version of the report is saved next to it as `docs/analysis/vehicle-price-prediction.pdf`.

The website is saved in the `docs/` folder. Building it on your computer does not immediately update the live website. Submit changes through a reviewed pull request into `main`, following [CONTRIBUTING.md](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/blob/main/CONTRIBUTING.md). GitHub Pages publishes from the `/docs` folder on `main`.

To rebuild only the website after you edit a page, run `docker compose run --rm analysis-env make publish`. Make uses file dependencies and modification times to determine which outputs need rebuilding. Running the command again without changing the inputs should leave existing outputs unchanged.

### 4. Clean generated files and rebuild

To remove everything that `make all` creates, including the downloaded data, the analysis results, and the website in `docs/`, run:

```bash
docker compose run --rm analysis-env make clean
```

The clean target also removes `docs/`, so run `make all` again using the Docker command above to rebuild everything, including the website.

Each `docker compose run --rm` command removes its temporary container when it finishes. Files written inside the shared project folder remain available on your computer.

## Running the tests

From the repository root, run the pytest suite inside the project container:

```bash
docker compose run --rm analysis-env make test
```

This target runs `uv run --locked python -m pytest` inside the container. The modeling helper tests check evaluation metrics, cross-validation summaries, and predicted-versus-actual plots. They cover normal inputs, edge cases, and invalid inputs using small synthetic datasets and temporary directories.

Data-validation checks run separately from the pytest suite. After the analysis workflow has downloaded the raw data, run:

```bash
docker compose run --rm analysis-env uv run --locked python tests/plant_bad_data.py --raw-data data/raw/car_prices.csv
```

This script checks that a good sample passes validation and that deliberately introduced problems trigger the expected errors or warnings.

## Contributing

If you want to change the analysis, add a package, or update the published report, please see [CONTRIBUTING.md](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/blob/main/CONTRIBUTING.md).

## Project organization

| Location | Purpose |
|---|---|
| `analysis/vehicle-price-prediction.qmd` | Quarto report source |
| `scripts/` | Command-line scripts for downloading data, preparing splits, exploratory analysis, and modeling |
| `results/` | Generated CSV tables, PNG figures, and the fitted model |
| `_quarto.yml` | Settings that turn the project into a Quarto website |
| `index.qmd` | Homepage of the website, which includes this README |
| `about.qmd` | About page that introduces the team |
| `.nojekyll` | Empty file that tells GitHub Pages to publish the files as they are |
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
| `docs/` | The built website (homepage, report as HTML and PDF, About page), published with GitHub Pages |
| `Makefile` | Coordinates the analysis, the website build, and cleanup |
| `src/` | Documented reusable functions used by the analysis scripts |
| `tests/` | Automated helper tests and a separate planted-data validation script |

## Licenses

The software code is licensed under the MIT License. The analysis report is licensed under Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International (CC BY-NC-ND 4.0). See [LICENSE.md](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/blob/main/LICENSE.md) for the project’s licensing documentation.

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
