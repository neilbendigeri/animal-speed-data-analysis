"""Load, validate, and refine the project's source datasets."""

from __future__ import annotations

import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


class DataValidationError(ValueError):
    """Raised when an input dataset cannot satisfy its documented contract."""


@dataclass
class PreparedDatasets:
    human: pd.DataFrame
    dog: pd.DataFrame
    summary: dict[str, Any]


HUMAN_FILE = "DATA_STUDENTS.csv"
PROFILE_FILE = "akc-data-latest.csv"
SPEED_FILE = "AKC_FastCAT_Breed_Speeds_Lifetime_2026-12-28.csv"
MEASUREMENTS_FILE = "akc_dog_breeds_dataset-v2.csv"
LEGACY_FILE = "dog_data.csv"

HUMAN_COLUMN_MAP = {
    "Age_Y": "age_years",
    "Gender": "gender",
    "Weight_Kg": "weight_kg",
    "Height_cm": "height_cm",
    "BMI": "bmi_source",
    "Speed_m/s": "speed_m_s",
    "Jump _distance_cm": "jump_distance_cm",
}

HUMAN_NUMERIC_COLUMNS = (
    "age_years",
    "weight_kg",
    "height_cm",
    "bmi_source",
    "speed_m_s",
    "jump_distance_cm",
)

PROFILE_NUMERIC_COLUMNS = (
    "min_height",
    "max_height",
    "min_weight",
    "max_weight",
    "grooming_frequency_value",
    "shedding_value",
    "energy_level_value",
    "trainability_value",
    "demeanor_value",
)

PROFILE_CATEGORY_COLUMNS = (
    "group",
    "grooming_frequency_category",
    "shedding_category",
    "energy_level_category",
    "trainability_category",
    "demeanor_category",
)

MEASUREMENT_NUMERIC_COLUMNS = (
    "length_min_cm",
    "length_mid_cm",
    "length_max_cm",
    "height_min_cm",
    "height_mid_cm",
    "height_max_cm",
    "weight_min_kg",
    "weight_mid_kg",
    "weight_max_kg",
)

LEGACY_COLUMN_MAP = {
    "length_min": "length_min_cm",
    "length_max": "length_max_cm",
    "height_min": "height_min_cm",
    "height_max": "height_max_cm",
    "weight_min": "weight_min_kg",
    "weight_max": "weight_max_kg",
}


def normalize_breed(value: Any) -> str:
    """Return a conservative, case-insensitive key for matching breed names."""
    if value is None or pd.isna(value):
        return ""
    text = unicodedata.normalize("NFKD", str(value or ""))
    text = text.encode("ascii", "ignore").decode("ascii").casefold()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _read_csv(path: Path, *, sep: str = ",") -> pd.DataFrame:
    if not path.is_file():
        raise FileNotFoundError(f"Required source file not found: {path}")
    frame = pd.read_csv(path, sep=sep, encoding="utf-8-sig")
    if frame.empty:
        raise DataValidationError(f"{path.name} contains no data rows")
    frame.columns = frame.columns.str.strip()
    if frame.columns.has_duplicates:
        raise DataValidationError(f"{path.name} contains duplicate headers")
    return frame


def _require_columns(frame: pd.DataFrame, columns: tuple[str, ...], source: str) -> None:
    missing = [column for column in columns if column not in frame.columns]
    if missing:
        raise DataValidationError(
            f"{source} is missing required column(s): {', '.join(missing)}"
        )


def _set_breed_column(frame: pd.DataFrame, source: str) -> pd.DataFrame:
    result = frame.copy()
    if "breed" not in result.columns:
        first_column = result.columns[0] if len(result.columns) else None
        if first_column is not None and (
            not str(first_column).strip()
            or str(first_column).casefold().startswith("unnamed:")
        ):
            result = result.rename(columns={first_column: "breed"})
    _require_columns(result, ("breed",), source)
    result["breed"] = result["breed"].astype("string").str.strip()
    result["_breed_key"] = result["breed"].map(normalize_breed)
    if result["_breed_key"].eq("").any():
        raise DataValidationError(f"{source} contains a blank breed name")
    duplicates = result.loc[
        result["_breed_key"].duplicated(keep=False), "breed"
    ].drop_duplicates()
    if not duplicates.empty:
        examples = ", ".join(duplicates.astype(str).head(5))
        raise DataValidationError(
            f"{source} contains duplicate normalized breed names: {examples}"
        )
    return result


