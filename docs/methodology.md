# Methodology

## Objective

The project builds an explainable Lead Scoring system for infrastructure-related commercial opportunities in Latin America using open World Bank data.

## Analytical Flow

1. Extract project and macroeconomic data from World Bank APIs.
2. Persist raw data by source and country.
3. Transform nested project records into tabular structures.
4. Clean macroeconomic indicators and align them with project years.
5. Build an analytical dataset for EDA and feature generation.
6. Select recent projects as candidate commercial opportunities.
7. Generate commercial features using project, country, sector, budget, and recency signals.
8. Apply a transparent scoring model to classify opportunities into high, medium, and low commercial priority.

## Scoring Approach

The current scoring model is heuristic and interpretable. It is designed as a first professional MVP in the absence of a supervised commercial conversion target.

The scoring combines weighted components:

- Project status.
- Strategic country flag.
- Recent approval and update signals.
- Budget magnitude.
- Historical country and sector activity.
- Historical average budget patterns.
- Selection rule strength.
- Availability of macroeconomic context.

## Academic Positioning

This version should be described as an explainable opportunity prioritization system, not as a fully supervised predictive model. A supervised machine learning model can be developed in future iterations if labeled conversion data becomes available.

