"""
Run the stable Transform phase end to end.
"""

from __future__ import annotations

import logging
from typing import Any, Dict

from app.transform.build_analytics_dataset import AnalyticsDatasetBuilder
from app.transform.transform_indicators import IndicatorTransformPipeline
from app.transform.transform_projects import ProjectTransformPipeline

logger = logging.getLogger(__name__)


def run_transform() -> Dict[str, Any]:
    """Execute the full transform flow and return summary metadata."""
    project_df, project_metrics = ProjectTransformPipeline().run()
    indicator_df, indicator_metrics = IndicatorTransformPipeline().run()
    analytics_df, analytics_metrics = AnalyticsDatasetBuilder().run()

    summary = {
        "projects": project_metrics,
        "indicators": indicator_metrics,
        "analytics": analytics_metrics,
        "final_shapes": {
            "projects_flattened": project_df.shape,
            "indicators_clean": indicator_df.shape,
            "projects_analytics": analytics_df.shape,
        },
    }
    logger.info("Transform run complete: %s", summary["final_shapes"])
    return summary


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    run_transform()


if __name__ == "__main__":
    main()