def _numeric_columns(
    frame: pd.DataFrame,
    columns: tuple[str, ...],
    *,
    source: str,
    required: tuple[str, ...] = (),
) -> tuple[pd.DataFrame, dict[str, int], dict[str, int]]:
    result = frame.copy()
    invalid_counts: dict[str, int] = {}
    missing_counts: dict[str, int] = {}
    for column in columns:
        original = result[column]
        text = original.astype("string").str.strip()
        present = original.notna() & text.ne("")
        converted = pd.to_numeric(original, errors="coerce")
        non_finite = converted.isin((np.inf, -np.inf))
        invalid = (present & converted.isna()) | non_finite
        missing = ~present
        converted = converted.mask(non_finite)
        invalid_counts[column] = int(invalid.sum())
        missing_counts[column] = int(missing.sum())
        result[column] = converted
        if column in required and (invalid.any() or missing.any()):
            raise DataValidationError(
                f"{source} requires valid numeric values in '{column}' "
                f"(invalid: {invalid_counts[column]}, missing: {missing_counts[column]})"
            )
    return result, invalid_counts, missing_counts


def _validate_ordered_range(
    frame: pd.DataFrame,
    *,
    source: str,
    minimum: str,
    maximum: str,
    midpoint: str | None = None,
) -> None:
    columns = [minimum, maximum]
    if midpoint:
        columns.append(midpoint)
    values = frame[columns]
    invalid = values.le(0).any(axis=1)
    invalid |= frame[minimum].gt(frame[maximum])
    if midpoint:
        invalid |= frame[minimum].gt(frame[midpoint])
        invalid |= frame[midpoint].gt(frame[maximum])
    invalid_count = int(invalid.sum())
    if invalid_count:
        raise DataValidationError(
            f"{source} contains {invalid_count} invalid {minimum}/{maximum} "
            "measurement range(s)"
        )


