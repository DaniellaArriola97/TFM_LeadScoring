"""
Constants Module
================

Centralized constants for the TFM_LeadScoring project.

This module stores:
- target countries (Latin America focus)
- World Bank indicators
- API base URLs
- common project paths
- default extraction settings

Author: TFM_LeadScoring Team
"""

from pathlib import Path

# =====================================================
# PROJECT ROOT PATHS
# =====================================================

# app/utils/constants.py -> project root is 2 levels up
PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
INTERIM_DIR = DATA_DIR / "interim"
PROCESSED_DIR = DATA_DIR / "processed"
EXPORTS_DIR = DATA_DIR / "exports"

WORLD_BANK_RAW_DIR = RAW_DIR / "worldbank"
PROJECTS_RAW_DIR = WORLD_BANK_RAW_DIR / "projects"
PROJECTS_RECENT_RAW_DIR = WORLD_BANK_RAW_DIR / "projects_recent"
INDICATORS_RAW_DIR = WORLD_BANK_RAW_DIR / "indicators"

REPORTS_DIR = PROJECT_ROOT / "reports"
FIGURES_DIR = REPORTS_DIR / "figures"
TABLES_DIR = REPORTS_DIR / "tables"
FINAL_OUTPUTS_DIR = REPORTS_DIR / "final_outputs"

SQL_DIR = PROJECT_ROOT / "sql"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
DOCS_DIR = PROJECT_ROOT / "docs"
ANNEXES_DIR = DOCS_DIR / "annexes"

# =====================================================
# CREATE IMPORTANT DIRECTORIES (SAFE)
# =====================================================

for path in [
    DATA_DIR,
    RAW_DIR,
    INTERIM_DIR,
    PROCESSED_DIR,
    EXPORTS_DIR,
    WORLD_BANK_RAW_DIR,
    PROJECTS_RAW_DIR,
    PROJECTS_RECENT_RAW_DIR,
    INDICATORS_RAW_DIR,
    REPORTS_DIR,
    FIGURES_DIR,
    TABLES_DIR,
    FINAL_OUTPUTS_DIR,
    ANNEXES_DIR,
]:
    path.mkdir(parents=True, exist_ok=True)

# =====================================================
# TARGET COUNTRIES
# =====================================================

COUNTRIES = {
    "BR": "Brazil",
    "MX": "Mexico",
    "CO": "Colombia",
    "PE": "Peru",
    "CL": "Chile",
    "AR": "Argentina",
    "PA": "Panama",
    "UY": "Uruguay",
    "PY": "Paraguay",
    "VE": "Venezuela",
    "EC": "Ecuador",
    "BO": "Bolivia",
}

COUNTRY_CODES = list(COUNTRIES.keys())
COUNTRY_NAMES = list(COUNTRIES.values())

# Priority markets (optional business logic)
PRIORITY_COUNTRIES = ["BR", "MX", "CO", "PE", "CL"]

# =====================================================
# WORLD BANK INDICATORS
# =====================================================

INDICATORS = {
    "NY.GDP.MKTP.CD": "gdp_current_usd",
    "SP.POP.TOTL": "population_total",
    "NY.GDP.PCAP.CD": "gdp_per_capita_usd",
}

INDICATOR_CODES = list(INDICATORS.keys())

# =====================================================
# API BASE URLS
# =====================================================

# World Bank Projects API
WORLD_BANK_PROJECTS_URL = "https://search.worldbank.org/api/v2/projects"

# World Bank Indicators API
WORLD_BANK_INDICATORS_URL = "https://api.worldbank.org/v2/country"

# Future optional source
IDB_OPEN_DATA_URL = "https://www.iadb.org/"

# =====================================================
# EXTRACTION DEFAULT SETTINGS
# =====================================================

REQUEST_TIMEOUT = 30
MAX_RETRIES = 3
BACKOFF_FACTOR = 2.0

DEFAULT_START_YEAR = 2015
DEFAULT_END_YEAR = 2025

DEFAULT_HEADERS = {
    "User-Agent": "TFM_LeadScoring/1.0",
    "Accept": "application/json",
}

# =====================================================
# FILE NAMES
# =====================================================

INDICATORS_CONSOLIDATED_FILE = INTERIM_DIR / "worldbank_country_indicators.csv"
PROJECTS_ANALYTICS_FILE = PROCESSED_DIR / "projects_analytics.csv"
RECENT_PROJECTS_FILE = PROCESSED_DIR / "projects_recent.csv"
SALES_FEATURES_FILE = PROCESSED_DIR / "sales_features_worldbank.csv"
SALES_OPPORTUNITIES_FILE = PROCESSED_DIR / "sales_opportunities_worldbank.csv"

# =====================================================
# MACHINE LEARNING TARGET
# =====================================================

TARGET_COLUMN = "lead_high_value"

# =====================================================
# LOGGING
# =====================================================

LOG_FORMAT = "%(asctime)s - %(levelname)s - %(message)s"
LOG_LEVEL = "INFO"
