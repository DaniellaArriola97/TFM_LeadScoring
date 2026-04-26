# Lead Scoring for Infrastructure Opportunities in Latin America

## Project Overview

This Master's Thesis project develops a data-driven Lead Scoring system to identify and prioritize commercial opportunities in infrastructure projects across Latin America using open data from the World Bank.

The project transforms public project and macroeconomic data into a structured analytics layer, generates business-oriented features, and produces an explainable commercial score for recent infrastructure opportunities.

## Business Objective

The objective is to support commercial prioritization by identifying World Bank projects with higher potential business relevance based on:

- Project status and pipeline activity.
- Country strategic relevance.
- Project recency and update recency.
- Budget size.
- Historical project volume by country and sector.
- Macroeconomic context availability.

## Data Sources

- World Bank Projects API.
- World Bank Macroeconomic Indicators API.

## Geographic Scope

The project focuses on 12 Latin American countries:

Brazil, Mexico, Colombia, Peru, Chile, Argentina, Panama, Uruguay, Paraguay, Venezuela, Ecuador, and Bolivia.

## Methodology

1. Data extraction from public APIs.
2. Data cleaning, normalization, and deduplication.
3. Macroeconomic enrichment.
4. Exploratory Data Analysis in Jupyter notebooks.
5. Commercial feature engineering.
6. Explainable heuristic lead scoring.
7. Final opportunity prioritization.

## Project Structure

```text
TFM_LeadScoring/
├── app/                 # Reusable Python pipeline modules
├── dashboard/           # Future dashboard layer
├── data/                # Raw, interim, processed and export datasets
├── docs/                # Technical documentation and annex material
├── notebooks/           # Jupyter notebooks for analysis and presentation
├── reports/             # Figures, tables and final outputs
├── sql/                 # Database schema scripts
├── README.md            # Project documentation
├── requirements.txt     # Python dependencies
├── docker-compose.yml   # Optional local PostgreSQL environment
└── .env.example         # Environment variable template
```

## Main Outputs

- `data/processed/projects_analytics.csv`: analytical dataset with 2,368 projects and 46 variables.
- `data/processed/projects_recent.csv`: recent projects layer with 272 opportunities.
- `data/processed/sales_features_worldbank.csv`: commercial feature table with 272 records.
- `data/processed/sales_opportunities_worldbank.csv`: final scored opportunity table with 272 records.

## Current Results

The current scoring layer classifies 272 recent opportunities into three commercial priority levels:

- High priority: 12 opportunities.
- Medium priority: 164 opportunities.
- Low priority: 96 opportunities.

## How To Work With The Project

For academic analysis and presentation, use the Jupyter notebooks in order:

1. `notebooks/01_eda_worldbank_projects.ipynb`
2. `notebooks/02_feature_engineering.ipynb`
3. `notebooks/03_lead_scoring_model.ipynb`
4. `notebooks/04_results_interpretation.ipynb`

The reusable ETL and scoring logic is implemented in `app/`.

Recommended pipeline commands:

```bash
python -m app.extract.run_all_extractions
python -m app.transform.run_transform
python -m app.features.build_sales_features
python -m app.load.build_sales_opportunities_table
```

## Limitations

- The World Bank Projects API showed unstable pagination behavior during extraction.
- The current scoring system is heuristic and explainable, not a supervised predictive model.
- No CRM conversion target is available yet.
- IDB data integration is considered future work.

## Future Work

- Add Inter-American Development Bank project data.
- Define a supervised target if commercial conversion data becomes available.
- Build a dashboard for business users.
- Add automated data quality tests.
- Deploy the scoring layer as a reproducible analytics service.

