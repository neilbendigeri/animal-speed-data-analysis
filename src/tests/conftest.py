import csv

import pytest


@pytest.fixture
def source_dir(tmp_path):
    def write_csv(name, headers, rows, delimiter=","):
        with (tmp_path / name).open("w", encoding="utf-8", newline="") as file:
            writer = csv.writer(file, delimiter=delimiter)
            writer.writerow(headers)
            writer.writerows(rows)

    write_csv(
        "DATA_STUDENTS.csv",
        [
            "ID",
            "Age_Y",
            "Gender",
            "Weight_Kg",
            "Height_cm",
            "BMI",
            "Speed_m/s",
            "Jump _distance_cm",
        ],
        [
            ["STUDENT-SECRET-1", "14", "female", "50", "160", "19.5", "4.5", "200"],
            ["STUDENT-SECRET-2", "15", "male", "bad", "170", "21", "5.0", "220"],
            ["STUDENT-SECRET-3", "14", "female", "52", "162", "19.8", "bad", "205"],
        ],
        delimiter=";",
    )

    profile_headers = [
        "",
        "description",
        "temperament",
        "group",
        "min_height",
        "max_height",
        "min_weight",
        "max_weight",
        "grooming_frequency_value",
        "grooming_frequency_category",
        "shedding_value",
        "shedding_category",
        "energy_level_value",
        "energy_level_category",
        "trainability_value",
        "trainability_category",
        "demeanor_value",
        "demeanor_category",
    ]
    write_csv(
        "akc-data-latest.csv",
        profile_headers,
        [
            ["Alpha", "", "", "Hound Group", 40, 50, 10, 20, 0.4, "Weekly", 0.5, "Seasonal", 0.8, "Energetic", 0.6, "Trainable", 0.7, "Friendly"],
            ["Beta", "", "", "Toy Group", 20, 30, 2, 4, 0.2, "Daily", 0.3, "Low", 0.4, "Moderate", 0.5, "Trainable", 0.6, "Outgoing"],
        ],
    )
    write_csv(
        "AKC_FastCAT_Breed_Speeds_Lifetime_2026-12-28.csv",
        ["breed", "dog_count", "avg_speed_mph", "max_speed_mph", "data_status"],
        [["Alpha", 10, 25, 30, "ranked"], ["Beta", 8, 20, 24, "ranked"]],
    )
    measurement_headers = [
        "breed",
        "length_min_cm",
        "length_mid_cm",
        "length_max_cm",
        "height_min_cm",
        "height_mid_cm",
        "height_max_cm",
        "weight_min_kg",
        "weight_mid_kg",
        "weight_max_kg",
        "length_to_height_ratio",
        "est_skeletal_muscle_pct",
        "fast_cat_mph",
    ]
    write_csv(
        "akc_dog_breeds_dataset-v2.csv",
        measurement_headers,
        [
            ["Alpha", 100, 150, 200, 80, 90, 100, 10, 20, 30, 1.5, 40, ""],
            ["Beta", 50, 75, 100, 40, 50, 60, 2, 3, 4, 1.25, 35, ""],
        ],
    )
    write_csv(
        "dog_data.csv",
        [
            "breed",
            "length_min",
            "length_max",
            "height_min",
            "height_max",
            "weight_min",
            "weight_max",
        ],
        [
            ["Alpha", 100, 200, 80, 100, 10, 30],
            ["Beta", 50, 100, 40, 60, 2, 4],
        ],
    )
    return tmp_path
