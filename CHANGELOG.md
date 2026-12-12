# Changelog

## Fixes from TA feedback

- **TA, Milestone 1:** inconsistent formatting: an in-text citation includes initials ("Caglayan Akay, E., Bolukbasi, Ö. F., & Bekar, E., 2018"), and italics and dashes vary across the list. ([#71](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/71))
    Fix: created references.bib file and inline references to automatically cite references with consistant formatting. 
- **TA, Milestone 1:** Does not discuss importance or limitations of findings: It doesn't say why the question matters.
    Expanded Limitations and Discussions section of analysis report. ([#78](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/78))
- **TA, Milestone 1:** Findings from project are not linked back to the application domain: the findings aren't linked back to the domain. Dealerships and auctions motivate the intro but never come back; "does not mean that our model is useful in practice" needs to say what it means for a dealer.
    Expanded Discussion and Conclusion sections of the analysis report to link back to applicaiton domain([#79](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/79))
- **TA, Milestone 1:** There were many spelling or grammatical errors. They did not impact the understanding of the document: "models predicted" should be "model's predicted"; "the results … was" should be "were"; "used vehicles sales"; "cross validation" and "cross-validation" are both used; British and American spelling are mixed ("Summarise", "organisation" vs. "modeling", "analyzing"), etc.
    Fixed spelling and grammar mistakes and updated to use consistent American spelling. ([#83](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/83))


## Fixes from peer feedback

- **Peer review (reviewer: @abdullahNaeem202):** The modelling script keeps its logic in one function; smaller functions would make it easier to test.
  Extracted three documented modelling helpers into `src/`, integrated them into the CLI, and added 40 pytest cases covering normal, edge, and invalid inputs. ([#74](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/74))
- **Peer review (reviewer: @abdullahNaeem202):** Several values are typed into text, recommend reading from results CSVs to update automatically.
    Updated numeric values in analysis document to use inline python to reference values from CSV imports instead of manual values. ([#71](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/71))
- **Peer review (reviewer: @GritHub404):** Readers would like to see the references linked to the sources in text so they can checkout the data for themselves.
    Updated references to link directly to sources. ([#71](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/71))
- **Peer review (reviewers: @abdullahNaeem202 and @lymine1996):** Several references in bibliography lack DOIs or complete publication metadata. 
    Found DOIs and additional metadata for some references, some could not be updated. ([#84](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/84))
- **Peer review (reviewer: @abdullahNaeem202):** Line 10 lists your names. I would suggest adding your affiliations.
    Added affiliations and names to header of analysis document. ([#84](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/84))
- **Peer review (reviewer: @lymine1996):** Document how to run the test suite in README.md.
    Updated Makefile with command for running test suite and documented in README.md. ([#77](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/77) [#75](https://github.com/UBC-MDS-2026-27/DSCI-522-Vehicle-Price-Predictions/pull/75))
