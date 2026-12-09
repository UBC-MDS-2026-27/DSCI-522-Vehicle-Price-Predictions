# Makefile for the vehicle selling price analysis.
#
# Run it inside the container, from the repository root:
#   docker compose run --rm analysis-env make all      # run everything
#   docker compose run --rm analysis-env make clean    # start again from scratch
#
# Make only reruns a step when its input data or its script has changed.
# Our Dockerfile does not put the uv environment on the PATH, so every
# command starts with `uv run`.

# --- File names, set once so that each rule below stays short -------------

RAW_DATA        = data/raw/car_prices.csv
TRAIN_DATA      = data/processed/car_train.csv
TEST_DATA       = data/processed/car_test.csv

# Everything scripts/eda.py writes to results/
EDA_OUTPUTS     = results/summary-statistics-table1.csv \
                  results/selling-price-distribution-figure1.png \
                  results/selling-price-vs-odometer-figure2.png \
                  results/selling-price-by-year-figure3.png

# Everything scripts/model_and_evaluate.py writes to results/
MODEL_OUTPUTS   = results/regression-cross-val-folds-table2.csv \
                  results/regression-cross-val-summary-table3.csv \
                  results/model-comparison-table4.csv \
                  results/regression-test-performance-table5.csv \
                  results/predicted-vs-actual-figure4.png \
                  results/linear-regression-model.pkl

REPORT_QMD      = analysis/vehicle-price-prediction.qmd
REPORT_HTML     = analysis/vehicle-price-prediction.html

# --- Phony targets: names for groups of steps, not files ------------------

.PHONY: all publish clean

# `make all` runs the whole analysis, from download to the published report.
all: publish

# --- Pipeline steps, in the order they run --------------------------------

# 1. Download the raw data from Kaggle (needs an internet connection).
#    It depends only on its script, so it is not downloaded again unless
#    the script changes or `make clean` removed the file.
$(RAW_DATA): scripts/download_data.py
	uv run python scripts/download_data.py \
	    --dataset syedanwarafridi/vehicle-sales-data \
	    --file-name car_prices.csv \
	    --write-to $(RAW_DATA)

# 2. Validate the raw data, then sample it and split it into train and test.
#    (`&:` tells Make that one run of the script creates both files.)
$(TRAIN_DATA) $(TEST_DATA) &: scripts/clean_validate_split.py $(RAW_DATA)
	uv run python scripts/clean_validate_split.py \
	    --raw-data $(RAW_DATA) \
	    --train-out $(TRAIN_DATA) \
	    --test-out $(TEST_DATA) \
	    --sample-size 5000 \
	    --test-size 0.2 \
	    --seed 522

# 3. Exploratory table and figures. They use the training data only.
$(EDA_OUTPUTS) &: scripts/eda.py $(TRAIN_DATA)
	uv run python scripts/eda.py \
	    --train-data $(TRAIN_DATA) \
	    --write-to results

# 4. Fit the model and evaluate it (cross-validation, then the test set).
$(MODEL_OUTPUTS) &: scripts/model_and_evaluate.py $(TRAIN_DATA) $(TEST_DATA)
	uv run python scripts/model_and_evaluate.py \
	    --train-data $(TRAIN_DATA) \
	    --test-data $(TEST_DATA) \
	    --results-dir results \
	    --cv-folds 5

# 5. Render the report. It shows every table and figure from steps 3 and 4,
#    so it is rebuilt when the .qmd or any of those files changes.
$(REPORT_HTML): $(REPORT_QMD) $(EDA_OUTPUTS) $(MODEL_OUTPUTS)
	uv run quarto render $(REPORT_QMD)

# 6. Publish: copy the rendered report to docs/index.html, which GitHub
#    Pages serves. Commit and push docs/ after this step.
publish: docs/index.html

docs/index.html: $(REPORT_HTML)
	mkdir -p docs
	cp $(REPORT_HTML) docs/index.html
	touch docs/.nojekyll

# --- Start again from scratch ----------------------------------------------

# `make clean` deletes everything the pipeline made, so `make all` starts
# fresh. It keeps docs/ because GitHub Pages serves the report from there
# (the next `make all` replaces it).
clean:
	rm -rf data/raw/car_prices.csv data/processed results
	rm -rf $(REPORT_HTML) analysis/vehicle-price-prediction_files
