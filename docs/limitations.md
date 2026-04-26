# Limitations

## Data Extraction

The World Bank Projects API presented unstable pagination behavior during extraction. Some pages returned overlapping project identifiers and the API totals were not always reproducible through repeated paginated requests.

Mitigation applied:

- Offset-based pagination.
- Bounded retries.
- Deduplication by project identifier.
- Stable saved raw datasets.
- Documentation of residual extraction uncertainty.

## Modeling

The current scoring layer is heuristic and explainable. It should not be presented as a supervised predictive model because no labeled commercial conversion target is available.

## Scope

The current version uses World Bank data only. IDB data is documented as future work and is not part of the frozen MVP.

## Business Interpretation

The score prioritizes opportunities based on observable project and macroeconomic signals. It does not guarantee commercial conversion, sales probability, or contract award likelihood.

