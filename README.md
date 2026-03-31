# Rainfall–grain derivative pricing (hybrid Python / C++)

Python handles ingestion, cleaning hooks, schemas, reference Monte Carlo, and EDA. C++ is reserved for your high-performance path simulation, thread pool, and parsers.

## Python environment (pyenv)

Isolate dependencies from other projects:

```bash
# Install a 3.12.x interpreter if needed (adjust patch to what you have).
pyenv install 3.12.7

# Dedicated virtualenv for this repo (recommended).
pyenv virtualenv 3.12.7 rainfall-grain-derivatives
cd /path/to/rainfallGrainDerivatives
pyenv local rainfall-grain-derivatives

# Installs the package in editable mode + dev tools (pytest, ruff, matplotlib, scipy).
pip install -U pip
pip install -e ".[dev]"
```

The committed [`.python-version`](.python-version) pins `3.12.7`. After `pyenv local rainfall-grain-derivatives`, pyenv replaces that with your virtualenv name automatically.

**Homebrew / PEP 668:** If `pip install` fails with “externally-managed-environment”, you are not inside a virtualenv. Use the pyenv workflow above, or a one-off project venv: `python3 -m venv .venv && source .venv/bin/activate && pip install -e ".[dev]"` (`.venv/` is gitignored).

## Data flow

1. **Ingest** → `data/raw/` (GHCN daily CSV, Polygon aggregates JSON).
2. **Clean** → normalized Polars frames matching Pydantic schemas.
3. **Export** → `data/processed/*.parquet` for C++ or your alignment iterator (`python/scripts/export_for_cpp.py`).
4. **Align** (you) → iterator yielding `(prcp_mm, price_settle)` on trading days.
5. **MC** (you in C++) → thread pool + `MonteCarloEngine`; compare to Python `rainfall_grain.reference_mc`.

## Scripts

| Script | Purpose |
|--------|---------|
| `python -m rainfall_grain.scripts.fetch_all` | NOAA + futures download |
| `python -m rainfall_grain.scripts.export_for_cpp` | Write processed Parquet |
| `python -m rainfall_grain.scripts.generate_fixtures` | Tiny Parquet + golden MC JSON |
| `python -m rainfall_grain.scripts.export_json_schemas` | Regenerate `schemas/*.schema.json` |

Environment variables: `NOAA_CDO_TOKEN` (optional, for NOAA API rate limits), `POLYGON_API_KEY`, optional `FUTURES_VENDOR=polygon`.

## C++ library

```bash
cmake -S cpp -B cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build cpp/build
ctest --test-dir cpp/build
```

Targets: `rainfall_mc` (static lib), `rainfall_mc_cli` (stub CLI), `rainfall_mc_tests` (Catch2 via `FetchContent`; first configure needs network for the git clone).

## Schemas

JSON Schema mirrors Pydantic models in [`python/rainfall_grain/models.py`](python/rainfall_grain/models.py): weather observations, futures bars, aligned panel rows.

## Tests

```bash
pytest
```

## EDA

```bash
python -m rainfall_grain.eda.eda_report --fixtures
```

Requires `[dev]` (matplotlib, scipy).
