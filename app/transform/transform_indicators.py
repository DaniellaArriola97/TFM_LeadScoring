"""
Indicator transformation pipeline.

This module validates and cleans the consolidated country indicator dataset.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

import pandas as pd

from app.utils.constants import INDICATORS_CONSOLIDATED_FILE, PROCESSED_DIR

logger = logging.getLogger(__name__)


class IndicatorTransformPipeline:
    """Validate, type, deduplicate, and persist indicator records."""

    REQUIRED_COLUMNS = ["country_code", "country_name", "year", "gdp", "gdp_per_capita", "population"]

    def __init__(self) -> None:
        self.input_path = INDICATORS_CONSOLIDATED_FILE
        self.output_path = PROCESSED_DIR / "indicators_clean.csv"
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.df: pd.DataFrame = pd.DataFrame()
        self.metrics: Dict[str, Any] = {}

    def load(self) -> pd.DataFrame:
        self.df = pd.read_csv(self.input_path)
        self.df.columns = [column.strip().lower() for column in self.df.columns]
        logger.info("Loaded indicators with shape %s from %s", self.df.shape, self.input_path)
        return self.df

    def validate(self) -> None:
        missing = [column for column in self.REQUIRED_COLUMNS if column not in self.df.columns]
        if missing:
            raise ValueError(f"Missing required indicator columns: {missing}")

    def clean(self) -> None:
        self.df["country_code"] = self.df["country_code"].astype(str).str.strip().str.upper()
        self.df["country_name"] = self.df["country_name"].astype(str).str.strip()

        for column in ["year", "gdp", "gdp_per_capita", "population"]:
            self.df[column] = pd.to_numeric(self.df[column], errors="coerce")

        self.df["year"] = self.df["year"].astype("Int64")
        self.df = self.df.dropna(subset=["country_code", "country_name", "year"])

        initial_rows = len(self.df)
        self.df = self.df.drop_duplicates(subset=["country_code", "year"], keep="last").reset_index(drop=True)
        duplicates_removed = initial_rows - len(self.df)
        self.metrics["indicator_duplicates_removed"] = duplicates_removed
        logger.info("Removed %s duplicate indicator rows on (country_code, year)", duplicates_removed)

    def save(self) -> None:
        self.df.to_csv(self.output_path, index=False)
        logger.info("Saved cleaned indicators to %s", self.output_path)

    def run(self) -> tuple[pd.DataFrame, Dict[str, Any]]:
        self.load()
        self.validate()
        self.clean()
        self.save()

        self.metrics.update(
            {
                "rows": int(len(self.df)),
                "columns": int(len(self.df.columns)),
                "countries": int(self.df["country_code"].nunique()) if not self.df.empty else 0,
                "year_min": int(self.df["year"].min()) if not self.df.empty else None,
                "year_max": int(self.df["year"].max()) if not self.df.empty else None,
                "output_path": str(self.output_path),
                "column_names": self.df.columns.tolist(),
            }
        )
        logger.info(
            "Indicator transform complete | rows=%s columns=%s countries=%s years=%s-%s",
            self.metrics["rows"],
            self.metrics["columns"],
            self.metrics["countries"],
            self.metrics["year_min"],
            self.metrics["year_max"],
        )
        return self.df, self.metrics


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    IndicatorTransformPipeline().run()


if __name__ == "__main__":
    main()
