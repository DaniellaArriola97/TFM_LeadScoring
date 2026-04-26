"""
Build the final commercial table for World Bank sales opportunities.

This module materializes the business-facing output of the TFM:
`sales_opportunities_worldbank.csv`.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

import pandas as pd

from app.modeling.score_sales_opportunities import SalesOpportunityScorer
from app.utils.constants import SALES_OPPORTUNITIES_FILE

logger = logging.getLogger(__name__)


class SalesOpportunitiesTableBuilder:
    """Persist the final sales-opportunity table for downstream business use."""

    def __init__(self) -> None:
        self.output_path = SALES_OPPORTUNITIES_FILE
        self.df: pd.DataFrame = pd.DataFrame()
        self.metrics: Dict[str, Any] = {}

    def build(self) -> pd.DataFrame:
        """Create the final commercial table from the scoring output."""
        scored_df, _ = SalesOpportunityScorer().run()
        final_columns = [
            "project_id",
            "project_name",
            "country_code",
            "country_name",
            "sector1_name",
            "project_status_display",
            "approval_year",
            "updated_year",
            "total_amount",
            "total_commitment_amount",
            "historical_country_project_volume",
            "historical_country_avg_budget",
            "historical_sector_project_volume",
            "historical_sector_avg_budget",
            "strategic_country_flag",
            "active_pipeline_flag",
            "recent_project_flag",
            "recent_update_flag",
            "recent_selection_reason",
            "commercial_score",
            "commercial_priority",
            "commercial_score_reason",
            "url",
        ]
        available_columns = [column for column in final_columns if column in scored_df.columns]
        self.df = scored_df[available_columns].sort_values(
            by=["commercial_score", "updated_year", "approval_year"],
            ascending=[False, False, False],
            na_position="last",
        ).reset_index(drop=True)
        return self.df

    def save(self) -> None:
        self.df.to_csv(self.output_path, index=False)
        logger.info("Saved final sales opportunities table to %s", self.output_path)

    def summarize(self) -> Dict[str, Any]:
        self.metrics = {
            "rows": int(len(self.df)),
            "columns": int(len(self.df.columns)),
            "high_priority": int(self.df["commercial_priority"].eq("high").sum()) if not self.df.empty else 0,
            "medium_priority": int(self.df["commercial_priority"].eq("medium").sum()) if not self.df.empty else 0,
            "low_priority": int(self.df["commercial_priority"].eq("low").sum()) if not self.df.empty else 0,
            "output_path": str(self.output_path),
        }
        logger.info(
            "Sales opportunities table complete | rows=%s high=%s medium=%s low=%s",
            self.metrics["rows"],
            self.metrics["high_priority"],
            self.metrics["medium_priority"],
            self.metrics["low_priority"],
        )
        return self.metrics

    def run(self) -> tuple[pd.DataFrame, Dict[str, Any]]:
        self.build()
        self.save()
        return self.df, self.summarize()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    SalesOpportunitiesTableBuilder().run()


if __name__ == "__main__":
    main()
