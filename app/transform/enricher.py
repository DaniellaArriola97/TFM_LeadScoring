"""
Legacy compatibility wrapper for analytics dataset construction.

Canonical transform path:
- app.transform.build_analytics_dataset.AnalyticsDatasetBuilder
"""

from __future__ import annotations

import logging
from typing import Any, Dict

import pandas as pd

from app.transform.build_analytics_dataset import AnalyticsDatasetBuilder

logger = logging.getLogger(__name__)


class DataEnricher:
    """Backward-compatible adapter to the canonical analytics dataset builder."""

    def __init__(self) -> None:
        self.builder = AnalyticsDatasetBuilder()
        self.projects_df: pd.DataFrame | None = None
        self.indicators_df: pd.DataFrame | None = None
        self.merged_df: pd.DataFrame | None = None
        self.metrics: Dict[str, Any] = {}

    def run(self) -> pd.DataFrame:
        """Build the canonical analytics dataset."""
        logger.warning(
            "DataEnricher is legacy. Prefer app.transform.build_analytics_dataset.AnalyticsDatasetBuilder."
        )
        df, metrics = self.builder.run()
        self.projects_df = self.builder.projects_df
        self.indicators_df = self.builder.indicators_df
        self.merged_df = df
        self.metrics = metrics
        return df


def main() -> pd.DataFrame:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    return DataEnricher().run()


if __name__ == "__main__":
    main()
