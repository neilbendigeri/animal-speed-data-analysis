"""Command-line entry point for creating refined datasets."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from animal_speed.data_pipeline import prepare_datasets


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Validate source CSVs and write refined human and dog datasets."
    )
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=PROJECT_ROOT / "data",
        help="Directory containing the raw CSV files (default: ./data)",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "data" / "refined",
        help="Directory for refined CSVs and PreparationSummary.json",
    )
    args = parser.parse_args()
    summary = prepare_datasets(args.data_dir, args.output_dir)
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
