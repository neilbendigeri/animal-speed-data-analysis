# Animal Speed Data Analysis

Which physical characteristics are most closely linked to running speed? This Python and Flask project explores 1,851 student observations and 295 dog breed records. It analyses the two groups separately and uses interactive Plotly charts to show how each measurement relates to speed.

Among the measurements tested, **jump distance** had the strongest association with student speed. For dogs, **maximum breed height** had the strongest association with average sprint speed. These patterns cannot establish cause and effect.

[Run locally](#run-locally) · [Data sources](#data-sources-and-acknowledgements) · [Code modules](#code-modules)

## Website screenshots

Select a screenshot to view it at full size.

| Overview | Datasets |
| --- | --- |
| [![Home page showing sample sizes and links to the three investigations](docs/screenshots/overview.png)](docs/screenshots/overview.png) | [![Datasets page showing the student study citation and how the data was prepared](docs/screenshots/datasets.png)](docs/screenshots/datasets.png) |
| Explore the six pages and see how many breeds have ranked speeds. | Trace each dataset to its source and see which records were included. |
| **Speed indicators** | **Investigation 1 · Body size and speed** |
| [![Bar chart showing jump distance has the strongest correlation with student running speed at 0.71](docs/screenshots/indicators.png)](docs/screenshots/indicators.png) | [![Scatter plot of the custom body index and average speed for 49 breeds](docs/screenshots/body-index.png)](docs/screenshots/body-index.png) |
| Compare how jump distance, height, age, weight and BMI relate to student speed. | The custom body index showed little association with speed across the 49 breeds with both measurements. |
| **Investigation 2 · Build and leg length** | **Investigation 3 · Muscle and sprinting** |
| [![Greyhound results showing the highest breed average of 33.44 mph](docs/screenshots/build-and-legs.png)](docs/screenshots/build-and-legs.png) | [![Muscle investigation explaining why the available estimates cannot measure muscle use](docs/screenshots/muscle.png)](docs/screenshots/muscle.png) |
| The Greyhound had the highest average speed. Direct leg measurements are missing, so the leg-length question remains open. | The available estimates cannot tell us how much muscle a dog uses while sprinting. |

## Data sources and acknowledgements

| Data used | Credit and source |
| --- | --- |
| Student running and jumping results | Karim Midoul, Badr Eddine EL Mohajir, Outman El Hichami and Adnan Souri (2024), [*Data of Physical Characteristics and Sports Performance Among Middle School Students*, Mendeley Data, v4](https://data.mendeley.com/datasets/j3htgdk4pn/4), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We removed IDs, filtered invalid speeds and summarised the results. |
| Breed profiles | Telmo Silva Filho's [`akcdata` collection](https://github.com/tmfilho/akcdata) draws on the [American Kennel Club (AKC) breed directory](https://www.akc.org/dog-breeds/). |
| Dog sprint speeds | The breed averages come from a summary of the [American Kennel Club Fast CAT lifetime rankings](https://www.apps.akc.org/apps/fastcat_ranking/) dated 28 December 2026. The AKC averages each dog's three fastest runs. The project uses the breed averages supplied in the summary. |
| Breed measurements | [PizzaMyHeart's Doggo Dimensions CSV](https://github.com/PizzaMyHeart/doggo-dimensions/blob/main/data.csv) supplies ranges for 51 breeds and credits [Dimensions.com](https://www.dimensions.com/collection/dogs-dog-breeds) for height and length. The extended file used for our index includes three additional breeds whose measurements remain unverified. |

See the [file-by-file source notes](specs/tech-stack.md#data-inputs) for download links, limitations and calculations.

## Run locally

Use Python 3.11 or newer from the project root. Place the student file and dog CSVs listed in [the data contract](specs/tech-stack.md#data-inputs) in `data/`. The speed summary and extended measurements must be supplied separately.

```powershell
python -m pip install -r requirements.txt
python -m pytest
python src/prepare_data.py  # Optional CSV export
python src/app.py
```

Open [the overview](http://127.0.0.1:5000/) and follow the links to datasets, indicators and the three investigations. Keep student data private, including the refined CSV which still contains individual observations.

## Code modules

| Module | Role |
| --- | --- |
| [app.py](src/app.py) | Creates and starts the local Flask app. |
| [prepare_data.py](src/prepare_data.py) | Reads command-line options, runs the export and prints the preparation summary. |
| [data_pipeline.py](src/animal_speed/data_pipeline.py) | Validates the raw files, cleans student records, joins dog data by breed and reports data quality. |
| [analysis.py](src/animal_speed/analysis.py) | Calculates rank correlations and summarises speed by category for students and dogs. |
| [web.py](src/animal_speed/web.py) | Defines Flask routes, builds Plotly charts and renders the HTML templates. |

## Call sequence

The website and CSV export both read the raw files. You can start the website without running the export.

### Website

1. `app.py` calls `web.create_app()`.
2. `create_app()` calls `data_pipeline.build_refined_datasets()` to prepare both datasets in memory, then passes them to `analysis.analyze_indicators()`.
3. `web.py` builds charts and registers routes. Once `create_app()` returns, `app.py` starts the server.
4. When you open a page, Flask calls the matching route in `web.py`, which renders the page using the prepared results.

### CSV export

1. `prepare_data.py` runs `main()`, which calls `data_pipeline.prepare_datasets()`.
2. `prepare_datasets()` calls `build_refined_datasets()`, then `write_refined_datasets()` to save both refined CSVs and `PreparationSummary.json` under `data/refined/` by default.
3. `main()` prints the returned summary.

## AI-assisted development

The [prompt collection](prompts/README.md) groups revised and reconstructed prompts by development phase. Each entry links to the relevant project files.
