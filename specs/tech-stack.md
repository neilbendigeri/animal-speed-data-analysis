# Technology Stack and Data Contract

## Stack

| Area | Choice | Use |
| --- | --- | --- |
| Runtime | Python 3.11 or newer | Data preparation, analysis, and web application |
| Data handling | pandas | Read CSVs, normalize columns, validate and join datasets, export refined CSVs |
| Web application | Flask with Jinja templates | Multi-page server-rendered website |
| Visualizations | Plotly | Interactive charts with labels, hover details, and text alternatives |
| Styling | Semantic HTML and responsive CSS | Accessible, responsive page layout and chart presentation |
| Tests | pytest | Focused tests for parsing, transformations, data contracts, and routes |

Use the repository's existing dependency and application conventions if implementation reveals they differ. Add dependencies only when implementation begins and the project needs them.

The initial implementation lives under `src/`. From the repository root, run `python src\prepare_data.py` to create the refined CSVs and aggregate preparation summary under `data\refined\`, `python src\app.py` to start the indicators website on `http://127.0.0.1:5000`, or `$env:PYTHONPATH = "src"; python -m pytest src\tests` to run the focused tests. Install the stack dependencies in the Python environment before running these commands.

## Data inputs

All raw inputs are read from `data/` and are treated as immutable source data.

### Human source

`data/DATA_STUDENTS.csv`