def _human_data(data_dir: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    raw = _read_csv(data_dir / HUMAN_FILE, sep=";")
    _require_columns(
        raw,
        ("ID", *HUMAN_COLUMN_MAP.keys()),
        HUMAN_FILE,
    )

    # Drop the student identifier before any data is transformed or exported.
    human = raw[list(HUMAN_COLUMN_MAP)].rename(columns=HUMAN_COLUMN_MAP)
    human["gender"] = human["gender"].astype("string").str.strip().str.casefold()
    human, invalid, missing = _numeric_columns(
        human,
        HUMAN_NUMERIC_COLUMNS,
        source=HUMAN_FILE,
    )
    for column in ("weight_kg", "height_cm", "bmi_source"):
        invalid_domain = human[column].notna() & human[column].le(0)
        invalid[column] += int(invalid_domain.sum())
        human.loc[invalid_domain, column] = np.nan
    for column in ("age_years", "speed_m_s", "jump_distance_cm"):
        invalid_domain = human[column].notna() & human[column].lt(0)
        invalid[column] += int(invalid_domain.sum())
        human.loc[invalid_domain, column] = np.nan

    excluded_no_speed = int(human["speed_m_s"].isna().sum())
    human = human.loc[human["speed_m_s"].notna()].reset_index(drop=True)
    if human.empty:
        raise DataValidationError(f"{HUMAN_FILE} contains no valid student speeds")
    summary = {
        "source_rows": int(len(raw)),
        "rows_written": int(len(human)),
        "excluded_missing_or_invalid_speed": excluded_no_speed,
        "invalid_numeric_values_by_column": invalid,
        "missing_numeric_values_by_column": missing,
    }
    return human, summary


def _profile_data(data_dir: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    profile = _set_breed_column(
        _read_csv(data_dir / PROFILE_FILE),
        PROFILE_FILE,
    )
    _require_columns(
        profile,
        ("group", *PROFILE_NUMERIC_COLUMNS, *PROFILE_CATEGORY_COLUMNS[1:]),
        PROFILE_FILE,
    )
    profile, invalid, missing = _numeric_columns(
        profile,
        PROFILE_NUMERIC_COLUMNS,
        source=PROFILE_FILE,
    )
    zero_weight_sentinel = profile["min_weight"].eq(0) & profile["max_weight"].eq(0)
    zero_weight_count = int(zero_weight_sentinel.sum())
    if zero_weight_count:
        profile.loc[zero_weight_sentinel, ["min_weight", "max_weight"]] = np.nan
        missing["min_weight"] += zero_weight_count
        missing["max_weight"] += zero_weight_count
    _validate_ordered_range(
        profile,
        source=PROFILE_FILE,
        minimum="min_height",
        maximum="max_height",
    )
    _validate_ordered_range(
        profile,
        source=PROFILE_FILE,
        minimum="min_weight",
        maximum="max_weight",
    )
    selected_columns = [
        "breed",
        "_breed_key",
        "group",
        *PROFILE_NUMERIC_COLUMNS,
        *PROFILE_CATEGORY_COLUMNS[1:],
    ]
    profile = profile[selected_columns].rename(
        columns={
            "breed": "profile_breed",
            "group": "profile_group",
            "min_height": "profile_min_height_cm",
            "max_height": "profile_max_height_cm",
            "min_weight": "profile_min_weight_kg",
            "max_weight": "profile_max_weight_kg",
            "grooming_frequency_value": "profile_grooming_frequency_score",
            "shedding_value": "profile_shedding_score",
            "energy_level_value": "profile_energy_level_score",
            "trainability_value": "profile_trainability_score",
            "demeanor_value": "profile_demeanor_score",
            "grooming_frequency_category": "profile_grooming_frequency_category",
            "shedding_category": "profile_shedding_category",
            "energy_level_category": "profile_energy_level_category",
            "trainability_category": "profile_trainability_category",
            "demeanor_category": "profile_demeanor_category",
        }
    )
    profile["profile_weight_mid_kg"] = (
        profile["profile_min_weight_kg"] + profile["profile_max_weight_kg"]
    ) / 2
    return profile, {
        "source_rows": int(len(profile)),
        "invalid_numeric_values_by_column": invalid,
        "missing_numeric_values_by_column": missing,
        "zero_encoded_missing_weight_ranges": zero_weight_count,
    }


def _measurement_data(data_dir: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    measurements = _set_breed_column(
        _read_csv(data_dir / MEASUREMENTS_FILE),
        MEASUREMENTS_FILE,
    )
    _require_columns(
        measurements,
        ("breed", *MEASUREMENT_NUMERIC_COLUMNS),
        MEASUREMENTS_FILE,
    )
    measurements, invalid, missing = _numeric_columns(
        measurements,
        MEASUREMENT_NUMERIC_COLUMNS,
        source=MEASUREMENTS_FILE,
        required=MEASUREMENT_NUMERIC_COLUMNS,
    )
    for minimum, midpoint, maximum in (
        ("length_min_cm", "length_mid_cm", "length_max_cm"),
        ("height_min_cm", "height_mid_cm", "height_max_cm"),
        ("weight_min_kg", "weight_mid_kg", "weight_max_kg"),
    ):
        _validate_ordered_range(
            measurements,
            source=MEASUREMENTS_FILE,
            minimum=minimum,
            midpoint=midpoint,
            maximum=maximum,
        )
    optional_columns = [
        column
        for column in (
            "length_to_height_ratio",
            "est_skeletal_muscle_pct",
            "fast_cat_mph",
        )
        if column in measurements.columns
    ]
    if optional_columns:
        measurements, optional_invalid, optional_missing = _numeric_columns(
            measurements,
            tuple(optional_columns),
            source=MEASUREMENTS_FILE,
        )
        invalid.update(optional_invalid)
        missing.update(optional_missing)
    selected_columns = [
        "breed",
        "_breed_key",
        *MEASUREMENT_NUMERIC_COLUMNS,
        *optional_columns,
    ]
    return measurements[selected_columns], {
        "source_rows": int(len(measurements)),
        "invalid_numeric_values_by_column": invalid,
        "missing_numeric_values_by_column": missing,
    }


def ranked_speed_mask(dog: pd.DataFrame) -> pd.Series:
    status = dog["data_status"].astype("string").str.strip().str.casefold()
    return status.eq("ranked").fillna(False) & dog["avg_speed_mph"].notna()


def _speed_data(data_dir: Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    speed = _set_breed_column(
        _read_csv(data_dir / SPEED_FILE),
        SPEED_FILE,
    )
    required = ("dog_count", "avg_speed_mph", "max_speed_mph", "data_status")
    _require_columns(speed, required, SPEED_FILE)
    numeric_columns = tuple(
        column
        for column in (
            "dog_count",
            "min_speed_mph",
            "max_speed_mph",
            "avg_speed_mph",
            "min_speed_kmh",
            "max_speed_kmh",
            "avg_speed_kmh",
        )
        if column in speed.columns
    )
    speed, invalid, missing = _numeric_columns(
        speed,
        numeric_columns,
        source=SPEED_FILE,
    )
    speed["data_status"] = speed["data_status"].astype("string").str.strip()
    ranked = speed["data_status"].str.casefold().eq("ranked").fillna(False)
    counts = speed["dog_count"]
    if (counts.isna() | counts.lt(0) | counts.mod(1).ne(0) | (ranked & counts.eq(0))).any():
        raise DataValidationError(f"{SPEED_FILE} contains invalid dog_count values")
    mph = [c for c in numeric_columns if c.endswith("_mph")]
    if any(invalid[c] for c in mph) or speed[mph].le(0).any().any():
        raise DataValidationError(f"{SPEED_FILE} contains invalid mph speeds")
    if "min_speed_mph" in speed:
        _validate_ordered_range(
            speed, source=SPEED_FILE, minimum="min_speed_mph",
            midpoint="avg_speed_mph", maximum="max_speed_mph",
        )
    elif speed["avg_speed_mph"].gt(speed["max_speed_mph"]).any():
        raise DataValidationError(f"{SPEED_FILE} average exceeds maximum speed")
    return speed, {
        "source_rows": int(len(speed)),
        "invalid_numeric_values_by_column": invalid,
        "missing_numeric_values_by_column": missing,
    }


def _legacy_comparison(
    data_dir: Path,
    extended: pd.DataFrame,
) -> dict[str, int]:
    legacy_path = data_dir / LEGACY_FILE
    if not legacy_path.is_file():
        return {"source_rows": 0, "matched_breeds": 0, "breeds_with_range_differences": 0}
    legacy = _set_breed_column(_read_csv(legacy_path), LEGACY_FILE)
    _require_columns(
        legacy,
        ("breed", *LEGACY_COLUMN_MAP.keys()),
        LEGACY_FILE,
    )
    legacy = legacy.rename(columns=LEGACY_COLUMN_MAP)
    legacy, _, _ = _numeric_columns(
        legacy,
        tuple(LEGACY_COLUMN_MAP.values()),
        source=LEGACY_FILE,
    )
    comparison = legacy.merge(
        extended[["_breed_key", *MEASUREMENT_NUMERIC_COLUMNS]],
        on="_breed_key",
        how="inner",
        suffixes=("_legacy", "_extended"),
        validate="one_to_one",
    )
    differing_breeds = pd.Series(False, index=comparison.index)
    for column in (
        "length_min_cm",
        "length_max_cm",
        "height_min_cm",
        "height_max_cm",
        "weight_min_kg",
        "weight_max_kg",
    ):
        left = comparison[f"{column}_legacy"]
        right = comparison[f"{column}_extended"]
        both_present = left.notna() & right.notna()
        differing_breeds |= both_present & ((left - right).abs() > 0.01)
    return {
        "source_rows": int(len(legacy)),
        "matched_breeds": int(len(comparison)),
        "breeds_with_range_differences": int(differing_breeds.sum()),
    }


def build_refined_datasets(data_dir: Path | str) -> PreparedDatasets:
    """Build both refined datasets in memory and return aggregate quality counts."""
    data_dir = Path(data_dir)
    human, human_summary = _human_data(data_dir)
    profile, profile_summary = _profile_data(data_dir)
    measurements, measurement_summary = _measurement_data(data_dir)
    speed, speed_summary = _speed_data(data_dir)

    dog = speed.merge(
        profile.drop(columns=["profile_breed"]),
        on="_breed_key",
        how="left",
        indicator="_profile_merge",
        validate="one_to_one",
    )
    profile_match_count = int(dog["_profile_merge"].eq("both").sum())
    dog["has_profile_data"] = dog["_profile_merge"].eq("both")
    dog = dog.drop(columns="_profile_merge")

    measurements = measurements.rename(
        columns={
            "breed": "measurement_breed",
            "est_skeletal_muscle_pct": "estimated_skeletal_muscle_pct",
        }
    )
    dog = dog.merge(
        measurements.drop(columns=["measurement_breed"]),
        on="_breed_key",
        how="left",
        indicator="_measurement_merge",
        validate="one_to_one",
    )
    measurement_match_count = int(dog["_measurement_merge"].eq("both").sum())
    dog["has_body_measurements"] = dog["_measurement_merge"].eq("both")
    dog = dog.drop(columns="_measurement_merge")
    dog["custom_bmi_kg_m2"] = dog["weight_mid_kg"] / (
        (dog["height_max_cm"] / 100) * (dog["length_max_cm"] / 100)
    )
    dog["custom_bmi_kg_m2"] = dog["custom_bmi_kg_m2"].replace(
        (np.inf, -np.inf), np.nan
    )
    dog = dog.drop(columns="_breed_key")

    legacy_summary = _legacy_comparison(data_dir, measurements)
    eligible = ranked_speed_mask(speed)
    dog_summary = {
        "speed_source": speed_summary,
        "profile_source": profile_summary,
        "body_measurement_source": measurement_summary,
        "legacy_measurement_comparison": legacy_summary,
        "speed_breeds": int(len(speed)),
        "ranked_breeds_with_average_speed": int(eligible.sum()),
        "unranked_or_missing_average_speed": int((~eligible).sum()),
        "profile_matches": profile_match_count,
        "speed_breeds_without_profile": int(len(speed) - profile_match_count),
        "profile_breeds_without_speed": int(len(profile) - profile_match_count),
        "body_measurement_matches": measurement_match_count,
        "speed_breeds_without_body_measurements": int(len(speed) - measurement_match_count),
        "measurement_breeds_without_speed": int(len(measurements) - measurement_match_count),
        "rows_written": int(len(dog)),
    }
    return PreparedDatasets(
        human=human,
        dog=dog,
        summary={"human": human_summary, "dog": dog_summary},
    )


def write_refined_datasets(
    prepared: PreparedDatasets,
    output_dir: Path | str,
) -> None:
    """Write the two ID-free/one-row-per-breed refined CSVs and quality summary."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    prepared.human.to_csv(output_dir / "RefinedHumanDataset.csv", index=False)
    prepared.dog.to_csv(output_dir / "RefinedDogDataset.csv", index=False)
    with (output_dir / "PreparationSummary.json").open("w", encoding="utf-8") as file:
        json.dump(prepared.summary, file, indent=2, ensure_ascii=False)


def prepare_datasets(
    data_dir: Path | str,
    output_dir: Path | str,
) -> dict[str, Any]:
    """Prepare and write refined outputs, returning aggregate quality information."""
    prepared = build_refined_datasets(data_dir)
    write_refined_datasets(prepared, output_dir)
    return prepared.summary
