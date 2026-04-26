"""
Build sales-oriented features from the historical and recent project layers.

Goal:
- learn structural attractiveness from the historical analytics dataset
- project that information onto the recent projects layer
- generate a compact feature table ready for commercial scoring
"""

from __future__ import annotations

import logging
from typing import Any, Dict

import numpy as np
import pandas as pd

from app.utils.constants import PRIORITY_COUNTRIES, PROJECTS_ANALYTICS_FILE, RECENT_PROJECTS_FILE, SALES_FEATURES_FILE

logger = logging.getLogger(__name__)


class SalesFeatureBuilder:
    """Construct a sales-feature layer from historical and recent project data."""

    def __init__(self) -> None:
        self.analytics_path = PROJECTS_ANALYTICS_FILE
        self.recent_path = RECENT_PROJECTS_FILE
        self.output_path = SALES_FEATURES_FILE
        self.analytics_df: pd.DataFrame = pd.DataFrame()
        self.recent_df: pd.DataFrame = pd.DataFrame()
        self.features_df: pd.DataFrame = pd.DataFrame()
        self.metrics: Dict[str, Any] = {}

    def load(self) -> None:
        self.analytics_df = pd.read_csv(self.analytics_path)
        self.recent_df = pd.read_csv(self.recent_path)
        logger.info(
            "Loaded analytics %s and recent %s",
            self.analytics_df.shape,
            self.recent_df.shape,
        )

    @staticmethod
    def _normalize_numeric(series: pd.Series) -> pd.Series:
        """Min-max normalize safely, preserving missing values."""
        numeric = pd.to_numeric(series, errors="coerce")
        if numeric.dropna().empty:
            return pd.Series(np.nan, index=series.index)
        min_value = numeric.min()
        max_value = numeric.max()
        if pd.isna(min_value) or pd.isna(max_value) or min_value == max_value:
            return pd.Series(0.0, index=series.index)
        return (numeric - min_value) / (max_value - min_value)

    def build_historical_aggregates(self) -> pd.DataFrame:
        """Aggregate historical patterns by country and sector."""
        history = self.analytics_df.copy()

        country_agg = (
            history.groupby("country_code", dropna=False)
            .agg(
                historical_country_project_volume=("project_id", "count"),
                historical_country_avg_budget=("total_amount", "mean"),
                historical_country_median_budget=("total_amount", "median"),
                historical_country_active_share=("project_status_display", lambda s: s.astype(str).isin(["Active", "Pipeline"]).mean()),
            )
            .reset_index()
        )

        sector_agg = (
            history.groupby("sector1_name", dropna=False)
            .agg(
                historical_sector_project_volume=("project_id", "count"),
                historical_sector_avg_budget=("total_amount", "mean"),
                historical_sector_median_budget=("total_amount", "median"),
            )
            .reset_index()
        )

        return country_agg.merge(sector_agg, on=None, how="cross")  # placeholder not used directly

    def build(self) -> pd.DataFrame:
        """Create the sales-feature dataset."""
        history = self.analytics_df.copy()
        recent = self.recent_df.copy()

        if recent.empty:
            self.features_df = recent
            return self.features_df

        country_features = (
            history.groupby("country_code", dropna=False)
            .agg(
                historical_country_project_volume=("project_id", "count"),
                historical_country_avg_budget=("total_amount", "mean"),
                historical_country_median_budget=("total_amount", "median"),
                historical_country_max_budget=("total_amount", "max"),
            )
            .reset_index()
        )

        sector_features = (
            history.groupby("sector1_name", dropna=False)
            .agg(
                historical_sector_project_volume=("project_id", "count"),
                historical_sector_avg_budget=("total_amount", "mean"),
                historical_sector_median_budget=("total_amount", "median"),
            )
            .reset_index()
        )

        status_features = (
            history.groupby("project_status_display", dropna=False)
            .agg(
                historical_status_avg_budget=("total_amount", "mean"),
                historical_status_project_volume=("project_id", "count"),
            )
            .reset_index()
        )

        features = recent.merge(country_features, on="country_code", how="left")
        features = features.merge(sector_features, on="sector1_name", how="left")
        features = features.merge(status_features, on="project_status_display", how="left")

        current_year = pd.Timestamp.now(tz="UTC").year
        features["strategic_country_flag"] = features["country_code"].isin(PRIORITY_COUNTRIES).astype(int)
        features["active_pipeline_flag"] = features["project_status_display"].isin(["Active", "Pipeline"]).astype(int)
        features["recent_project_flag"] = pd.to_numeric(features["approval_year"], errors="coerce").ge(
            current_year - 2
        ).fillna(False).astype(int)
        features["recent_update_flag"] = pd.to_numeric(features["updated_year"], errors="coerce").ge(
            current_year - 2
        ).fillna(False).astype(int)
        features["has_budget_flag"] = pd.to_numeric(features["total_amount"], errors="coerce").fillna(0).gt(0).astype(int)
        features["has_macro_context_flag"] = (
            features["country_code"].isin(history.loc[history["gdp"].notna(), "country_code"].unique())
        ).astype(int)
        features["recent_selection_rule_count"] = (
            features["recent_selection_reason"].fillna("").astype(str).str.split("|").map(lambda parts: len([p for p in parts if p]))
        )

        numeric_cols_to_normalize = [
            "total_amount",
            "historical_country_project_volume",
            "historical_country_avg_budget",
            "historical_sector_project_volume",
            "historical_sector_avg_budget",
            "historical_status_avg_budget",
            "recent_selection_rule_count",
        ]
        for column in numeric_cols_to_normalize:
            if column in features.columns:
                features[f"{column}_norm"] = self._normalize_numeric(features[column])

        features["log_total_amount"] = np.log1p(pd.to_numeric(features["total_amount"], errors="coerce").clip(lower=0))
        features["log_total_amount_norm"] = self._normalize_numeric(features["log_total_amount"])

        self.features_df = features.sort_values(
            by=["country_code", "project_status_display", "updated_year", "approval_year", "project_id"],
            ascending=[True, True, False, False, True],
            na_position="last",
        ).reset_index(drop=True)
        return self.features_df

    def save(self) -> None:
        self.features_df.to_csv(self.output_path, index=False)
        logger.info("Saved sales features to %s", self.output_path)

    def summarize(self) -> Dict[str, Any]:
        self.metrics = {
            "rows": int(len(self.features_df)),
            "columns": int(len(self.features_df.columns)),
            "countries": int(self.features_df["country_code"].nunique()) if not self.features_df.empty else 0,
            "output_path": str(self.output_path),
        }
        logger.info(
            "Sales features complete | rows=%s columns=%s countries=%s",
            self.metrics["rows"],
            self.metrics["columns"],
            self.metrics["countries"],
        )
        return self.metrics

    def run(self) -> tuple[pd.DataFrame, Dict[str, Any]]:
        self.load()
        self.build()
        self.save()
        return self.features_df, self.summarize()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    SalesFeatureBuilder().run()


if __name__ == "__main__":
    main()
