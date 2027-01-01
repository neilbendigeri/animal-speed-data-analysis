# Implementation Roadmap

This roadmap sequences delivery around the data currently available. Items that require measurements not present in the source files remain gated until the data decision is resolved.

## 1. Confirm definitions and data scope

- The dog BMI-style formula is agreed as `weight / (height * body length)`. Use midpoint weight and maximum height and body length; convert the dimensions from cm to metres before multiplying so the resulting custom index is in kg/m^2.
- Use `avg_speed_mph` as the primary dog speed outcome, as agreed; label any maximum-speed comparison separately.
- Assess the provenance and consistency of the provided body-size data; obtain leg-length data and verify the source/method of the estimated muscle measure if those hypotheses are to be fully tested.
- Exclude breeds that are not marked ranked or do not have `avg_speed_mph` from dog correlation calculations, and report their count.
- Record decisions in the relevant specifications before implementing affected calculations.

**Exit checks:** variable definitions and units are unambiguous; breed-range handling is specified; unsupported claims are marked as out of scope or blocked.

## 2. Build and verify the data preparation pipeline

- Read the human file with its semicolon delimiter and normalize headers.
- Read the dog profile, speed, and additional measurement files; explicitly handle the blank first profile header and normalize breed keys.
- Validate numeric values, missing data, duplicate breed keys, and join cardinality.
- Convert max length and height from cm to metres, then use them with midpoint weight to compute the custom index in kg/m^2. Verify and disclose the provenance of the estimated skeletal muscle percentage before using it as a predictor.
- Export `RefinedHumanDataset.csv` and `RefinedDogDataset.csv` to the documented output directory.
- Produce a concise preparation summary with row counts, exclusions, and unmatched/unranked breeds.
- Add focused tests for parsing, joining, validation failures, and output contracts.

**Exit checks:** both outputs can be reproduced from the unchanged raw inputs; tests pass; no student IDs are exposed in public output.

## 3. Explain the datasets

- Create `/datasets` with descriptions of the human and dog sources, observation grain, columns, units, preparation, refined output files, and known limitations.
- Explain that the student and breed datasets are not matched samples.
- Show preparation counts and data-quality notes from the pipeline.

**Exit checks:** a reader can identify where each refined dataset came from and what one row represents.

## 4. Explore indicators of speed

- Create `/indicators` to visualize supported associations between speed and available characteristics.
- Start with variables actually present: human BMI, weight, height, age, gender, and jump distance; dog breed speed, weight/height ranges, and available profile traits.
- Keep human and dog analyses separate, label sample sizes, and avoid causal language.
- Rank numeric candidate indicators by absolute Spearman rank correlation, using at least 20 complete pairs; report coefficient and pair count. Present categorical group summaries separately.
- Do not plot individual student records; show aggregate correlations and category summaries only.

**Exit checks:** every displayed relationship has a stated variable definition, unit, sample size, and interpretation caveat.

## 5. Analyze Hypothesis 1

> Dog speed would correlate to BMI.

- Compute the agreed index using midpoint weight, maximum height, and maximum body length converted from cm to metres before multiplication; report its kg/m^2 units and limitations.
- Assess association with the agreed breed speed measure; visualize values and report the method, sample size, uncertainty, and limitations.

**Exit checks:** the custom dog index is not mislabeled as standard human BMI; conclusion matches the available evidence.

## 6. Analyze Hypothesis 2

> The fastest dog breeds are the skinniest and have the longest leg lengths.

- The custom index may be presented as an exploratory body-size proxy, not as a validated measure of thinness. Obtain a leg-length field before testing the leg-length claim.
- Define how to rank or compare breeds and how ties and breed-level ranges are handled.
- Until leg-length data is available, mark that part of the hypothesis as not testable, rather than substituting overall height or body length.

**Exit checks:** both body-build and leg-length claims are addressed with explicit measures or clearly marked data gaps.

## 7. Analyze Hypothesis 3

> Dogs with, on average, less wasted muscle will be the fastest.

- Replace “wasted muscle” with a measurable, scientifically defensible variable or proxy, defined before analysis. The extended breed dataset's estimated skeletal muscle percentage may be explored only after its source and method are verified.
- State whether the measure represents individuals or breed averages, and note that FastCAT sprint speed does not measure stamina or endurance.
- Do not treat descriptions such as “lean,” “athletic,” or “muscular” as quantitative measurements without a documented coding protocol.
- Until a valid measure is available, explain why the claim is not testable with the current files.

**Exit checks:** the operational definition is reproducible and conclusions do not overstate what the measure shows.

## 8. Present, review, and reproduce

- Complete `/hypotheses/1`, `/hypotheses/2`, and `/hypotheses/3` using the same scientific-method structure.
- Add responsive styling, accessible chart summaries, and navigation among all pages.
- Run the preparation pipeline and focused tests from a clean checkout using documented commands.
- Review every page for correct units, source attribution, privacy, missing-data notes, and non-causal wording.

**Exit checks:** all routes work, charts and explanatory text agree, tests pass, and a reader can reproduce the refined outputs and understand each conclusion's limitations.
