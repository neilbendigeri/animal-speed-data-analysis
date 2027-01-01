"""Flask application for the speed study."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
from flask import Flask, Response, abort, render_template
from plotly.offline import get_plotlyjs

from animal_speed.analysis import analyze_indicators
from animal_speed.data_pipeline import build_refined_datasets, ranked_speed_mask


def _correlation_chart(rows: list[dict[str, Any]], title: str) -> str:
    ranked = [row for row in rows if row["rho"] is not None]
    figure = go.Figure()
    if ranked:
        labels = [row["label"] for row in ranked]
        values = [row["rho"] for row in ranked]
        samples = [row["sample_size"] for row in ranked]
        figure.add_trace(
            go.Bar(
                x=values,
                y=labels,
                orientation="h",
                text=[f"{value:+.2f}" for value in values],
                textposition="auto",
                customdata=samples,
                hovertemplate=(
                    "%{y}<br>Spearman rho: %{x:.2f}"
                    "<br>Paired observations: %{customdata}<extra></extra>"
                ),
                marker_color=[
                    "#176b5b" if value >= 0 else "#9a3e45" for value in values
                ],
            )
        )
        figure.update_yaxes(autorange="reversed")
    else:
        figure.add_annotation(
            text="Not enough paired data to calculate a ranked correlation yet.",
            showarrow=False,
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
        )
    figure.update_layout(
        title=title,
        xaxis_title="Spearman rank correlation (rho)",
        yaxis_title="",
        xaxis=dict(range=[-1, 1], zeroline=True, zerolinewidth=2),
        height=max(300, 58 * len(ranked) + 115),
        margin=dict(l=12, r=16, t=70, b=55),
        showlegend=False,
        template="plotly_white",
        font=dict(family="Arial, sans-serif", size=13, color="#18302a"),
    )
    return figure.to_html(
        full_html=False,
        include_plotlyjs=False,
        config={"responsive": True, "displayModeBar": False},
    )


def _strongest_row(rows: list[dict[str, Any]]) -> dict[str, Any] | None:
    return next((row for row in rows if row["rho"] is not None), None)


def _human_binned_chart(
    human: pd.DataFrame,
    rows: list[dict[str, Any]],
) -> tuple[str, str]:
    strongest = _strongest_row(rows)
    if strongest is None:
        title = "Binned student results"
        description = "There are not enough paired observations to show a trend."
        points = pd.DataFrame()
    else:
        title = f"Grouped student results for {strongest['label']}"
        description = (
            f"Each point is a bin median for {strongest['label']}; "
            "each bin contains at least 20 students. Individual student values "
            "are not plotted."
        )
        pairs = human[[strongest["column"], "speed_m_s"]].apply(
            pd.to_numeric, errors="coerce"
        ).dropna()
        bin_count = min(10, len(pairs) // 20)
        if bin_count < 2:
            points = pd.DataFrame()
        else:
            pairs["_bin"] = pd.qcut(
                pairs[strongest["column"]],
                q=bin_count,
                duplicates="drop",
            )
            points = (
                pairs.groupby("_bin", observed=True)
                .agg(
                    predictor_median=(strongest["column"], "median"),
                    speed_median=("speed_m_s", "median"),
                    sample_size=("speed_m_s", "count"),
                )
                .reset_index(drop=True)
            )
            points = points.loc[points["sample_size"].ge(20)]

    figure = go.Figure()
    if points.empty:
        figure.add_annotation(
            text="Not enough data for a privacy-preserving binned chart.",
            showarrow=False,
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
        )
        x_title = "Characteristic"
    else:
        figure.add_trace(
            go.Scatter(
                x=points["predictor_median"],
                y=points["speed_median"],
                mode="lines+markers",
                customdata=points["sample_size"],
                hovertemplate=(
                    "Median characteristic: %{x:.2f}"
                    "<br>Median speed: %{y:.2f} m/s"
                    "<br>Students in bin: %{customdata}<extra></extra>"
                ),
                marker=dict(size=10, color="#176b5b"),
                line=dict(color="#176b5b"),
            )
        )
        x_title = strongest["label"]
    figure.update_layout(
        title=title,
        xaxis_title=x_title,
        yaxis_title="Median running speed (m/s)",
        height=360,
        margin=dict(l=12, r=16, t=70, b=55),
        showlegend=False,
        template="plotly_white",
        font=dict(family="Arial, sans-serif", size=13, color="#18302a"),
    )
    chart = figure.to_html(
        full_html=False,
        include_plotlyjs=False,
        config={"responsive": True, "displayModeBar": False},
    )
    return chart, description


def _dog_scatter_chart(
    dog: pd.DataFrame,
    rows: list[dict[str, Any]],
) -> tuple[str, str]:
    strongest = _strongest_row(rows)
    figure = go.Figure()
    if strongest is None:
        description = "There are not enough complete breed measurements for a scatter plot."
        figure.add_annotation(
            text=description,
            showarrow=False,
            x=0.5,
            y=0.5,
            xref="paper",
            yref="paper",
        )
        x_title = "Characteristic"
        title = "Breed-level measurements and speed"
    else:
        pairs = dog.loc[
            ranked_speed_mask(dog),
            ["breed", strongest["column"], "avg_speed_mph"],
        ].copy()
        pairs[strongest["column"]] = pd.to_numeric(
            pairs[strongest["column"]], errors="coerce"
        )
        pairs["avg_speed_mph"] = pd.to_numeric(
            pairs["avg_speed_mph"], errors="coerce"
        )
        pairs = pairs.dropna()
        figure.add_trace(
            go.Scatter(
                x=pairs[strongest["column"]],
                y=pairs["avg_speed_mph"],
                mode="markers",
                text=pairs["breed"],
                hovertemplate=(
                    "Breed: %{text}<br>"
                    f"{strongest['label']}: %{{x:.2f}}"
                    "<br>Average speed: %{y:.2f} mph<extra></extra>"
                ),
                marker=dict(size=9, color="#176b5b", opacity=0.78),
            )
        )
        description = (
            f"Each point represents one dog breed with a ranked average speed "
            f"and a recorded {strongest['label'].lower()} (n={len(pairs)} breeds)."
        )
        x_title = strongest["label"]
        title = f"Breed-level speed and {strongest['label'].lower()}"
    figure.update_layout(
        title=title,
        xaxis_title=x_title,
        yaxis_title="Average lifetime speed (mph)",
        height=380,
        margin=dict(l=12, r=16, t=70, b=55),
        showlegend=False,
        template="plotly_white",
        font=dict(family="Arial, sans-serif", size=13, color="#18302a"),
    )
    chart = figure.to_html(
        full_html=False,
        include_plotlyjs=False,
        config={"responsive": True, "displayModeBar": False},
    )
    return chart, description


def create_app(data_dir: Path | str | None = None) -> Flask:
    """Create the website and load only aggregate summaries into its pages."""
    app = Flask(__name__)
    if data_dir is None:
        data_dir = Path(__file__).resolve().parents[2] / "data"

    prepared = build_refined_datasets(data_dir)
    indicators = analyze_indicators(prepared.human, prepared.dog)
    app.config["DATA_QUALITY_SUMMARY"] = prepared.summary

    human_chart = _correlation_chart(
        indicators["human"]["correlations"],
        "Student characteristics and running speed",
    )
    dog_chart = _correlation_chart(
        indicators["dog"]["correlations"],
        "Dog breed characteristics and average lifetime speed",
    )
    human_binned_chart, human_binned_description = _human_binned_chart(
        prepared.human,
        indicators["human"]["correlations"],
    )
    dog_scatter_chart, dog_scatter_description = _dog_scatter_chart(
        prepared.dog,
        indicators["dog"]["correlations"],
    )

    index = next(row for row in indicators["dog"]["correlations"]
                 if row["column"] == "custom_bmi_kg_m2")
    index_chart, index_caption = _dog_scatter_chart(prepared.dog, [index])
    ranked = prepared.dog.loc[ranked_speed_mask(prepared.dog)]
    leaders = ranked.nlargest(1, "avg_speed_mph", keep="all")[
        ["breed", "avg_speed_mph", "custom_bmi_kg_m2"]
    ].copy()
    leaders["custom_bmi_kg_m2"] = leaders["custom_bmi_kg_m2"].astype(object).where(
        leaders["custom_bmi_kg_m2"].notna(), None
    )
    values = ranked["custom_bmi_kg_m2"].dropna()
    pages = [
        ("/", "Overview"), ("/datasets", "Datasets"), ("/indicators", "Speed indicators"),
        ("/hypotheses/1", "Body index"), ("/hypotheses/2", "Build & legs"),
        ("/hypotheses/3", "Muscle"),
    ]
    app.jinja_env.globals.update(pages=pages, quality=prepared.summary)

    @app.get("/plotly.js")
    def plotly_script():
        return Response(get_plotlyjs(), mimetype="application/javascript")

    @app.get("/datasets")
    def datasets():
        return render_template("datasets.html")

    @app.get("/hypotheses/<int:number>")
    def hypothesis(number):
        if number not in (1, 2, 3):
            abort(404)
        return render_template(
            "hypothesis.html", number=number, index=index,
            chart=index_chart, caption=index_caption,
            leaders=leaders.to_dict("records"),
            lowest=values.min() if len(values) else None,
        )

    @app.get("/")
    def home():
        return render_template("overview.html", indicators=indicators)

    @app.get("/indicators")
    def indicators_page():
        return render_template(
            "indicators.html",
            indicators=indicators,
            human_chart=human_chart,
            dog_chart=dog_chart,
            human_binned_chart=human_binned_chart,
            human_binned_description=human_binned_description,
            dog_scatter_chart=dog_scatter_chart,
            dog_scatter_description=dog_scatter_description,
        )

    return app
