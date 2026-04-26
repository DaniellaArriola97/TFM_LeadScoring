"""
Project transformation pipeline for World Bank project JSON files.

This module consolidates the stable raw extract into a flat tabular dataset
ready for downstream analytics and joins.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from app.utils.constants import COUNTRIES, INTERIM_DIR, PROJECTS_RAW_DIR

logger = logging.getLogger(__name__)


def safe_numeric(value: Any) -> float | None:
    """Convert common API numeric strings into numbers without inventing values."""
    if value is None or value == "":
        return None
    if isinstance(value, (int, float)):
        return value
    if isinstance(value, str):
        normalized = value.replace(",", "").strip()
        if not normalized:
            return None
        try:
            return float(normalized)
        except ValueError:
            return None
    return None


def safe_datetime(series: pd.Series) -> pd.Series:
    """Parse mixed API date formats into pandas timestamps."""
    return pd.to_datetime(series, errors="coerce", utc=True, format="mixed")


class ProjectTransformPipeline:
    """Load, flatten, deduplicate, type, and persist project records."""

    def __init__(self) -> None:
        self.raw_dir = PROJECTS_RAW_DIR
        self.output_path = INTERIM_DIR / "projects_flattened.csv"
        self.output_path.parent.mkdir(parents=True, exist_ok=True)
        self.df: pd.DataFrame = pd.DataFrame()
        self.column_summary: pd.DataFrame = pd.DataFrame()
        self.metrics: Dict[str, Any] = {}

    def load_raw_projects(self) -> List[Dict[str, Any]]:
        records: List[Dict[str, Any]] = []

        for country_code, country_name in COUNTRIES.items():
            json_path = self.raw_dir / f"worldbank_projects_{country_code}.json"
            if not json_path.exists():
                logger.warning("Projects file not found for %s: %s", country_code, json_path)
                continue

            with json_path.open("r", encoding="utf-8") as file_handle:
                payload = json.load(file_handle)

            if not isinstance(payload, list):
                logger.warning(
                    "Skipping %s because payload is not a list: %s",
                    json_path,
                    type(payload).__name__,
                )
                continue

            for project in payload:
                project_copy = dict(project)
                project_copy["extract_country_code"] = country_code
                project_copy["extract_country_name"] = country_name
                records.append(project_copy)

            logger.info("Loaded %s raw projects from %s", len(payload), country_code)

        logger.info("Total raw project records loaded into memory: %s", len(records))
        return records

    @staticmethod
    def flatten_record(project: Dict[str, Any]) -> Dict[str, Any]:
        sector1 = project.get("sector1") or {}
        sources = project.get("source") or []
        project_docs = project.get("projectdocs") or []

        board_approval_date = project.get("boardapprovaldate")
        approval_fy = safe_numeric(project.get("approvalfy"))

        flattened = {
            "project_id": project.get("id"),
            "project_name": project.get("project_name"),
            "country_code": project.get("extract_country_code"),
            "country_name": project.get("extract_country_name"),
            "country_short_name": project.get("countryshortname"),
            "region_name": project.get("regionname"),
            "project_status": project.get("status"),
            "project_status_display": project.get("projectstatusdisplay"),
            "product_line": project.get("prodline"),
            "product_line_text": project.get("prodlinetext"),
            "product_line_type": project.get("productlinetype"),
            "lending_instrument": project.get("lendinginstr"),
            "lending_instrument_type": project.get("lendinginstrtype"),
            "board_approval_month": project.get("board_approval_month"),
            "board_approval_date": board_approval_date,
            "closing_date": project.get("closingdate"),
            "updated_date": project.get("p2a_updated_date"),
            "approval_fy": approval_fy,
            "borrower": project.get("borrower"),
            "implementing_agency": project.get("impagency"),
            "team_lead_name": project.get("teamleadname"),
            "url": project.get("url"),
            "theme1_raw": project.get("theme1"),
            "mj_theme_code": project.get("mjthemecode"),
            "sector1_name": sector1.get("Name") if isinstance(sector1, dict) else None,
            "sector1_percent": safe_numeric(sector1.get("Percent")) if isinstance(sector1, dict) else None,
            "source_list": "|".join(map(str, sources)) if isinstance(sources, list) else None,
            "project_docs_count": len(project_docs) if isinstance(project_docs, list) else None,
            "total_amount": safe_numeric(project.get("totalamt")),
            "total_commitment_amount": safe_numeric(project.get("totalcommamt")),
            "ibrd_commitment_amount": safe_numeric(project.get("ibrdcommamt")),
            "ida_commitment_amount": safe_numeric(project.get("idacommamt")),
            "current_total_commitment": safe_numeric(project.get("curr_total_commitment")),
            "current_ibrd_commitment": safe_numeric(project.get("curr_ibrd_commitment")),
            "current_ida_commitment": safe_numeric(project.get("curr_ida_commitment")),
            "lending_project_cost": safe_numeric(project.get("lendprojectcost")),
        }
        return flattened

    def build_dataframe(self, records: List[Dict[str, Any]]) -> pd.DataFrame:
        flattened_records = [self.flatten_record(record) for record in records]
        self.df = pd.DataFrame(flattened_records)
        logger.info("Built flattened project DataFrame with shape %s", self.df.shape)
        return self.df

    def deduplicate(self) -> None:
        initial_rows = len(self.df)
        if initial_rows == 0:
            return

        self.df = self.df.drop_duplicates(subset=["country_code", "project_id"], keep="first").reset_index(drop=True)
        removed = initial_rows - len(self.df)
        logger.info("Removed %s duplicate project rows using (country_code, project_id)", removed)
        self.metrics["project_duplicates_removed"] = removed

    def standardize_types(self) -> None:
        if self.df.empty:
            return

        numeric_columns = [
            "approval_fy",
            "sector1_percent",
            "project_docs_count",
            "total_amount",
            "total_commitment_amount",
            "ibrd_commitment_amount",
            "ida_commitment_amount",
            "current_total_commitment",
            "current_ibrd_commitment",
            "current_ida_commitment",
            "lending_project_cost",
        ]
        for column in numeric_columns:
            self.df[column] = pd.to_numeric(self.df[column], errors="coerce")

        self.df["board_approval_date"] = safe_datetime(self.df["board_approval_date"])
        self.df["closing_date"] = safe_datetime(self.df["closing_date"])
        self.df["updated_date"] = safe_datetime(self.df["updated_date"])

        approval_year_from_date = self.df["board_approval_date"].dt.year
        self.df["approval_year"] = approval_year_from_date.fillna(self.df["approval_fy"]).astype("Int64")
        self.df["closing_year"] = self.df["closing_date"].dt.year.astype("Int64")
        self.df["updated_year"] = self.df["updated_date"].dt.year.astype("Int64")

    def inspect_columns(self) -> pd.DataFrame:
        if self.df.empty:
            self.column_summary = pd.DataFrame()
            return self.column_summary

        self.column_summary = pd.DataFrame(
            {
                "column_name": self.df.columns,
                "dtype": [str(dtype) for dtype in self.df.dtypes],
                "non_null_count": [int(self.df[column].notna().sum()) for column in self.df.columns],
                "null_count": [int(self.df[column].isna().sum()) for column in self.df.columns],
                "null_pct": [round(float(self.df[column].isna().mean() * 100), 2) for column in self.df.columns],
            }
        ).sort_values(["null_pct", "column_name"], ascending=[False, True])

        logger.info("Project columns available: %s", ", ".join(self.df.columns))
        return self.column_summary

    def save(self) -> Path:
        self.df.to_csv(self.output_path, index=False)
        logger.info("Saved flattened projects to %s", self.output_path)
        return self.output_path

    def run(self) -> tuple[pd.DataFrame, Dict[str, Any]]:
        records = self.load_raw_projects()
        self.build_dataframe(records)
        self.deduplicate()
        self.standardize_types()
        self.inspect_columns()
        self.save()

        self.metrics.update(
            {
                "rows": int(len(self.df)),
                "columns": int(len(self.df.columns)),
                "countries": int(self.df["country_code"].nunique()) if not self.df.empty else 0,
                "output_path": str(self.output_path),
                "column_names": self.df.columns.tolist(),
            }
        )
        logger.info(
            "Project transform complete | rows=%s columns=%s countries=%s",
            self.metrics["rows"],
            self.metrics["columns"],
            self.metrics["countries"],
        )
        return self.df, self.metrics


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    ProjectTransformPipeline().run()


if __name__ == "__main__":
    main()
