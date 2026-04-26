"""
Extract World Bank Indicators
=============================

This module extracts macroeconomic indicators from the World Bank Indicators API
for all defined Latin American countries and consolidates them into a clean CSV.

Author: TFM_LeadScoring Team
Date: 2024
"""

import requests
import json
import logging
import pandas as pd
from pathlib import Path
from typing import List, Dict, Any, Optional

# Import configuration and constants
from app.utils.constants import COUNTRIES, INDICATORS, WORLD_BANK_INDICATORS_URL

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class WorldBankIndicatorsExtractor:
    """
    Class to handle extraction of World Bank macroeconomic indicators.
    """

    def __init__(self):
        """
        Initialize the extractor with configuration settings.
        """
        self.base_url = WORLD_BANK_INDICATORS_URL
        self.date_range = "2015:2025"  # Years to fetch

    def fetch_indicator(self, country_code: str, indicator: str) -> Optional[List[Dict[str, Any]]]:
        """
        Fetch indicator data for a specific country and indicator.

        Args:
            country_code (str): ISO2 country code
            indicator (str): World Bank indicator code

        Returns:
            list or None: List of indicator data points or None if failed
        """
        url = f"{self.base_url}/{country_code}/indicator/{indicator}"
        params = {
            'format': 'json',
            'date': self.date_range,
            'per_page': 1000
        }

        try:
            response = requests.get(url, params=params, timeout=30)
            response.raise_for_status()

            data = response.json()
            if len(data) > 1 and data[1]:
                return data[1]
            else:
                logger.warning(f"No data found for {country_code} - {indicator}")
                return []

        except requests.RequestException as e:
            logger.error(f"Error fetching {indicator} for {country_code}: {e}")
            return None
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing JSON for {country_code} - {indicator}: {e}")
            return None

    def normalize_indicator_payload(self, data: List[Dict[str, Any]], country_code: str, indicator: str) -> List[Dict[str, Any]]:
        """
        Normalize the indicator data payload into a consistent format.

        Args:
            data (list): Raw indicator data
            country_code (str): ISO2 country code
            indicator (str): Indicator code

        Returns:
            list: Normalized data points
        """
        normalized = []

        for item in data:
            if item.get('value') is not None:
                normalized.append({
                    'country_code': country_code,
                    'country_name': COUNTRIES[country_code],
                    'indicator': indicator,
                    'year': int(item['date']),
                    'value': float(item['value'])
                })

        return normalized

    def consolidate_indicators(self, all_data: List[List[Dict[str, Any]]]) -> pd.DataFrame:
        """
        Consolidate all indicator data into a single DataFrame.

        Args:
            all_data (list): List of normalized indicator data lists

        Returns:
            pd.DataFrame: Consolidated DataFrame
        """
        df_list = [pd.DataFrame(data) for data in all_data if data]
        if df_list:
            consolidated = pd.concat(df_list, ignore_index=True)
            # Pivot to have indicators as columns
            pivot_df = consolidated.pivot_table(
                index=['country_code', 'country_name', 'year'],
                columns='indicator',
                values='value',
                aggfunc='first'
            ).reset_index()

            # Rename columns for clarity
            column_mapping = {
                'NY.GDP.MKTP.CD': 'gdp',
                'SP.POP.TOTL': 'population',
                'NY.GDP.PCAP.CD': 'gdp_per_capita'
            }
            pivot_df = pivot_df.rename(columns=column_mapping)

            return pivot_df
        else:
            return pd.DataFrame()

    def save_outputs(self, raw_data: Dict[str, List[List[Dict[str, Any]]]], consolidated_df: pd.DataFrame) -> None:
        """
        Save raw data and consolidated CSV.

        Args:
            raw_data (dict): Raw indicator data by indicator
            consolidated_df (pd.DataFrame): Consolidated DataFrame
        """
        project_root = Path(__file__).parent.parent.parent

        # Save raw JSON files
        raw_dir = project_root / "data/raw/worldbank/indicators"
        raw_dir.mkdir(parents=True, exist_ok=True)

        for indicator, data_list in raw_data.items():
            output_path = raw_dir / f"worldbank_{indicator}.json"
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data_list, f, indent=2, ensure_ascii=False)
            logger.info(f"Saved raw data for {indicator} ({len(data_list)} records) to {output_path}")
            if len(data_list) == 0:
                logger.warning(f"No data retrieved for indicator {indicator}")

        # Save consolidated CSV
        interim_dir = project_root / "data/interim"
        interim_dir.mkdir(parents=True, exist_ok=True)
        csv_path = interim_dir / "worldbank_country_indicators.csv"
        consolidated_df.to_csv(csv_path, index=False)
        logger.info(f"Saved consolidated indicators ({len(consolidated_df)} rows) to {csv_path}")
        if len(consolidated_df) == 0:
            logger.warning("No consolidated data to save")

    def run(self) -> None:
        """
        Run the complete indicators extraction process.
        """
        logger.info("Starting World Bank indicators extraction")

        all_normalized_data = []
        raw_data = {}

        for indicator in INDICATORS:
            logger.info(f"Fetching indicator: {indicator}")
            indicator_data = []

            for country_code in COUNTRIES.keys():
                data = self.fetch_indicator(country_code, indicator)
                if data is not None:
                    normalized = self.normalize_indicator_payload(data, country_code, indicator)
                    indicator_data.extend(normalized)

            raw_data[indicator] = indicator_data
            all_normalized_data.append(indicator_data)

        consolidated_df = self.consolidate_indicators(all_normalized_data)
        self.save_outputs(raw_data, consolidated_df)

        logger.info("World Bank indicators extraction completed")

def main():
    """
    Main function to run the indicators extraction.
    """
    extractor = WorldBankIndicatorsExtractor()
    extractor.run()

if __name__ == "__main__":
    main()
