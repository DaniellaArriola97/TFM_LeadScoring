"""
Canonical Transform module for TFM Lead Scoring.

Recommended execution path:
1. app.transform.transform_projects.ProjectTransformPipeline
2. app.transform.transform_indicators.IndicatorTransformPipeline
3. app.transform.build_analytics_dataset.AnalyticsDatasetBuilder
4. app.transform.run_transform.run_transform

Legacy modules remain as thin compatibility wrappers:
- project_transformer.py
- indicator_transformer.py
- enricher.py
- run_all_transformations.py
"""

from typing import Any, Dict

from app.transform.build_analytics_dataset import AnalyticsDatasetBuilder
from app.transform.transform_indicators import IndicatorTransformPipeline
from app.transform.transform_projects import ProjectTransformPipeline


def run_transform() -> Dict[str, Any]:
    """Lazy import wrapper for the canonical Transform entry point."""
    from app.transform.run_transform import run_transform as _run_transform

    return _run_transform()

__all__ = [
    "AnalyticsDatasetBuilder",
    "IndicatorTransformPipeline",
    "ProjectTransformPipeline",
    "run_transform",
]