Karim Midoul, Badr Eddine EL Mohajir, Outman El Hichami and Adnan Souri (2024). [*Data of Physical Characteristics and Sports Performance Among Middle School Students*](https://data.mendeley.com/datasets/j3htgdk4pn/4). Mendeley Data, version 4, [DOI 10.17632/j3htgdk4pn.4](https://doi.org/10.17632/j3htgdk4pn.4). Licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).

The local file matches the SHA-256 checksum published for both versions 3 and 4. We cite version 4. The project removes IDs, excludes missing or invalid speeds and presents aggregate results.

- Delimiter: semicolon (`;`), not comma.
- Columns: `ID`, `Age_Y`, `Gender`, `Weight_Kg`, `Height_cm`, `BMI`, `Speed_m/s`, and `Jump _distance_cm`.
- Rows are individual student observations.
- Preserve the source BMI as a provided variable unless a separately specified validation/recalculation step is approved.
- Exclude `ID` from public-facing refined output and presentation. Do not publish individual records.
- Keep units explicit; do not convert the source speed or distances without documenting and testing the conversion.

### Dog breed profile source

`data/akc-data-latest.csv`

Telmo Silva Filho compiled [`akcdata`](https://github.com/tmfilho/akcdata) from the [American Kennel Club breed directory](https://www.akc.org/dog-breeds/). The [downloaded CSV](https://raw.githubusercontent.com/tmfilho/akcdata/master/data/akc-data-latest.csv) supplies breed traits and size ranges. The upstream file can change.

- The first CSV column has a blank header and contains the breed name (currently imported by common CSV readers as `H1`).
- Relevant numeric profile columns include `min_height`, `max_height` (cm), `min_weight`, and `max_weight` (kg). Other columns describe breed group, temperament, and categorical/ordinal traits.
- Treat min/max values as ranges, not as exact individual measurements.
- In this source, a weight range of `0` to `0` is an invalid placeholder rather than a real measurement; convert it to missing and report the count in the preparation summary.

### Dog speed source

`data/AKC_FastCAT_Breed_Speeds_Lifetime_2026-12-28.csv`

The source is the [American Kennel Club Fast CAT rankings](https://www.apps.akc.org/apps/fastcat_ranking/) with the **Lifetime** option selected. The AKC ranks each eligible dog using the mean of its three fastest runs over its lifetime. The supplied CSV summarises the rankings by breed as of 28 December 2026. The pipeline reads the supplied breed averages directly. The exact selection of dogs and calculation of those breed averages are undocumented.

- Breed key: `breed`; includes `dog_count`, minimum/maximum/average speed in mph and km/h, `ranking_period`, `extracted_date`, and `data_status`.
- Use `avg_speed_mph` as the primary dog speed outcome for correlation analyses; report it and the sample size. A maximum-speed comparison must be labeled separately.
- Retain status and dog count so ranked and unranked breeds are handled transparently.

### Legacy additional dog measurements

`data/dog_data.csv`

The optional local file matches [PizzaMyHeart's Doggo Dimensions `data.csv`](https://github.com/PizzaMyHeart/doggo-dimensions/blob/main/data.csv) across all 51 breeds. The [repository](https://github.com/PizzaMyHeart/doggo-dimensions) credits [Dimensions.com](https://www.dimensions.com/collection/dogs-dog-breeds) for dog height and length. To run the comparison, save the GitHub CSV as `data/dog_data.csv`.

- Columns: `breed`, `length_min`, `length_max`, `height_min`, `height_max`, `weight_min`, and `weight_max`.
- Provides breed-level ranges for body length and height in cm and weight in kg (units confirmed by the user), but lacks midpoints.
- The extended dataset below is the primary source for selected dog body measurements. Do not join both files as separate records; use the legacy file only for a documented comparison or validation.

### Extended dog breed dataset

`data/akc_dog_breeds_dataset-v2.csv`

The extended file was downloaded through [Google Gemini](https://gemini.google.com/). Its minimum and maximum lengths, heights and weights match [Doggo Dimensions](https://github.com/PizzaMyHeart/doggo-dimensions/blob/main/data.csv) for all 51 shared breeds. Three additional breeds (Greyhound, Saluki and Miniature American Shepherd) have no corresponding row in that source. Their measurements and the muscle estimates across the file remain unverified. Treat the custom index as exploratory.

- Contains 54 breed rows. Measurement columns explicitly specify length and height in cm and weight in kg, each with minimum, midpoint, and maximum values.
- Apply the user's selection rule for ranged measurements: use the maximum for non-weight measurements and `weight_mid_kg` for weight. Convert the selected height and length from cm to m before multiplying; calculate `weight_mid_kg / ((height_max_cm / 100) * (length_max_cm / 100))` and label it as kg/m^2. Do not rely on the supplied `custom_bmi_min`, `custom_bmi_mid`, or `custom_bmi_max` for this selected combination.
- Includes `est_skeletal_muscle_pct`, an estimated value whose source and method need verification before interpreting it as a measure of muscle or “wasted muscle.”
- Includes length-to-height ratio fields, but not leg length; a body proportion must not be presented as a leg-length measurement.
- `fast_cat_mph` is populated for only 8 of 54 rows. Prefer a validated speed measure from the lifetime speed source for analysis and report any missingness.
- The max-except-weight selection applies to the ranged physical measurements, not to the speed outcome. Use the lifetime source's `avg_speed_mph` for the primary correlation analyses.

## Refined dataset contract

The Python preparation pipeline will produce:

- `RefinedHumanDataset.csv`
- `RefinedDogDataset.csv`

The filenames begin with the required `Refined` prefix. Store generated files in a documented output location; default to `data/refined/` unless the implementation specification chooses another location.

### Human output

- One row per valid source student observation.
- Parse the semicolon-delimited source correctly and normalize column names without losing meaning.
- Must include the measurements used by the analysis (at minimum BMI and speed with their units clearly represented).
- Must not include the source `ID` in a public distribution of the refined data.
- Invalid numeric rows and exclusions must be counted and reported, not silently discarded.

### Dog output

- One row per breed after combining breed profile and speed data.
- Join on normalized breed names; retain a canonical display breed name.
- Validate that the join has the expected cardinality. Report matched, unmatched, duplicate, and unranked records.
- Include speed, dog count, status, and available breed profile measurements with explicit units.
- Include selected body-length, height, and weight values from `akc_dog_breeds_dataset-v2.csv` if the breed join is validated.
- Include the custom index calculated from the specified selected values. Keep estimated skeletal muscle percentage labeled as an estimate and document its source/method limitations.
- Do not create a leg-length column; the current files do not provide that measure.

## Analysis and presentation contract

- Flask pages: `/datasets`, `/indicators`, `/hypotheses/1`, `/hypotheses/2`, and `/hypotheses/3`.
- The datasets page explains both raw sources, their grain (student vs breed), preparation, and the two refined outputs.
- The indicators page compares supported candidate predictors of speed and identifies the statistic/visual encoding used.
- Each hypothesis page presents the scientific-method sequence: question, background/variables, hypothesis, method, results, interpretation, and conclusion/limitations. Clearly mark a step as blocked or not testable when required data are missing.
- Report correlation coefficients and sample sizes where suitable; use plots that expose the underlying distribution and avoid implying causality.
- Provide chart text summaries and meaningful axis labels/units.
- Rank numeric candidate indicators by absolute Spearman rank correlation with at least 20 complete paired observations; report the signed coefficient and sample size. Summarize categorical groups separately. Do not expose individual human records through plots or tables.
- Do not combine student-level observations with breed-level observations as if they were paired measurements.

## Validation expectations

Automated tests should cover the semicolon parser, the unnamed dog-breed header, numeric conversion, breed join behavior, duplicate/unmatched handling, output columns/privacy, and representative page responses. The pipeline should fail clearly when required source files or columns are missing or invalid.

### Validation and matching details

Use the lifetime speed list as the base. Match exact keys after removing accents, ignoring case and treating punctuation and whitespace as separators. Reject duplicate keys and empty input tables. Keep missing statuses in the export and count them as excluded. Only a trimmed, case-insensitive ranked status with an average speed qualifies. Require non-negative whole dog counts, positive counts for ranked breeds and positive, ordered mph speeds where supplied. Check each available measurement endpoint even if its partner is absent.

Export only the named student characteristics and speed. Reject a source with no usable student speeds. Show gender groups with at least 10 students and breed groups with at least 5 breeds. Omit student chart bins below 20 observations.

## Website organisation and investigations

The overview at `/` links to the five study pages. Shared navigation follows the roadmap order. Serve Plotly locally. For Hypothesis 1 use the indicators calculation and describe the observed association without a significance claim. For Hypothesis 2 show all joint leaders by average lifetime speed among ranked breeds, including those with missing measurements. Compare their indices with the lowest available index as an exploratory check only. Hypothesis 3 remains qualitative until the measure is defined and verified.
