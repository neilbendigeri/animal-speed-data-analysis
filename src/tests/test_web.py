import pandas as pd

from animal_speed.web import _human_binned_chart, create_app


def test_human_binned_chart_does_not_render_individual_ids():
    human = pd.DataFrame(
        {
            "bmi_source": range(100),
            "speed_m_s": range(100),
            "ID": [f"STUDENT-SECRET-{index}" for index in range(100)],
        }
    )
    correlations = [
        {"column": "bmi_source", "label": "BMI", "rho": 1.0, "sample_size": 100}
    ]

    chart, description = _human_binned_chart(human, correlations)

    assert "STUDENT-SECRET" not in chart
    assert "at least 20 students" in description


def test_indicators_page_shows_aggregates_not_student_records(source_dir):
    app = create_app(source_dir)
    app.testing = True
    response = app.test_client().get("/indicators")
    page = response.get_data(as_text=True)

    assert response.status_code == 200
    assert "Which characteristics are most closely associated with speed?" in page
    assert "Student IDs and individual records are not shown" in page
    assert "STUDENT-SECRET" not in page


def test_all_pages_link_to_each_other(source_dir):
    client = create_app(source_dir).test_client()
    datasets = client.get("/datasets").text
    paths = ["/", "/datasets", "/indicators", "/hypotheses/1", "/hypotheses/2", "/hypotheses/3"]
    for path in paths:
        response = client.get(path)
        assert response.status_code == 200
        assert "STUDENT-SECRET" not in response.text
        assert response.text.count('aria-current="page"') == 1
        for destination in paths:
            assert f'href="{destination}"' in response.text
        for source in ("students", "speeds", "profiles", "measurements"):
            assert f'href="/datasets#{source}"' in response.text
            assert f'id="{source}"' in datasets
        if path.startswith("/hypotheses"):
            steps = ["Question", "Background and variables", "Hypothesis", "Method",
                     "Results", "Interpretation", "Conclusion and limitations"]
            positions = [response.text.index(f"<h2>{step}</h2>") for step in steps]
            assert positions == sorted(positions)
    assert client.get("/hypotheses/4").status_code == 404
    assert "fewer than 20" in client.get("/hypotheses/1").text
    assert "not testable" in client.get("/hypotheses/3").text


def test_datasets_credit_sources_and_explain_limits(source_dir):
    page = create_app(source_dir).test_client().get("/datasets").text
    for url in (
        "https://data.mendeley.com/datasets/j3htgdk4pn/4",
        "https://creativecommons.org/licenses/by/4.0/",
        "https://github.com/tmfilho/akcdata",
        "https://www.akc.org/dog-breeds/",
        "https://www.apps.akc.org/apps/fastcat_ranking/",
        "https://github.com/PizzaMyHeart/doggo-dimensions/blob/main/data.csv",
        "https://www.dimensions.com/collection/dogs-dog-breeds",
    ):
        assert f'href="{url}"' in page
    assert "Karim Midoul" in page
    assert "Telmo Silva Filho" in page
    assert "three fastest runs" in page
    assert "breed summary" in page
    assert "muscle estimates for any breed" in page


def test_joint_leaders_include_missing_measurements(source_dir):
    with next(source_dir.glob("*Lifetime*.csv")).open("a") as file:
        file.write("Gamma,5,25,28,ranked\nDelta,3,28,29,unranked\n")
    page = create_app(source_dir).test_client().get("/hypotheses/2").text
    assert "Alpha averaged 25.00" in page
    assert "Gamma averaged 25.00" in page
    assert "index is missing" in page
    assert "Delta averaged" not in page
    assert "not testable" in page
