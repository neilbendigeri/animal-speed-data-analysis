import pandas as pd
import pytest

from animal_speed.analysis import analyze_indicators


def test_numeric_indicators_use_rank_correlation_and_report_sample_size():
    values = list(range(1, 26))
    human = pd.DataFrame(
        {
            "speed_m_s": values,
            "bmi_source": values,
            "weight_kg": values,
            "height_cm": values[::-1],
            "age_years": [14] * 25,
            "jump_distance_cm": values,
            "gender": ["female"] * 12 + ["male"] * 13,
        }
    )
    dog = pd.DataFrame(
        {
            "data_status": ["ranked"] * 25,
            "avg_speed_mph": values,
            "custom_bmi_kg_m2": values[::-1],
            "profile_group": ["Hound Group"] * 25,
        }
    )

    summary = analyze_indicators(human, dog)

    bmi = next(
        row for row in summary["human"]["correlations"]
        if row["column"] == "bmi_source"
    )
    assert bmi["rho"] == pytest.approx(1.0)
    assert bmi["sample_size"] == 25
    assert "not evidence" in summary["human"]["strongest_summary"]
    assert summary["dog"]["categories"][0]["groups"][0]["sample_size"] == 25


def test_low_sample_correlations_are_not_ranked():
    human = pd.DataFrame(
        {
            "speed_m_s": [1.0, 2.0],
            "bmi_source": [10.0, 20.0],
        }
    )
    dog = pd.DataFrame(
        {
            "data_status": ["ranked", "ranked"],
            "avg_speed_mph": [10.0, 20.0],
        }
    )

    summary = analyze_indicators(human, dog)

    bmi = next(
        row for row in summary["human"]["correlations"]
        if row["column"] == "bmi_source"
    )
    assert bmi["rho"] is None
    assert bmi["sample_size"] == 2
    assert bmi["status"].startswith("Not ranked")
