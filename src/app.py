"""Run the Flask speed-indicators website."""

from pathlib import Path

from animal_speed.web import create_app


PROJECT_ROOT = Path(__file__).resolve().parents[1]
app = create_app(PROJECT_ROOT / "data")


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
