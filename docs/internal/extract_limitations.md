# Extract Limitations

## Observed API behavior

The World Bank Projects search API reports pagination metadata such as `rows`, `page`, `os`, and `total`, but the returned windows are not fully deterministic.

Observed issues during extraction:

- overlapping project IDs across different offsets
- page-based pagination alone was not reliable
- offset-based pagination improved coverage, but some countries still produced partial overlap
- repeated refill attempts did not deliver consistent gains and increased extraction time

## Mitigation applied

The extractor was stabilized with the following rules:

- bounded retries for transient request failures
- offset-based pagination
- deduplication by unique project identifier (`id`)
- bounded additional passes instead of unbounded refill loops
- final saved dataset = maximum stable set of unique projects recovered

## Decision for pipeline continuity

Extract is considered complete for the current phase because:

- project records are being downloaded and persisted correctly
- duplicates are removed deterministically
- residual mismatch versus API `total` is attributable to API instability rather than a missing local transformation step

The project proceeds to Transform using the stable recovered dataset currently stored in:

- `data/raw/worldbank/projects/*.json`

This preserves momentum and keeps the pipeline reproducible for EDA and modeling.
