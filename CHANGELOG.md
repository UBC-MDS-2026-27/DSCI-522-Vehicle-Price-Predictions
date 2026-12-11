# Changelog

## Fixes from TA feedback

- **TA, Milestone 1:** inconsistent formatting: an in-text citation includes initials ("Caglayan Akay, E., Bolukbasi, Ö. F., & Bekar, E., 2018"), and italics and dashes vary across the list. ([#71](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/71))
    Fix: created references.bib file and inline references to automatically cite references with consistant formatting. 
- **TA, Milestone 1:** Does not discuss importance or limitations of findings: It doesn't say why the question matters.
    Expanded Limitations and Discussions section of analysis report. ([#78](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/78))
- **TA, Milestone 1:** Findings from project are not linked back to the application domain: the findings aren't linked back to the domain. Dealerships and auctions motivate the intro but never come back; "does not mean that our model is useful in practice" needs to say what it means for a dealer.
    Expanded Discussion and Conclusion sections of the analysis report to link back to applicaiton domain([#79](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/79))


## Fixes from peer feedback

- **Modular modelling and tested helper functions — Jerry John Doviavu.** In response to [peer feedback](https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/9#issuecomment-7497212739), tracked in [#66](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/issues/66), extracted `evaluate_predictions()`, `summarise_cv()`, and `plot_predicted_vs_actual()` into documented functions in `src/`, integrated them into the modelling script, and added 40 pytest cases covering normal, edge, and invalid inputs. Implemented and reviewed in [PR #74](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/74).
