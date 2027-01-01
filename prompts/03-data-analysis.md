# Data analysis

*Reconstructed prompts · [All phases](README.md)*

## Compare indicators of speed

**Prompt**

> Which measurements show the strongest associations with speed? Rank numeric indicators by absolute Spearman correlation using at least 20 complete pairs. Show the direction and sample size for each association. Summarise categories separately and use ranked average speeds for dogs.

**Outcome**

The analysis reports student and breed results separately and explains why some indicators cannot be ranked.

**Related files**

- [src/animal_speed/analysis.py](../src/animal_speed/analysis.py)
- [specs/requirement.md](../specs/requirement.md)

## Investigate dog body size

**Prompt**

> Calculate a custom index by dividing midpoint weight in kilograms by the product of maximum height and maximum body length in metres. Compare it with average breed speed. Include every breed tied for fastest and flag missing measurements.

**Outcome**

The investigation uses a custom index in kg/m². It explains why this index alone cannot establish thinness or leg length.

**Related files**

- [src/animal_speed/data_pipeline.py](../src/animal_speed/data_pipeline.py)
- [src/animal_speed/web.py](../src/animal_speed/web.py)
- [src/animal_speed/templates/hypothesis.html](../src/animal_speed/templates/hypothesis.html)

## Assess the muscle hypothesis

**Prompt**

> Can the estimated skeletal muscle percentage tell us how much muscle a dog uses when sprinting? Check how the estimate was obtained and explain what evidence we would need to test the claim.

**Outcome**

The third investigation explains why the unverified estimate cannot measure muscle use. It leaves the correlation uncalculated.

**Related files**

- [specs/requirement.md](../specs/requirement.md)
- [src/animal_speed/templates/hypothesis.html](../src/animal_speed/templates/hypothesis.html)
