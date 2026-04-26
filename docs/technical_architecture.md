# Technical Architecture

## Overview

The project follows a modular analytics engineering structure with separate layers for extraction, transformation, feature engineering, modeling, loading, notebooks, reports, and documentation.

## Layers

| Layer | Folder | Purpose |
|---|---|---|
| Extraction | `app/extract/` | Download raw World Bank projects and macroeconomic indicators. |
| Transformation | `app/transform/` | Flatten, clean, type, deduplicate, and enrich datasets. |
| Feature Engineering | `app/features/` | Build business-oriented commercial features. |
| Modeling | `app/modeling/` | Apply explainable scoring logic. |
| Load/Output | `app/load/` | Persist final business-facing opportunity tables. |
| Notebooks | `notebooks/` | Explain analysis, EDA, feature logic, and results in Jupyter format. |
| Reports | `reports/` | Store generated figures, tables, and final outputs. |
| Documentation | `docs/` | Store methodology, limitations, annexes, and technical notes. |

## Canonical Execution Flow

```text
World Bank APIs
    -> app/extract
    -> data/raw
    -> app/transform
    -> data/interim
    -> data/processed/projects_analytics.csv
    -> app/features
    -> data/processed/sales_features_worldbank.csv
    -> app/modeling + app/load
    -> data/processed/sales_opportunities_worldbank.csv
```

## Official Transform Route

The canonical transformation entry point is:

```bash
python -m app.transform.run_transform
```

Legacy wrappers remain only for compatibility and should not be extended.

