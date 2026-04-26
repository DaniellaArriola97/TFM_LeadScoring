"""
Extract World Bank Projects for Multiple Countries
==================================================

This module extracts project data from the World Bank Projects API
for all defined Latin American countries and saves one JSON file per country
in the raw data directory.

Technical note:
- The Projects search API can return overlapping windows when paginating.
- We deduplicate by project ID and keep the largest stable unique set
  recovered after a limited number of offset passes.
- The extractor is intentionally bounded; it does not attempt infinite
  refill loops against a non-deterministic endpoint.
"""

from __future__ import annotations

import json
import logging
import time
from math import ceil
from pathlib import Path
from typing import Any, Dict, List
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import urlopen

from app.utils.constants import COUNTRIES, WORLD_BANK_PROJECTS_URL

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class WorldBankProjectsExtractor:
    """Stable extractor for World Bank project data.

    The API reports a theoretical `total`, but offset pagination can produce
    overlaps between pages. To keep Extract reproducible and operational,
    this implementation retries transient errors, paginates with offsets,
    deduplicates by project `id`, and stops after a small fixed number of
    passes. The saved JSON is the maximum stable set of unique projects
    recovered during those bounded passes.
    """

    def __init__(
        self,
        timeout: int = 30,
        max_retries: int = 3,
        backoff_factor: float = 2.0,
        page_size: int = 500,
        max_offset_passes: int = 3,
    ):
        self.base_url = WORLD_BANK_PROJECTS_URL
        self.timeout = timeout
        self.max_retries = max_retries
        self.backoff_factor = backoff_factor
        self.page_size = page_size
        self.max_offset_passes = max_offset_passes
        self.project_root = Path(__file__).resolve().parents[2]
        self.output_dir = self.project_root / "data" / "raw" / "worldbank" / "projects"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def fetch_projects_page(self, country_code: str, page: int, offset: int) -> Dict[str, Any]:
        params = {
            "format": "json",
            "countrycode": country_code,
            "page": page,
            "os": offset,
            "rows": self.page_size,
        }
        last_exception: Exception | None = None

        for attempt in range(1, self.max_retries + 1):
            try:
                query_string = urlencode(params)
                request_url = f"{self.base_url}?{query_string}"

                with urlopen(request_url, timeout=self.timeout) as response:
                    status_code = response.status
                    payload = response.read().decode("utf-8")

                logger.info(
                    "Country %s | Page %s | Offset %s | URL: %s",
                    country_code,
                    page,
                    offset,
                    request_url,
                )
                logger.info(
                    "Country %s | Page %s | Offset %s | Status code: %s",
                    country_code,
                    page,
                    offset,
                    status_code,
                )
                data = json.loads(payload)

                if not isinstance(data, dict):
                    raise ValueError(
                        f"Unexpected response type for {country_code} page {page}: {type(data).__name__}"
                    )

                logger.info(
                    "Country %s | Page %s | Offset %s | Top-level JSON keys (sample): %s",
                    country_code,
                    page,
                    offset,
                    list(data.keys())[:10],
                )
                return data

            except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, ValueError) as exc:
                last_exception = exc
                logger.warning(
                    "Attempt %s/%s failed for %s page %s offset %s: %s",
                    attempt,
                    self.max_retries,
                    country_code,
                    page,
                    offset,
                    exc,
                )

                if attempt < self.max_retries:
                    sleep_seconds = self.backoff_factor ** (attempt - 1)
                    logger.info(
                        "Retrying %s page %s in %s seconds...",
                        country_code,
                        page,
                        sleep_seconds,
                    )
                    time.sleep(sleep_seconds)

        raise RuntimeError(
            f"Failed to fetch projects for {country_code} page {page} offset {offset} after retries: {last_exception}"
        )

    @staticmethod
    def normalize_projects(data: Dict[str, Any], country_code: str, page: int) -> List[Dict[str, Any]]:
        projects_raw = data.get("projects", {})

        if projects_raw is None:
            projects_raw = {}

        if isinstance(projects_raw, dict):
            projects = list(projects_raw.values())
        elif isinstance(projects_raw, list):
            projects = projects_raw
        else:
            raise ValueError(
                f"Unexpected 'projects' type for {country_code} page {page}: {type(projects_raw).__name__}"
            )

        return projects

    def fetch_projects(self, country_code: str) -> Dict[str, Any]:
        all_projects: List[Dict[str, Any]] = []
        seen_project_ids: set[str] = set()
        raw_records_seen = 0
        first_page_payload = self.fetch_projects_page(country_code, page=1, offset=0)

        rows = int(first_page_payload.get("rows") or 0)
        total = int(first_page_payload.get("total") or 0)
        page = int(first_page_payload.get("page") or 1)
        pages_value = first_page_payload.get("pages")
        pages = int(pages_value) if pages_value is not None else (ceil(total / rows) if rows else 0)

        logger.info(
            "Country %s | API metadata | rows=%s total=%s page=%s pages=%s",
            country_code,
            rows,
            total,
            page,
            pages,
        )

        first_page_projects = self.normalize_projects(first_page_payload, country_code, page)
        raw_records_seen += len(first_page_projects)
        for project in first_page_projects:
            project_id = project.get("id")
            if project_id and project_id not in seen_project_ids:
                seen_project_ids.add(project_id)
                all_projects.append(project)

        if first_page_projects:
            logger.info(
                "Country %s | First project keys: %s",
                country_code,
                list(first_page_projects[0].keys())[:10],
            )

        logger.info(
            "Country %s | Page %s/%s | Projects in page: %s | Unique accumulated: %s",
            country_code,
            page,
            pages,
            len(first_page_projects),
            len(all_projects),
        )

        offsets = list(range(rows, total, rows)) if rows else []
        pass_offsets = [0] + offsets

        for pass_number in range(1, self.max_offset_passes + 1):
            if len(all_projects) >= total:
                break

            added_in_pass = 0
            logger.info(
                "Country %s | Offset pass %s/%s | starting unique count: %s",
                country_code,
                pass_number,
                self.max_offset_passes,
                len(all_projects),
            )

            for page_index, offset in enumerate(pass_offsets, start=1):
                if pass_number == 1 and offset == 0:
                    continue

                page_payload = self.fetch_projects_page(
                    country_code,
                    page=page_index,
                    offset=offset,
                )
                page_projects = self.normalize_projects(page_payload, country_code, page_index)
                raw_records_seen += len(page_projects)
                added_projects = 0

                for project in page_projects:
                    project_id = project.get("id")
                    if project_id and project_id not in seen_project_ids:
                        seen_project_ids.add(project_id)
                        all_projects.append(project)
                        added_projects += 1

                added_in_pass += added_projects
                logger.info(
                    "Country %s | Pass %s | Offset %s | Projects in page: %s | Added: %s | Unique accumulated: %s",
                    country_code,
                    pass_number,
                    offset,
                    len(page_projects),
                    added_projects,
                    len(all_projects),
                )

                if len(all_projects) >= total:
                    break

            if added_in_pass == 0:
                logger.warning(
                    "Country %s | No new projects found in pass %s. Stopping early at %s/%s unique records.",
                    country_code,
                    pass_number,
                    len(all_projects),
                    total,
                )
                break

        if len(all_projects) < total:
            logger.warning(
                "Country %s | Extraction finished below API total: downloaded=%s total=%s",
                country_code,
                len(all_projects),
                total,
            )

        return {
            "projects": all_projects,
            "rows": rows,
            "total": total,
            "page": page,
            "pages": pages,
            "raw_records_seen": raw_records_seen,
            "downloaded": len(all_projects),
            "duplicates_removed": raw_records_seen - len(all_projects),
        }

    def save_raw_json(self, projects: List[Dict[str, Any]], country_code: str) -> Path:
        output_path = self.output_dir / f"worldbank_projects_{country_code}.json"

        with output_path.open("w", encoding="utf-8") as f:
            json.dump(projects, f, indent=2, ensure_ascii=False)

        logger.info(
            "Saved %s projects for %s to %s",
            len(projects),
            country_code,
            output_path,
        )

        if len(projects) == 0:
            logger.warning("No project records retrieved for %s", country_code)

        return output_path

    def run_country(self, country_code: str) -> Dict[str, Any]:
        country_name = COUNTRIES.get(country_code, country_code)
        logger.info("Starting extraction for %s (%s)", country_code, country_name)

        extraction_result = self.fetch_projects(country_code)
        projects = extraction_result["projects"]
        output_path = self.save_raw_json(projects, country_code)
        total_available = extraction_result["total"]
        raw_records_seen = extraction_result["raw_records_seen"]
        downloaded = extraction_result["downloaded"]
        duplicates_removed = extraction_result["duplicates_removed"]
        coverage_pct = (downloaded / total_available * 100) if total_available else 0.0
        has_incidence = downloaded < total_available

        summary = {
            "country_code": country_code,
            "country_name": country_name,
            "records": downloaded,
            "raw_records_seen": raw_records_seen,
            "downloaded_records": downloaded,
            "unique_ids": downloaded,
            "duplicates_removed": duplicates_removed,
            "total_available": total_available,
            "coverage_pct": round(coverage_pct, 2),
            "rows": extraction_result["rows"],
            "page": extraction_result["page"],
            "pages": extraction_result["pages"],
            "file_path": str(output_path),
            "success": True,
            "has_incidence": has_incidence,
            "incidence_reason": (
                "API overlap/non-deterministic pagination prevented matching the reported total exactly."
                if has_incidence
                else None
            ),
        }

        logger.info(
            "Coverage %s (%s) | api_total=%s raw_records=%s unique_ids=%s duplicates_removed=%s coverage=%.2f%%",
            country_code,
            country_name,
            total_available,
            raw_records_seen,
            downloaded,
            duplicates_removed,
            coverage_pct,
        )
        logger.info("Completed extraction for %s (%s)", country_code, country_name)
        return summary

    def run_all(self) -> List[Dict[str, Any]]:
        results: List[Dict[str, Any]] = []

        for country_code in COUNTRIES.keys():
            try:
                result = self.run_country(country_code)
                results.append(result)
            except Exception as exc:
                logger.error("Unexpected failure for %s: %s", country_code, exc)
                results.append(
                    {
                        "country_code": country_code,
                        "country_name": COUNTRIES.get(country_code, country_code),
                        "records": 0,
                        "file_path": None,
                        "success": False,
                        "error": str(exc),
                    }
                )

        return results


