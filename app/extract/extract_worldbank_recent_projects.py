"""
Extract recent World Bank projects for sales-oriented monitoring.

This extractor does not replace the historical project pull. Instead, it
creates a parallel "recent projects" layer focused on records that are more
useful for commercial follow-up:

- projects approved in recent years
- projects with statuses such as Active or Pipeline
- projects updated recently

Design notes:
- The World Bank Projects API used in this repo can behave inconsistently when
  paginating large historical result sets.
- To improve the chance of capturing recent records, this extractor combines:
  1. a bounded fresh pull against the first pages of the API for each country
  2. a local scan of the already-downloaded historical raw JSON files
- Final selection is applied locally using project fields already returned by
  the API, avoiding hard dependence on undocumented remote query filters.
"""

from __future__ import annotations

import json
import logging
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List

import pandas as pd

from app.extract.extract_worldbank_projects import WorldBankProjectsExtractor
from app.utils.constants import (
    COUNTRIES,
    PROJECTS_RAW_DIR,
    PROJECTS_RECENT_RAW_DIR,
    PROCESSED_DIR,
    RECENT_PROJECTS_FILE,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


def safe_datetime(value: Any) -> pd.Timestamp | pd.NaT:
    """Parse mixed project dates without raising on malformed values."""
    return pd.to_datetime(value, errors="coerce", utc=True, format="mixed")


def safe_int(value: Any) -> int | None:
    """Convert values such as '2025', 2025.0 or None to int safely."""
    if value is None or value == "":
        return None
    try:
        parsed = pd.to_numeric(value, errors="coerce")
        if pd.isna(parsed):
            return None
        return int(parsed)
    except (TypeError, ValueError):
        return None


class WorldBankRecentProjectsExtractor:
    """Build a recent-project layer on top of the historical projects API."""

    DEFAULT_TARGET_STATUSES = {"Active", "Pipeline"}

    def __init__(
        self,
        min_recent_year: int | None = None,
        target_statuses: Iterable[str] | None = None,
        fresh_page_size: int = 100,
        fresh_max_pages: int = 5,
    ) -> None:
        current_year = datetime.now(UTC).year
        self.min_recent_year = min_recent_year if min_recent_year is not None else current_year - 2
        self.target_statuses = {
            status.strip().lower()
            for status in (target_statuses or self.DEFAULT_TARGET_STATUSES)
            if str(status).strip()
        }
        self.fresh_page_size = fresh_page_size
        self.fresh_max_pages = fresh_max_pages
        self.raw_recent_dir = PROJECTS_RECENT_RAW_DIR
        self.raw_recent_dir.mkdir(parents=True, exist_ok=True)
        self.output_csv = RECENT_PROJECTS_FILE
        self.output_csv.parent.mkdir(parents=True, exist_ok=True)
        self.base_extractor = WorldBankProjectsExtractor(
            page_size=self.fresh_page_size,
            max_offset_passes=1,
        )

    def load_historical_country_payload(self, country_code: str) -> List[Dict[str, Any]]:
        """Load the already-downloaded historical raw JSON for one country."""
        path = PROJECTS_RAW_DIR / f"worldbank_projects_{country_code}.json"
        if not path.exists():
            logger.warning("Historical projects file not found for %s: %s", country_code, path)
            return []

        with path.open("r", encoding="utf-8") as file_handle:
            payload = json.load(file_handle)

        if not isinstance(payload, list):
            logger.warning("Historical payload is not a list for %s", country_code)
            return []

        return payload

    def fetch_fresh_country_payload(self, country_code: str) -> List[Dict[str, Any]]:
        """
        Pull a bounded set of early pages for one country.

        Assumption:
        The first pages surfaced by the endpoint are the most likely place to
        find recent or currently active projects. We keep this bounded to avoid
        reproducing the full historical extraction cost.
        """
        fresh_projects: List[Dict[str, Any]] = []
        seen_ids: set[str] = set()

        for page in range(1, self.fresh_max_pages + 1):
            offset = (page - 1) * self.fresh_page_size
            try:
                payload = self.base_extractor.fetch_projects_page(
                    country_code=country_code,
                    page=page,
                    offset=offset,
                )
            except Exception as exc:  # noqa: BLE001 - keep extraction resilient per country
                logger.warning(
                    "Fresh recent pull failed for %s page %s offset %s: %s",
                    country_code,
                    page,
                    offset,
                    exc,
                )
                break

            projects = self.base_extractor.normalize_projects(payload, country_code, page)
            if not projects:
                break

            added = 0
            for project in projects:
                project_id = project.get("id")
                if project_id and project_id not in seen_ids:
                    seen_ids.add(project_id)
                    fresh_projects.append(project)
                    added += 1

            logger.info(
                "Fresh recent pull | %s | page=%s | records=%s | added=%s",
                country_code,
                page,
                len(projects),
                added,
            )

        return fresh_projects

    def is_recent_candidate(self, project: Dict[str, Any]) -> tuple[bool, List[str]]:
        """Apply local business rules to decide if a project belongs to the recent layer."""
        approval_year = safe_int(project.get("approvalfy"))
        if approval_year is None:
            board_approval_date = safe_datetime(project.get("boardapprovaldate"))
            approval_year = None if pd.isna(board_approval_date) else int(board_approval_date.year)

        updated_date = safe_datetime(project.get("p2a_updated_date"))
        updated_year = None if pd.isna(updated_date) else int(updated_date.year)

        raw_statuses = [
            str(project.get("status") or "").strip(),
            str(project.get("projectstatusdisplay") or "").strip(),
        ]
        normalized_statuses = {status.lower() for status in raw_statuses if status}

        reasons: List[str] = []
        if approval_year is not None and approval_year >= self.min_recent_year:
            reasons.append("recent_approval_year")
        if updated_year is not None and updated_year >= self.min_recent_year:
            reasons.append("recent_updated_year")
        if normalized_statuses & self.target_statuses:
            reasons.append("target_status")

        return bool(reasons), reasons

    @staticmethod
    def flatten_recent_record(project: Dict[str, Any], country_code: str, reasons: List[str]) -> Dict[str, Any]:
        """Create a compact row for downstream sales-oriented analysis."""
        sector1 = project.get("sector1") or {}
        board_approval_date = safe_datetime(project.get("boardapprovaldate"))
        updated_date = safe_datetime(project.get("p2a_updated_date"))
        closing_date = safe_datetime(project.get("closingdate"))

        return {
            "project_id": project.get("id"),
            "project_name": project.get("project_name"),
            "country_code": country_code,
            "country_name": COUNTRIES.get(country_code, country_code),
            "project_status": project.get("status"),
            "project_status_display": project.get("projectstatusdisplay"),
            "product_line_text": project.get("prodlinetext"),
            "lending_instrument": project.get("lendinginstr"),
            "sector1_name": sector1.get("Name") if isinstance(sector1, dict) else None,
            "board_approval_date": board_approval_date,
            "approval_year": None if pd.isna(board_approval_date) else int(board_approval_date.year),
            "updated_date": updated_date,
            "updated_year": None if pd.isna(updated_date) else int(updated_date.year),
            "closing_date": closing_date,
            "closing_year": None if pd.isna(closing_date) else int(closing_date.year),
            "borrower": project.get("borrower"),
            "implementing_agency": project.get("impagency"),
            "team_lead_name": project.get("teamleadname"),
            "total_amount": pd.to_numeric(project.get("totalamt"), errors="coerce"),
            "total_commitment_amount": pd.to_numeric(project.get("totalcommamt"), errors="coerce"),
            "current_total_commitment": pd.to_numeric(project.get("curr_total_commitment"), errors="coerce"),
            "url": project.get("url"),
            "recent_selection_reason": "|".join(reasons),
        }

    def collect_country_recent_projects(self, country_code: str) -> List[Dict[str, Any]]:
        """Combine fresh pull and historical raw data, then keep only recent candidates."""
        historical_projects = self.load_historical_country_payload(country_code)
        fresh_projects = self.fetch_fresh_country_payload(country_code)
        combined_projects = fresh_projects + historical_projects

        recent_projects: List[Dict[str, Any]] = []
        seen_ids: set[str] = set()

        for project in combined_projects:
            project_id = project.get("id")
            if not project_id or project_id in seen_ids:
                continue

            is_candidate, reasons = self.is_recent_candidate(project)
            if not is_candidate:
                continue

            project_copy = dict(project)
            project_copy["recent_selection_reason"] = reasons
            recent_projects.append(project_copy)
            seen_ids.add(project_id)

        logger.info(
            "Recent project selection | %s | fresh=%s historical=%s selected=%s",
            country_code,
            len(fresh_projects),
            len(historical_projects),
            len(recent_projects),
        )
        return recent_projects

    def save_country_recent_json(self, country_code: str, projects: List[Dict[str, Any]]) -> Path:
        """Persist one JSON file per country for traceability."""
        path = self.raw_recent_dir / f"worldbank_recent_projects_{country_code}.json"
        with path.open("w", encoding="utf-8") as file_handle:
            json.dump(projects, file_handle, indent=2, ensure_ascii=False, default=str)
        return path

    def run_all(self) -> Dict[str, Any]:
        """Run recent extraction for all configured countries and save a consolidated CSV."""
        flattened_rows: List[Dict[str, Any]] = []
        country_summaries: List[Dict[str, Any]] = []

        for country_code, country_name in COUNTRIES.items():
            try:
                projects = self.collect_country_recent_projects(country_code)
                output_path = self.save_country_recent_json(country_code, projects)

                for project in projects:
                    flattened_rows.append(
                        self.flatten_recent_record(
                            project=project,
                            country_code=country_code,
                            reasons=project.get("recent_selection_reason", []),
                        )
                    )

                country_summaries.append(
                    {
                        "country_code": country_code,
                        "country_name": country_name,
                        "recent_records": len(projects),
                        "file_path": str(output_path),
                        "success": True,
                    }
                )
            except Exception as exc:  # noqa: BLE001 - keep per-country resilience
                logger.error("Recent project extraction failed for %s: %s", country_code, exc)
                country_summaries.append(
                    {
                        "country_code": country_code,
                        "country_name": country_name,
                        "recent_records": 0,
                        "file_path": None,
                        "success": False,
                        "error": str(exc),
                    }
                )

        recent_df = pd.DataFrame(flattened_rows)
        if not recent_df.empty:
            recent_df = recent_df.drop_duplicates(subset=["country_code", "project_id"]).reset_index(drop=True)
            recent_df = recent_df.sort_values(
                by=["updated_year", "approval_year", "country_code", "project_id"],
                ascending=[False, False, True, True],
                na_position="last",
            ).reset_index(drop=True)

        recent_df.to_csv(self.output_csv, index=False)
        logger.info("Saved consolidated recent projects CSV to %s", self.output_csv)

        summary = {
            "min_recent_year": self.min_recent_year,
            "target_statuses": sorted(self.target_statuses),
            "rows": int(len(recent_df)),
            "countries_with_records": int(recent_df["country_code"].nunique()) if not recent_df.empty else 0,
            "output_csv": str(self.output_csv),
            "country_summaries": country_summaries,
        }
        logger.info("Recent extraction summary: rows=%s countries=%s", summary["rows"], summary["countries_with_records"])
        return summary


def main() -> None:
    extractor = WorldBankRecentProjectsExtractor()
    extractor.run_all()


if __name__ == "__main__":
    main()
