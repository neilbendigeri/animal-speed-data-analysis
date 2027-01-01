# Project Requirements

## 1. Purpose

Create a reproducible data-analysis project and a multi-page website that presents findings about speed in human and dog datasets and evaluates three proposed dog-speed hypotheses. The intended audience is a Year 10 student in the UK, so explanations must be clear, appropriately qualified, and understandable without advanced statistical knowledge.

This document records what the project must do. The [technology and data contract](./tech-stack.md) describes the planned implementation and source-file details; the [constitution](./constitution.md) defines project principles; the [roadmap](./roadmap.md) sequences delivery.

## 2. Users and outcomes

- A reader can understand what the human and dog datasets contain, where the refined datasets come from, and what one row represents.
- A reader can explore which available characteristics are associated with speed, with humans and dogs analyzed separately.
- A reader can follow the scientific-method reasoning for each dog hypothesis, including evidence, conclusion, and limitations.
- A project maintainer can regenerate both refined datasets from the raw inputs and verify the preparation using automated tests.

## 3. Functional requirements

### FR-1: Prepare refined datasets

The project shall provide a Python data-preparation process that:

1. Reads the source files from `data/` without modifying them.
2. Parses and validates the human observations and dog breed data, including combining compatible dog sources using a documented breed-matching rule.
3. Produces a refined human dataset and a refined dog dataset with filenames beginning with `Refined`.
4. Records units, transformations, exclusions, unmatched breeds, missing values, and other relevant data-quality information.
5. Reports invalid or unexpected input clearly instead of silently generating incomplete or misleading output.
6. Keeps student IDs and individual-level human records out of public-facing pages and public downloads.

### FR-2: Explain the datasets

The datasets page shall:

- Describe the human and dog source datasets and their respective purposes.
- Credit the creators and link to the published datasets where known. Identify unverified sources, distinguish ranking pages from supplied summaries and link to the credits from every page.
- Explain the difference between individual student observations and breed-level dog summaries.
- Identify the refined human and dog outputs and summarize how they were created.
- Explain the important columns, units, row counts, exclusions, and data-quality limitations.
- Make clear that the human and dog datasets are separate populations and are not matched observations.

### FR-3: Explore indicators of speed

The indicators page shall:

- Answer the guiding question: **“Which characteristics are strongest indicators of speed?”**
- Show visualizations and suitable statistical summaries for characteristics available in the data.
- Keep human and dog analyses separate and label the population, variables, units, and sample size for each result.
- Rank numeric candidates by absolute Spearman rank correlation using at least 20 complete pairs; report the signed coefficient and paired-row count. Present categorical group comparisons separately, not as correlations.
- Do not show individual student records in charts or tables; present only aggregate statistics.
- Explain how “strongest” is assessed and avoid implying that an association proves cause and effect.
- Make missing data, range-based measurements, and other important limitations visible.

### FR-4: Evaluate Hypothesis 1

**Hypothesis:** Dog speed would correlate to BMI, where the proposed dog index is calculated as weight divided by height times body length.

The hypothesis page shall present the investigation using these scientific-method steps:

1. Question
2. Background and relevant variables
3. Hypothesis
4. Method
5. Results
6. Interpretation
7. Conclusion and limitations

The dog index shall be clearly identified as a custom BMI-style index rather than standard human BMI. Under the agreed selection rule, use midpoint weight and maximum height and body length. Convert height and body length from cm to metres before multiplying, then divide weight in kg by the resulting area; equivalently, calculate `weight_mid_kg / ((height_max_cm / 100) * (length_max_cm / 100))`. The page shall explain that the result has units of kg/m^2 and that using breed-level selected range values is an approximation. Compare it with average lifetime dog speed in mph as specified in the data contract.

### FR-5: Evaluate Hypothesis 2

**Hypothesis:** The fastest dog breeds are the skinniest and have the longest leg lengths.

The hypothesis page shall use the scientific-method steps listed in FR-4. It shall distinguish between:

- The available custom body-size index, which may be explored as a proxy but is not an established measure of “skinniest”; and
- Leg length, which is not currently present in the source data.

The page shall not substitute overall height or body length for leg length. Any portion that cannot be tested with available data shall be explicitly labeled as not testable and identify what additional measurement is needed.

### FR-6: Evaluate Hypothesis 3

**Hypothesis:** Dogs with, on average, less wasted muscle will be the fastest.

The hypothesis page shall use the scientific-method steps listed in FR-4. It shall explain that “wasted muscle” must be operationally defined before making a quantitative comparison. The available estimated skeletal muscle percentage may only be used with its estimate status and source/method limitations stated. The analysis shall not claim to test stamina or endurance using FastCAT sprint-speed results.

If the muscle measure cannot be validated as a suitable predictor, the page shall explain why the hypothesis is not fully testable with the available data and what additional evidence is needed.

### FR-7: Navigate between pages

The website shall provide clear navigation to:

- The dataset explanation page
- The speed-indicators page
- Hypothesis 1
- Hypothesis 2
- Hypothesis 3

## 4. Data and analysis requirements

- Use the source and output definitions in [tech-stack.md](./tech-stack.md).
- Use `avg_speed_mph` as the primary dog-speed outcome for correlation analyses. Any maximum-speed analysis must be clearly labeled separately.
- Do not invent missing measurements or infer leg length, body length, or muscle mass from unrelated fields or descriptive text.
- State the analysis method, sample size, selected speed and measurement variables, units, and relevant exclusions alongside results.
- Use correlation language for associations; do not make causal claims.
- Distinguish source measurements from derived values and explain any range-selection rule.
- Present a conclusion supported by the evidence, including a “not testable with current data” conclusion when appropriate.

## 5. Quality and presentation requirements

- Pages shall use clear headings, readable chart labels, and units on axes.
- Visualizations shall include an explanatory text summary so the main finding is not conveyed by color or chart shape alone.
- The site shall be usable at common desktop and mobile viewport sizes.
- Statistical explanations shall be understandable to the intended audience; define specialist terms such as correlation where they are used.
- Results must be reproducible from the documented raw inputs and preparation process.

## 6. Acceptance criteria

The project meets its initial requirements when:

1. Running the documented Python process creates both `RefinedHumanDataset.csv` and `RefinedDogDataset.csv` from the source data.
2. The human source is parsed correctly despite its semicolon delimiter, and student IDs are not exposed in public-facing output.
3. Dog sources are combined with documented breed matching and data-quality counts; unmatched, duplicate, or unranked records are not silently hidden.
4. All five requested page types load and link to one another.
5. The indicators page presents labeled, separate human and dog analyses and explains how candidate speed indicators are compared.
6. Each hypothesis page follows the scientific-method sequence and clearly states the outcome, evidence, and limitations.
7. The custom dog index converts maximum height and body length from cm to metres before multiplying, uses midpoint weight, has units of kg/m^2, and is not labeled as standard human BMI.
8. Hypothesis 2 does not present body height or length as leg length; missing leg-length data are clearly disclosed.
9. Hypothesis 3 does not equate sprint speed with endurance or treat an unverified estimate as definitive muscle data.
10. Automated tests cover the data-preparation contracts and representative website routes, and the documented test command passes.
