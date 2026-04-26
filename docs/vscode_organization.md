# Visual Studio Code Organization

## Recommended Workflow

Open the repository root folder in Visual Studio Code:

```text
TFM_LeadScoring/
```

Do not open `app/`, `notebooks/`, or `data/` as isolated folders because relative paths and imports are designed to work from the project root.

## Working Areas

- Use `notebooks/` for academic analysis, EDA, feature explanation, and result interpretation.
- Use `app/` for reusable pipeline code.
- Use `docs/` for methodology, architecture, limitations, and annex material.
- Use `reports/` for generated charts, tables, and final outputs.
- Use `data/processed/` as the stable source for final analytical datasets.

## Recommended Notebook Order

1. `01_eda_worldbank_projects.ipynb`
2. `02_feature_engineering.ipynb`
3. `03_lead_scoring_model.ipynb`
4. `04_results_interpretation.ipynb`

## Quality Standard

Before submitting or sharing the project, restart the notebook kernel and run all cells from top to bottom. All notebooks should contain markdown explanations, not only code cells.

