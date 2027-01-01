"""Aggregate speed-indicator summaries without exposing individual records."""

from __future__ import annotations

from typing import Any

import pandas as pd

from animal_speed.data_pipeline import ranked_speed_mask


MIN_CORRELATION_SAMPLE_SIZE = 20

HUMAN_PREDICTORS = (
    ("bmi_source", "BMI (kg/m², source value)"),
    ("weight_kg", "Weight (kg)"),
    ("height_cm", "Height (cm)"),
    ("age_years", "Age (years)"),
    ("jump_distance_cm", "Jump distance (cm)"),
)

DOG_PREDICTORS = (
    ("custom_bmi_kg_m2", "Custom body-size index (kg/m²)"),
    ("length_max_cm", "Maximum body length (cm)"),
    ("height_max_cm", "Maximum height (cm)"),
    ("weight_mid_kg", "Midpoint weight (kg)"),
    ("profile_max_height_cm", "AKC maximum height (cm)"),
    ("profile_weight_mid_kg", "AKC midpoint weight (kg)"),
    ("profile_energy_level_score", "AKC energy-level score"),
    ("profile_trainability_score", "AKC trainability score"),
    ("profile_demeanor_score", "AKC demeanor score"),
    ("profile_grooming_frequency_score", "AKC grooming-frequency score"),
    ("profile_shedding_score", "AKC shedding score"),
)


def _spearman(x: pd.Series, y: pd.Series) -> float | None:
    ranked_x = x.rank(method="average")
    ranked_y = y.rank(method="average")
    coefficient = ranked_x.corr(ranked_y, method="pearson")
    if pd.isna(coefficient):
        return None
    return float(coefficient)


def _correlation_summary(
    frame: pd.DataFrame,
    *,
    outcome: str,
    predictors: tuple[tuple[str, str], ...],
) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
    for column, label in predictors:
        if column not in frame.columns:
            continue
        pairs = frame[[column, outcome]].apply(pd.to_numeric, errors="coerce").dropna()
        sample_size = int(len(pairs))
        coefficient = None
        status = "Ready"
        if sample_size < MIN_CORRELATION_SAMPLE_SIZE:
            status = f"Not ranked: fewer than {MIN_CORRELATION_SAMPLE_SIZE} paired rows"
        elif pairs[column].nunique() < 2 or pairs[outcome].nunique() < 2:
            status = "Not ranked: no variation in one of the variables"
        else:
            coefficient = _spearman(pairs[column], pairs[outcome])
            if coefficient is None:
                status = "Not ranked: correlation could not be calculated"
        results.append(
            {
                "column": column,
                "label": label,
                "rho": coefficient,
                "sample_size": sample_size,
                "status": status,
            }
        )
    results.sort(
        key=lambda item: (
            item["rho"] is not None,
            abs(item["rho"]) if item["rho"] is not None else -1,
        ),
        reverse=True,
    )
    return results


def _category_summary(
    frame: pd.DataFrame,
    *,
    category: str,
    outcome: str,
    label: str,
    minimum_group_size: int,
) -> dict[str, Any]:
    if category not in frame.columns:
        return {"label": label, "groups": []}
    rows = frame[[category, outcome]].copy()
    rows[outcome] = pd.to_numeric(rows[outcome], errors="coerce")
    rows[category] = rows[category].astype("string").str.strip()
    rows = rows.dropna(subset=[category, outcome])
    rows = rows.loc[rows[category].ne("")]
    grouped = (
        rows.groupby(category, observed=True)[outcome]
        .agg(sample_size="count", mean="mean", median="median")
        .reset_index()
    )
    groups = [
        {
            "category": str(row[category]),
            "sample_size": int(row["sample_size"]),
            "mean": float(row["mean"]),
            "median": float(row["median"]),
        }
        for _, row in grouped.iterrows()
        if int(row["sample_size"]) >= minimum_group_size
    ]
    groups.sort(key=lambda row: row["median"], reverse=True)
    return {"label": label, "groups": groups}


def _strongest_label(rows: list[dict[str, Any]]) -> str:
    ranked = [row for row in rows if row["rho"] is not None]
    if not ranked:
        return "There are not enough complete paired measurements to rank a numeric indicator."
    strongest = ranked[0]
    if strongest["rho"] > 0:
        direction = "positive"
    elif strongest["rho"] < 0:
        direction = "negative"
    else:
        direction = "neither positive nor negative"
    return (
        f"The largest absolute rank correlation in the tested variables is "
        f"{strongest['label']} (Spearman rho {strongest['rho']:.2f}, "
        f"n={strongest['sample_size']}; {direction}). This is an association, "
        "not evidence that the characteristic causes speed."
    )


def analyze_indicators(
    human: pd.DataFrame,
    dog: pd.DataFrame,
) -> dict[str, Any]:
    """Summarize numeric associations and safe, grouped category comparisons."""
    valid_dog = dog.loc[ranked_speed_mask(dog)]

    human_correlations = _correlation_summary(
        human,
        outcome="speed_m_s",
        predictors=HUMAN_PREDICTORS,
    )
    dog_correlations = _correlation_summary(
        valid_dog,
        outcome="avg_speed_mph",
        predictors=DOG_PREDICTORS,
    )
    return {
        "human": {
            "outcome": "Running speed (m/s)",
            "correlations": human_correlations,
            "strongest_summary": _strongest_label(human_correlations),
            "categories": [
                _category_summary(
                    human,
                    category="gender",
                    outcome="speed_m_s",
                    label="Student running speed by gender",
                    minimum_group_size=10,
                )
            ],
        },
        "dog": {
            "outcome": "Average lifetime FastCAT speed (mph)",
            "correlations": dog_correlations,
            "strongest_summary": _strongest_label(dog_correlations),
            "categories": [
                _category_summary(
                    valid_dog,
                    category="profile_group",
                    outcome="avg_speed_mph",
                    label="Average speed by breed group",
                    minimum_group_size=5,
                )
            ],
            "ranked_breed_count": len(valid_dog),
            "unranked_breed_count": len(dog) - len(valid_dog),
        },
        "method": (
            f"Numeric indicators are ranked by the absolute value of Spearman's "
            f"rank correlation using at least {MIN_CORRELATION_SAMPLE_SIZE} complete "
            "pairs. Ties receive average ranks. Category summaries are shown "
            "separately and are not compared as correlations."
        ),
    }
