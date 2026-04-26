"""
Legacy compatibility wrapper for indicator transformation.

Canonical transform path:
- app.transform.transform_indicators.IndicatorTransformPipeline
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from app.transform.transform_indicators import IndicatorTransformPipeline

logger = logging.getLogger(__name__)


class IndicatorTransformer:
    """Backward-compatible adapter to the canonical indicator transform pipeline."""

    def __init__(self) -> None:
        self.pipeline = IndicatorTransformPipeline()
        self.raw_path = self.pipeline.input_path
        self.processed_path = Path("data/processed")
        self.processed_path.mkdir(parents=True, exist_ok=True)
        self.df: pd.DataFrame = pd.DataFrame()
        self.metrics: Dict[str, Any] = {}

    def run(self) -> pd.DataFrame:
        """Run the canonical indicator transform and mirror the legacy output."""
        logger.warning(
            "IndicatorTransformer is legacy. Prefer app.transform.transform_indicators.IndicatorTransformPipeline."
        )
        self.df, self.metrics = self.pipeline.run()

        legacy_output = self.processed_path / "indicators_transformed.csv"
        self.df.to_csv(legacy_output, index=False)
        logger.info("Legacy compatibility output written to %s", legacy_output)
        return self.df


def main() -> pd.DataFrame:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    return IndicatorTransformer().run()


if __name__ == "__main__":
    main()
