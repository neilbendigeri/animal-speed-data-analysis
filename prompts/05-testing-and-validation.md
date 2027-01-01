# Testing and validation

*Reconstructed prompts · [All phases](README.md)*

## Check the pipeline and website

**Prompt**

> Write pytest tests using small synthetic datasets. Check breed matching, invalid measurements, export filenames and correlations with too few observations. Verify page navigation and check that student IDs stay out of the results.

**Outcome**

The test suite uses temporary input files and covers data preparation, analysis and Flask pages.

**Related files**

- [src/tests/conftest.py](../src/tests/conftest.py)
- [src/tests/test_data_pipeline.py](../src/tests/test_data_pipeline.py)
- [src/tests/test_analysis.py](../src/tests/test_analysis.py)
- [src/tests/test_web.py](../src/tests/test_web.py)
