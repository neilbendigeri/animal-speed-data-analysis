import csv

import pandas as pd
import pytest

from animal_speed.data_pipeline import (
    DataValidationError,
    build_refined_datasets,
    normalize_breed,
    write_refined_datasets,
)


def test_human_parser_drops_ids_and_reports_invalid_values(source_dir):
    prepared = build_refined_datasets(source_dir)

    assert len(prepared.human) == 2
    assert "ID" not in prepared.human.columns
    assert prepared.summary["human"]["excluded_missing_or_invalid_speed"] == 1
    assert prepared.summary["human"]["invalid_numeric_values_by_column"]["weight_kg"] == 1
    assert prepared.summary["human"]["invalid_numeric_values_by_column"]["speed_m_s"] == 1


def test_dog_breed_join_and_metric_use_metres(source_dir):
    prepared = build_refined_datasets(source_dir)

    alpha = prepared.dog.loc[prepared.dog["breed"].eq("Alpha")].iloc[0]
    assert len(prepared.dog) == 2
    assert alpha["has_profile_data"]
    assert alpha["has_body_measurements"]
    assert alpha["weight_mid_kg"] == 20
    assert alpha["custom_bmi_kg_m2"] == pytest.approx(10.0)
    assert prepared.summary["dog"]["profile_matches"] == 2
    assert prepared.summary["dog"]["body_measurement_matches"] == 2
    assert prepared.summary["dog"]["legacy_measurement_comparison"][
        "breeds_with_range_differences"
    ] == 0


def test_output_files_have_required_names_and_no_student_ids(source_dir, tmp_path):
    prepared = build_refined_datasets(source_dir)
    write_refined_datasets(prepared, tmp_path / "refined")

    with (tmp_path / "refined" / "RefinedHumanDataset.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        headers = next(csv.reader(file))
    assert "ID" not in headers
    assert (tmp_path / "refined" / "RefinedDogDataset.csv").is_file()
    assert (tmp_path / "refined" / "PreparationSummary.json").is_file()


def test_normalized_duplicate_breeds_fail_validation(source_dir):
    speed_path = source_dir / "AKC_FastCAT_Breed_Speeds_Lifetime_2026-12-28.csv"
    with speed_path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    rows.append([" alpha ", 1, 21, 22, "ranked"])
    with speed_path.open("w", encoding="utf-8", newline="") as file:
        csv.writer(file).writerows(rows)

    with pytest.raises(DataValidationError, match="duplicate normalized breed"):
        build_refined_datasets(source_dir)


def test_unmatched_and_unranked_dog_breeds_are_reported(source_dir):
    speed_path = source_dir / "AKC_FastCAT_Breed_Speeds_Lifetime_2026-12-28.csv"
    with speed_path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    rows.append(["Gamma", 0, "", "", "no_qualifying_records"])
    with speed_path.open("w", encoding="utf-8", newline="") as file:
        csv.writer(file).writerows(rows)

    prepared = build_refined_datasets(source_dir)

    assert prepared.summary["dog"]["speed_breeds_without_profile"] == 1
    assert prepared.summary["dog"]["speed_breeds_without_body_measurements"] == 1
    assert prepared.summary["dog"]["unranked_or_missing_average_speed"] == 1
    assert len(prepared.dog) == 3


def test_invalid_measurement_range_fails_validation(source_dir):
    measurement_path = source_dir / "akc_dog_breeds_dataset-v2.csv"
    with measurement_path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    rows[1][3] = "90"
    with measurement_path.open("w", encoding="utf-8", newline="") as file:
        csv.writer(file).writerows(rows)

    with pytest.raises(DataValidationError, match="invalid length_min_cm/length_max_cm"):
        build_refined_datasets(source_dir)


def test_zero_profile_weight_range_is_reported_as_missing(source_dir):
    profile_path = source_dir / "akc-data-latest.csv"
    with profile_path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.reader(file))
    rows[1][6] = "0"
    rows[1][7] = "0"
    with profile_path.open("w", encoding="utf-8", newline="") as file:
        csv.writer(file).writerows(rows)

    prepared = build_refined_datasets(source_dir)

    assert prepared.summary["dog"]["profile_source"][
        "zero_encoded_missing_weight_ranges"
    ] == 1
    alpha = prepared.dog.loc[prepared.dog["breed"].eq("Alpha")].iloc[0]
    assert pd.isna(alpha["profile_weight_mid_kg"])


def test_breed_normalization_is_case_and_punctuation_insensitive():
    assert normalize_breed("  St. Bernard ") == normalize_breed("st bernard")


@pytest.mark.parametrize("count,average", [(-1, 20), (1.5, 20), (0, 20), (1, -1), (1, 31)])
def test_invalid_ranked_speed_records_fail(source_dir, count, average):
    path = next(source_dir.glob("*Lifetime*.csv"))
    with path.open("a", encoding="utf8") as file:
        file.write(f"Gamma,{count},{average},30,ranked\n")
    with pytest.raises(DataValidationError, match="FastCAT"):
        build_refined_datasets(source_dir)


def test_missing_and_padded_status_counts(source_dir):
    path = next(source_dir.glob("*Lifetime*.csv"))
    with path.open("a", encoding="utf8") as file:
        file.write("Gamma,2,20,30,\nDelta,2,21,30, Ranked \nEpsilon,2,,30,ranked\n")
    summary = build_refined_datasets(source_dir).summary["dog"]
    assert summary["ranked_breeds_with_average_speed"] == 3
    assert summary["unranked_or_missing_average_speed"] == 2


def test_extra_student_fields_stay_private(source_dir):
    path = source_dir / "DATA_STUDENTS.csv"
    frame = pd.read_csv(path, sep=";")
    frame["Name"] = "Private"
    frame.to_csv(path, sep=";", index=False)
    assert "Name" not in build_refined_datasets(source_dir).human


def test_partial_profile_range_still_checks_positive_values(source_dir):
    path = source_dir / "akc-data-latest.csv"
    path.write_text(path.read_text().replace("40,50,", ",-5,"))
    with pytest.raises(DataValidationError, match="min_height"):
        build_refined_datasets(source_dir)
