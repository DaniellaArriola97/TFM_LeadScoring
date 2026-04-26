"""
Build the final analytics dataset from projects and indicators.

Join rule:
- Primary key is `country_code`.
- Temporal key is project `approval_year`.
- Indicator matching uses same-year or nearest previous indicator year.
- If a project predates the indicator history for that country, we fall back
  to the earliest future indicator year instead of inventing data.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

import pandas as pd

from app.utils.constants import INTERIM_DIR, PROCESSED_DIR

logger = logging.getLogger(__name__)


class AnalyticsDatasetBuilder:
    """Join cleaned projects and indicators into the final analytics dataset."""

    def __init__(self) -> None:
        self.projects_path = INTERIM_DIR / "projects_flattened.csv"
        self.indicators_path = PROCESSED_DIR / "indicators_clean.csv"
        self.output_path = PROCESSED_DIR / "projects_analytics.csv"
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.projects_df: pd.DataFrame = pd.DataFrame()
        self.indicators_df: pd.DataFrame = pd.DataFrame()
        self.analytics_df: pd.DataFrame = pd.DataFrame()
        self.metrics: Dict[str, Any] = {}

    def load(self) -> None:
        self.projects_df = pd.read_csv(self.projects_path)
        self.indicators_df = pd.read_csv(self.indicators_path)
        logger.info(
            "Loaded projects %s and indicators %s",
            self.projects_df.shape,
            self.indicators_df.shape,
        )

        self.projects_df["approval_year"] = pd.to_numeric(self.projects_df["approval_year"], errors="coerce").astype("Int64")
        self.indicators_df["year"] = pd.to_numeric(self.indicators_df["year"], errors="coerce").astype("Int64")

    @staticmethod
    def _merge_backward(projects_df: pd.DataFrame, indicators_df: pd.DataFrame) -> pd.DataFrame:
        merged_frames = []
        for country_code, project_group in projects_df.groupby("country_code", dropna=False):
            indicator_group = indicators_df.loc[indicators_df["country_code"] == country_code].copy()
            project_group = project_group.sort_values("approval_year").copy()
            indicator_group = indicator_group.sort_values("year").copy()

            merged_frames.append(
                pd.merge_asof(
                    project_group,
                    indicator_group,
                    left_on="approval_year",
                    right_on="year",
                    direction="backward",
                    allow_exact_matches=True,
                    suffixes=("", "_indicator"),
                )
            )

        return pd.concat(merged_frames, ignore_index=True, sort=False) if merged_frames else pd.DataFrame()

    @staticmethod
    def _merge_forward(projects_df: pd.DataFrame, indicators_df: pd.DataFrame) -> pd.DataFrame:
        merged_frames = []
        for country_code, project_group in projects_df.groupby("country_code", dropna=False):
            indicator_group = indicators_df.loc[indicators_df["country_code"] == country_code].copy()
            project_group = project_group.sort_values("approval_year").copy()
            indicator_group = indicator_group.sort_values("year").copy()

            merged_frames.append(
                pd.merge_asof(
                    project_group,
                    indicator_group,
                    left_on="approval_year",
                    right_on="year",
                    direction="forward",
                    allow_exact_matches=True,
                    suffixes=("", "_indicator"),
                )
            )

        return pd.concat(merged_frames, ignore_index=True, sort=False) if merged_frames else pd.DataFrame()

    def build(self) -> pd.DataFrame:
        projects_ready = self.projects_df.copy()
        indicators_ready = self.indicators_df.copy()
        projects_ready["_project_row_id"] = range(len(projects_ready))
        projects_with_year = projects_ready.loc[projects_ready["approval_year"].notna()].copy()
        projects_without_year = projects_ready.loc[projects_ready["approval_year"].isna()].copy()

        backward = self._merge_backward(projects_with_year, indicators_ready)
        backward = backward.rename(columns={"year": "indicator_year", "country_name_indicator": "indicator_country_name"})

        exact_mask = backward["indicator_year"].eq(backward["approval_year"])
        previous_mask = backward["indicator_year"].notna() & ~exact_mask

        backward["indicator_match_rule"] = pd.NA
        backward.loc[exact_mask, "indicator_match_rule"] = "exact_year"
        backward.loc[previous_mask, "indicator_match_rule"] = "previous_available_year"

        unmatched_mask = backward["indicator_year"].isna()
        if unmatched_mask.any():
            unmatched_project_ids = backward.loc[unmatched_mask, "_project_row_id"].tolist()
            forward_source = projects_with_year.loc[
                projects_with_year["_project_row_id"].isin(unmatched_project_ids)
            ].copy()
            forward = self._merge_forward(forward_source, indicators_ready)
            forward = forward.rename(
                columns={"year": "indicator_year", "country_name_indicator": "indicator_country_name"}
            )
            forward["indicator_match_rule"] = forward["indicator_year"].notna().map(
                lambda matched: "future_fallback_year" if matched else pd.NA
            )
            forward = forward.set_index("_project_row_id")

            for row_id, row_values in forward.iterrows():
                target_mask = backward["_project_row_id"] == row_id
                for column in forward.columns:
                    backward.loc[target_mask, column] = row_values[column]

        backward["indicator_year_gap"] = backward["approval_year"] - backward["indicator_year"]

        if "indicator_country_name" in backward.columns:
            backward = backward.drop(columns=["indicator_country_name"])

        if not projects_without_year.empty:
            projects_without_year = projects_without_year.copy()
            projects_without_year["indicator_year"] = pd.NA
            projects_without_year["gdp"] = pd.NA
            projects_without_year["gdp_per_capita"] = pd.NA
            projects_without_year["population"] = pd.NA
            projects_without_year["indicator_match_rule"] = "missing_project_year"
            projects_without_year["indicator_year_gap"] = pd.NA
            analytics_df = pd.concat([backward, projects_without_year], ignore_index=True, sort=False)
        else:
            analytics_df = backward

        if "_project_row_id" in analytics_df.columns:
            analytics_df = analytics_df.drop(columns=["_project_row_id"])

        self.analytics_df = analytics_df.sort_values(["country_code", "project_id"]).reset_index(drop=True)
        return self.analytics_df

    def save(self) -> None:
        self.analytics_df.to_csv(self.output_path, index=False)
        logger.info("Saved analytics dataset to %s", self.output_path)

    def summarize(self) -> Dict[str, Any]:
        null_pct = float(self.analytics_df.isna().mean().mean() * 100) if not self.analytics_df.empty else 0.0
        self.metrics = {
            "rows": int(len(self.analytics_df)),
            "columns": int(len(self.analytics_df.columns)),
            "null_pct": round(null_pct, 2),
            "match_rule_counts": self.analytics_df["indicator_match_rule"].fillna("unmatched").value_counts().to_dict(),
            "output_path": str(self.output_path),
            "column_names": self.analytics_df.columns.tolist(),
        }
        logger.info(
            "Analytics dataset complete | rows=%s columns=%s null_pct=%.2f%%",
            self.metrics["rows"],
            self.metrics["columns"],
            self.metrics["null_pct"],
        )
        return self.metrics

    def run(self) -> tuple[pd.DataFrame, Dict[str, Any]]:
        self.load()
        self.build()
        self.save()
        return self.analytics_df, self.summarize()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    AnalyticsDatasetBuilder().run()


if __name__ == "__main__":
    main()
