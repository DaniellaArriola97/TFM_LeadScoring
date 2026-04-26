# Transform Architecture

## Canonical route

Use this sequence for the current Transform phase:

1. `app/transform/transform_projects.py`
2. `app/transform/transform_indicators.py`
3. `app/transform/build_analytics_dataset.py`
4. `app/transform/run_transform.py`

Recommended command:

`python -m app.transform.run_transform`

## What each file does

- `transform_projects.py`: reads raw project JSON files, flattens them, types fields, removes duplicates, and writes `data/interim/projects_flattened.csv`
- `transform_indicators.py`: validates and cleans the indicator dataset, then writes `data/processed/indicators_clean.csv`
- `build_analytics_dataset.py`: joins projects with indicators using the documented year-matching rule and writes `data/processed/projects_analytics.csv`
- `run_transform.py`: orchestrates the full canonical Transform route

## Legacy compatibility wrappers

These files are still present to avoid breaking older imports or commands:

- `project_transformer.py`
- `indicator_transformer.py`
- `enricher.py`
- `run_all_transformations.py`

They now delegate to the canonical route and should not be extended further.
