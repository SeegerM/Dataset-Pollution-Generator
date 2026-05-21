# Dataset Pollution Generator

Generates corrupted variants of clean CSV datasets using the [`tab_err`](https://pypi.org/project/tab-err/)
library. For each dataset, a **profile** describes which columns get which
kinds of errors (typos, missing values, category swaps, outliers, etc.) under
the ECAR / EAR / ENAR error mechanisms.

## Supported datasets

Allergen, Beers, Eudract, Flights, Hospital, Rayyan and Tax.
Profiles live in [`profiles/`](profiles/) and are registered in
[`registry.py`](registry.py).

## Running

Run the default hospital pipeline:

```
python main.py
```

Run an arbitrary dataset via the CLI:

```
python main.py \
  --input-csv ../data/beers/clean/clean.csv \
  --out-dir   ../data/beers/polluted/output \
  --rates 0.01 0.05 0.1 \
  --mechanisms ECAR EAR ENAR
```

Useful flags:

- `--profile <name>` — force a specific profile (otherwise auto-resolved by
  filename, then by columns).
- `--na-token <str>` — sentinel string in the CSV that should be treated as
  missing (e.g. `--na-token empty` for hospital).
- `--seed <int>` — base seed for reproducibility.

## Output

For every `(column × mechanism × error_type × rate)` combination the pipeline
writes:

- `<profile>__<col>__<mech>__<err>__r<rate>.csv` — the polluted dataset.
- `<profile>__<col>__<mech>__<err>__r<rate>__mask.csv` — boolean mask of
  injected errors.
- `manifest.csv` — index of every variant with target/actual error rate,
  seed, and status (`ok` / `skipped`).

## Adding a new dataset

1. Create `profiles/<name>.py` subclassing `DatasetProfile` (see
   [`profiles/beers.py`](profiles/beers.py) for a minimal template).
2. Export it in [`profiles/__init__.py`](profiles/__init__.py).
3. Add an instance to the `PROFILES` list in [`registry.py`](registry.py).
