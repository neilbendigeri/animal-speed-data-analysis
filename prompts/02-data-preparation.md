# Data preparation

*Reconstructed prompts · [All phases](README.md)*

## Build reproducible datasets

**Prompt**

> Read the semicolon-separated student file and remove student IDs. Standardise breed names across the dog files, check for duplicate keys and report unmatched breeds. Keep the raw files unchanged. Let me export both cleaned datasets and a summary of data quality.

**Outcome**

The pipeline builds both datasets in memory. The export command saves two refined CSVs and `PreparationSummary.json`.

**Related files**

- [specs/tech-stack.md](../specs/tech-stack.md)
- [src/animal_speed/data_pipeline.py](../src/animal_speed/data_pipeline.py)
- [src/prepare_data.py](../src/prepare_data.py)
