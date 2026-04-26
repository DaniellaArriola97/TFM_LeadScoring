"""
Legacy compatibility wrapper for project transformation.

Canonical transform path:
- app.transform.transform_projects.ProjectTransformPipeline

This module is intentionally kept as a thin adapter so older imports do not
break while the codebase converges on a single Transform route.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict

import pandas as pd

from app.transform.transform_projects import ProjectTransformPipeline

logger = logging.getLogger(__name__)


class ProjectTransformer:
    """Backward-compatible adapter to the canonical project transform pipeline."""

    def __init__(self) -> None:
        self.pipeline = ProjectTransformPipeline()
        self.raw_path = self.pipeline.raw_dir
        self.processed_path = Path("data/processed")
        self.processed_path.mkdir(parents=True, exist_ok=True)
        self.df: pd.DataFrame = pd.DataFrame()
        self.metrics: Dict[str, Any] = {}

    def run(self) -> pd.DataFrame:
        """Run the canonical project transform and mirror the legacy output."""
        logger.warning(
            "ProjectTransformer is legacy. Prefer app.transform.transform_projects.ProjectTransformPipeline."
        )
        self.df, self.metrics = self.pipeline.run()

        legacy_output = self.processed_path / "projects_transformed.csv"
        self.df.to_csv(legacy_output, index=False)
        logger.info("Legacy compatibility output written to %s", legacy_output)
        return self.df


def main() -> pd.DataFrame:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    return ProjectTransformer().run()


if __name__ == "__main__":
    main()
