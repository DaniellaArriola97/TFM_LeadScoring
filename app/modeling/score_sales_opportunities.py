"""
Score sales opportunities using explainable business-oriented rules.

This module is intentionally heuristic and transparent. It is suitable for the
TFM stage where the goal is to translate analytical signals into a commercial
priority layer before a fully supervised target becomes available.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

import numpy as np
import pandas as pd

from app.utils.constants import SALES_FEATURES_FILE

logger = logging.getLogger(__name__)


class SalesOpportunityScorer:
    """Apply an interpretable scoring logic to sales features."""

    def __init__(self) -> None:
        self.input_path = SALES_FEATURES_FILE
        self.df: pd.DataFrame = pd.DataFrame()
        self.metrics: Dict[str, Any] = {}

    def load(self) -> None:
        self.df = pd.read_csv(self.input_path)
        logger.info("Loaded sales features %s", self.df.shape)

    @staticmethod
    def _safe_numeric(series: pd.Series) -> pd.Series:
        return pd.to_numeric(series, errors="coerce").fillna(0.0)

    def score(self) -> pd.DataFrame:
        """Build a transparent commercial score with weighted components."""
        df = self.df.copy()

        df["score_status"] = np.where(
            df["project_status_display"].eq("Active"),
            1.0,
            np.where(df["project_status_display"].eq("Pipeline"), 0.85, 0.2),
        )

        df["score_country_priority"] = self._safe_numeric(df["strategic_country_flag"])
        df["score_recent_project"] = self._safe_numeric(df["recent_project_flag"])
        df["score_recent_update"] = self._safe_numeric(df["recent_update_flag"])
        df["score_budget"] = self._safe_numeric(df.get("log_total_amount_norm", pd.Series(0.0, index=df.index)))
        df["score_country_history"] = self._safe_numeric(
            df.get("historical_country_project_volume_norm", pd.Series(0.0, index=df.index))
        )
        df["score_sector_history"] = self._safe_numeric(
            df.get("historical_sector_project_volume_norm", pd.Series(0.0, index=df.index))
        )
        df["score_country_avg_budget"] = self._safe_numeric(
            df.get("historical_country_avg_budget_norm", pd.Series(0.0, index=df.index))
        )
        df["score_sector_avg_budget"] = self._safe_numeric(
            df.get("historical_sector_avg_budget_norm", pd.Series(0.0, index=df.index))
        )
        df["score_selection_strength"] = self._safe_numeric(
            df.get("recent_selection_rule_count_norm", pd.Series(0.0, index=df.index))
        )
        df["score_macro_context"] = self._safe_numeric(df.get("has_macro_context_flag", pd.Series(0.0, index=df.index)))

        weights = {
            "score_status": 0.22,
            "score_country_priority": 0.10,
            "score_recent_project": 0.10,
            "score_recent_update": 0.08,
            "score_budget": 0.12,
            "score_country_history": 0.10,
            "score_sector_history": 0.08,
            "score_country_avg_budget": 0.08,
            "score_sector_avg_budget": 0.06,
            "score_selection_strength": 0.04,
            "score_macro_context": 0.02,
        }

        weighted_sum = sum(df[column] * weight for column, weight in weights.items())
        df["commercial_score"] = (weighted_sum * 100).round(2)

        df["commercial_priority"] = pd.cut(
            df["commercial_score"],
            bins=[-np.inf, 40, 70, np.inf],
            labels=["low", "medium", "high"],
        ).astype(str)

        score_columns = list(weights.keys())
        df["commercial_score_reason"] = (
            "status="
            + df["score_status"].round(2).astype(str)
            + "|recent="
            + (df["score_recent_project"] + df["score_recent_update"]).round(2).astype(str)
            + "|budget="
            + df["score_budget"].round(2).astype(str)
            + "|country="
            + (df["score_country_priority"] + df["score_country_history"]).round(2).astype(str)
            + "|sector="
            + (df["score_sector_history"] + df["score_sector_avg_budget"]).round(2).astype(str)
        )

        ordered_columns = [column for column in df.columns if column not in score_columns] + score_columns
        self.df = df[ordered_columns]
        return self.df

    def summarize(self) -> Dict[str, Any]:
        self.metrics = {
            "rows": int(len(self.df)),
            "priority_counts": self.df["commercial_priority"].value_counts(dropna=False).to_dict()
            if not self.df.empty
            else {},
        }
        logger.info("Commercial scoring complete | rows=%s priorities=%s", self.metrics["rows"], self.metrics["priority_counts"])
        return self.metrics

    def run(self) -> tuple[pd.DataFrame, Dict[str, Any]]:
        self.load()
        self.score()
        return self.df, self.summarize()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    SalesOpportunityScorer().run()


if __name__ == "__main__":
    main()
