# Changelog

## Fixes from TA feedback

- **TA, Milestone 1:** "inconsistent formatting: an in-text citation includes initials ("Caglayan Akay, E., Bolukbasi, Ö. F., & Bekar, E., 2018"), and italics and dashes vary across the list."
    Fix: created references.bib file and inline references to automatically cite references with consistent formatting. ([#71](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/71))
- **TA, Milestone 1:** "Does not discuss importance or limitations of findings: It doesn't say why the question matters."
    Fix: Expanded the Limitations and Discussion sections and updated the Summary to explain the relevance to dealership bidding and the limitations caused by prediction errors. ([#78](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/78), [report source](analysis/vehicle-price-prediction.qmd))
- **TA, Milestone 1:** "Findings from project are not linked back to the application domain: the findings aren't linked back to the domain. Dealerships and auctions motivate the intro but never come back; "does not mean that our model is useful in practice" needs to say what it means for a dealer."
    Fix: Expanded Discussion and Conclusion sections of the analysis report to link back to application domain ([#79](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/79))
- **TA, Milestone 1:** "There were many spelling or grammatical errors. They did not impact the understanding of the document: "models predicted" should be "model's predicted"; "the results … was" should be "were"; "used vehicles sales"; "cross validation" and "cross-validation" are both used; British and American spelling are mixed ("Summarise", "organisation" vs. "modeling", "analyzing"), etc."
    Fix: Corrected spelling and grammar mistakes and updated to use consistent American spelling. ([#83](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/83))
- **TA, Milestone 1:** "The 'Project organisation' table leaves out index.html, which is in the root."
    Fix: The README project organization table now lists the publication copy at its current location, `docs/index.html`. ([README entry](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/blob/e7dec43/README.md#L133))
- **TA, Milestone 1:** "Table 2 isn't rounded digit-wise, headers use R_squared and sellingprice, and raw print() and dtype output appears in the report."
    Fix: Rounded displayed table values and replaced raw column names with readable labels. The report presents saved analysis results without console diagnostics. ([#93](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/93))

## Fixes from peer feedback

- **Peer review (reviewer: @abdullahNaeem202):** "The modeling script keeps its logic in one function; smaller functions would make it easier to test."
    Fix: Extracted three documented modeling helpers into `src/`, integrated them into the CLI, and added 40 pytest cases covering normal, edge, and invalid inputs. ([#74](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/74))
- **Peer review (reviewer: @abdullahNaeem202):** "Several values are typed into text, recommend reading from results CSVs to update automatically."
    Fix: Replaced typed report values with inline Python or qualitative wording. Sample counts now come from the prepared training and test splits, which are declared as report dependencies in the Makefile. ([#71](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/71), [#91](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/91), [report source](analysis/vehicle-price-prediction.qmd), [Makefile](Makefile))
- **Peer review (reviewer: @GritHub404):** "Readers would like to see the references linked to the sources in text so they can check out the data for themselves."
    Fix: Updated references to link directly to sources. ([#71](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/71))
- **Peer review (reviewers: @abdullahNaeem202 and @lymine1996):** "Several references in bibliography lack DOIs or complete publication metadata."
    Fix: Found DOIs and additional metadata for some references, some could not be updated. ([#84](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/84))
- **Peer review (reviewer: @abdullahNaeem202):** "Line 10 lists your names. I would suggest adding your affiliations."
    Fix: Added affiliations and names to header of analysis document. ([#84](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/84))
- **Peer review (reviewer: @lymine1996):** "Document how to run the test suite in README.md."
    Fix: Updated Makefile with command for running test suite and documented in README.md. ([#77](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/77), [#75](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/75))
- **Peer review (reviewer: @abdullahNaeem202):** "The folder holds train.csv and test.csv from an earlier commit, while the README and the pipeline now write car_train.csv and car_test.csv. [...] remove the older two files, or add data/processed/ to .gitignore, since the pipeline recreates them."
    Fix: Removed the old tracked copies of the processed data and added the generated data and results folders to `.gitignore` so they are no longer tracked. ([#81](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/81))