def main() -> None:
    extractor = WorldBankProjectsExtractor()
    results = extractor.run_all()

    total_records = sum(r.get("downloaded_records", r.get("records", 0)) for r in results)
    total_unique_ids = sum(r.get("unique_ids", r.get("downloaded_records", 0)) for r in results)
    total_raw_records = sum(r.get("raw_records_seen", 0) for r in results)
    total_duplicates_removed = sum(r.get("duplicates_removed", 0) for r in results)
    total_available = sum(r.get("total_available", 0) for r in results)
    overall_coverage = (total_records / total_available * 100) if total_available else 0.0
    successful_countries = [r["country_code"] for r in results if r.get("success")]
    failed_countries = [r["country_code"] for r in results if not r.get("success")]
    countries_with_incidence = [r["country_code"] for r in results if r.get("has_incidence")]
    countries_without_incidence = [
        r["country_code"] for r in results if r.get("success") and not r.get("has_incidence")
    ]

    logger.info("========== EXTRACTION SUMMARY ==========")
    for result in results:
        if result.get("success"):
            logger.info(
                "%s | api_total=%s | raw_records=%s | unique_ids=%s | duplicates_removed=%s | coverage=%.2f%% | rows=%s | page=%s | pages=%s",
                result["country_code"],
                result.get("total_available", 0),
                result.get("raw_records_seen", 0),
                result.get("unique_ids", 0),
                result.get("duplicates_removed", 0),
                float(result.get("coverage_pct", 0.0)),
                result.get("rows", 0),
                result.get("page", 0),
                result.get("pages", 0),
            )
    logger.info("Successful countries: %s", successful_countries)
    logger.info("Failed countries: %s", failed_countries)
    logger.info("Countries without incidences: %s", countries_without_incidence)
    logger.info("Countries with incidences: %s", countries_with_incidence)
    logger.info("Total reported by API: %s", total_available)
    logger.info("Total raw records downloaded: %s", total_raw_records)
    logger.info("Total unique project IDs: %s", total_unique_ids)
    logger.info("Total duplicates removed: %s", total_duplicates_removed)
    logger.info("Total stable records saved: %s", total_records)
    logger.info("Estimated final coverage: %.2f%%", overall_coverage)
    logger.info("========================================")


if __name__ == "__main__":
    main()
