"""
Run All Extractions
===================

This script executes the active data extraction processes in sequence:
1. World Bank Projects extraction
2. World Bank Recent Projects extraction
3. World Bank Indicators extraction

Author: TFM_LeadScoring Team
Date: 2024
"""

import logging
import time
from app.extract.extract_worldbank_projects import main as run_projects
from app.extract.extract_worldbank_recent_projects import main as run_recent_projects
from app.extract.extract_worldbank_indicators import main as run_indicators

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """
    Main function to run all extraction processes.
    """
    logger.info("Starting all data extractions")

    # Run World Bank Projects extraction
    logger.info("Step 1: Running World Bank Projects extraction")
    start_time = time.time()
    try:
        run_projects()
        logger.info("World Bank Projects extraction completed in %.2f seconds", time.time() - start_time)
    except Exception as e:
        logger.error(f"World Bank Projects extraction failed: {e}")

    # Run World Bank Recent Projects extraction
    logger.info("Step 2: Running World Bank Recent Projects extraction")
    start_time = time.time()
    try:
        run_recent_projects()
        logger.info("World Bank Recent Projects extraction completed in %.2f seconds", time.time() - start_time)
    except Exception as e:
        logger.error(f"World Bank Recent Projects extraction failed: {e}")

    # Run World Bank Indicators extraction
    logger.info("Step 3: Running World Bank Indicators extraction")
    start_time = time.time()
    try:
        run_indicators()
        logger.info("World Bank Indicators extraction completed in %.2f seconds", time.time() - start_time)
    except Exception as e:
        logger.error(f"World Bank Indicators extraction failed: {e}")

    logger.info("All extractions completed")

if __name__ == "__main__":
    main()
