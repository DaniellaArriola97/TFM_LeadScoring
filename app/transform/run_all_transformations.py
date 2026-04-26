"""
Legacy compatibility entry point for the Transform phase.

Canonical entry point:
- python -m app.transform.run_transform
"""

from __future__ import annotations

import logging
from typing import Any, Dict

from app.transform.run_transform import run_transform

logger = logging.getLogger(__name__)


def main() -> Dict[str, Any]:
    """Delegate to the canonical Transform orchestrator."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    logger.warning(
        "run_all_transformations is legacy. Prefer python -m app.transform.run_transform."
    )
    return run_transform()


if __name__ == "__main__":
    main()
