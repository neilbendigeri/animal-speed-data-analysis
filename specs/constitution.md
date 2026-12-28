# Project Constitution

## Purpose

Build a reproducible, understandable analysis and a multi-page website that explores dog speed and the proposed relationships between speed and physical characteristics. The project is for a Year 10 UK audience: explanations should be clear, age-appropriate, and honest about uncertainty.

## Principles

1. **Specifications lead implementation.** Record changes to requirements, data contracts, or analysis methods in `specs/` before or alongside implementation. Code and tests must follow the agreed specifications.
2. **Reproducible data preparation.** Keep source files unchanged. A documented Python pipeline must parse, validate, combine, and export the human and dog datasets consistently. Generated datasets must have names beginning with `Refined`.
3. **Traceable and defensible analysis.** For each chart and statistic, state the variables, units, sample size, exclusions, and method. Correlation is not causation. Avoid claiming support for a hypothesis when data or study design cannot test it.
4. **No invented measurements.** Do not estimate body length, leg length, or muscle mass from breed descriptions, speed, or other measurements. If a hypothesis cannot be tested with the available columns, say so and identify the additional data needed.
5. **Protect people represented in data.** Do not expose student IDs or individual-level human records on the public-facing pages. Prefer aggregate summaries; describe the human data's origin and limitations without identifying participants.
6. **Units and definitions are explicit.** Normalize units during preparation and record the units in dataset documentation, chart labels, and analysis. Preserve source values where practical and make transformations auditable.
7. **Quality is testable.** Validate required columns, numeric conversions, ranges, missing values, join cardinality, and output shape. A failed validation must be visible and must not silently produce a success-shaped dataset.
8. **Accessible, understandable presentation.** Use descriptive page titles, readable labels, color choices that do not rely on color alone, and short explanations of statistical terms. Charts must have meaningful axes, units, and accessible text summaries.
9. **Small, focused changes.** Implement only work supported by the approved requirements. Keep raw inputs, refined outputs, analysis code, and presentation concerns clearly separated.

## Definition of done

A feature is complete when its relevant specification is satisfied, the data and analysis can be reproduced from the documented inputs, focused automated checks pass, and the result communicates its limitations clearly.

## Initial data constraints and open decisions

- `DATA_STUDENTS.csv` is semicolon-delimited and contains student-level rows, including `ID`, age, gender, weight, height, BMI, running speed, and jump distance. Public pages must not reveal IDs or individual records.
- `akc-data-latest.csv` contains breed-level characteristics. Its first header is blank (the breed name is imported under a generated header such as `H1`); height and weight are supplied as minimum/maximum ranges.
- `AKC_FastCAT_Breed_Speeds_Lifetime_2026-12-28.csv` contains breed-level lifetime speed summaries and dog counts, with ranked and potentially unranked statuses.
- `dog_data.csv` now provides breed-level minimum/maximum body length, height, and weight. The user confirmed length and height are in cm and weight is in kg.
- The agreed dog BMI-style index is weight / (height * body length). Convert height and body length from cm to m before multiplying, so the index is expressed in kg/m^2. It is a custom index, not the standard human BMI formula. Use midpoint weight and maximum height and body length, and state this selection rule when interpreting results.
- `akc_dog_breeds_dataset-v2.csv` contains 54 breed rows with min/mid/max length, height, and weight values, an estimated skeletal muscle percentage, length-to-height ratio fields, and a sparsely populated `fast_cat_mph` field. The user's selection rule is to use maximum values for ranged measures except weight, for which the midpoint is used.
- For the custom index, apply that selection rule directly after converting the dimensions to metres: `weight_mid_kg / ((height_max_cm / 100) * (length_max_cm / 100))`. Do not substitute the file's precomputed `custom_bmi_*` fields, whose calculation may use a different combination of range endpoints. Record the resulting units as kg/m^2.
- Leg length is not present in the current dog files and cannot be derived from the listed columns. The estimated skeletal muscle percentage needs source/method verification and is not automatically equivalent to “wasted muscle.” FastCAT speed is a sprint measure, not an endurance/stamina measure.
- Use `avg_speed_mph` from the lifetime speed dataset as the primary dog speed outcome for correlation analyses. Maximum speed may be used for a separately labeled fastest-record comparison, not silently substituted for the primary outcome.
- The student and dog records describe different populations and levels of aggregation. Their values must not be presented as a matched or directly comparable sample.
