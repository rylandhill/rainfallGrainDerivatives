# Rainfall–grain derivative engine (hybrid Python / C++)

Python handles ingestion, **water-year feature engineering** (weighted rainfall index), hedge statistics, and reference Monte Carlo. C++ handles **ratio-adjusted futures stitching** (`ContractManager`), **hand-built parsers**, **SIMD-oriented** path simulation, **arena** allocation, and a **thread-pooled** Monte Carlo engine.

**Model (v2):** **Rainfall Floor** with **linear payout**:

\[
\text{Payout} = \max(0,\, K - A) \times \text{TickSize}
\]

where \(A\) is the realized **weighted rainfall index** (see [ARCHITECTURE.md](ARCHITECTURE.md)). The MC engine targets **≥ 100,000** paths of this payoff.

**Docs:** [ARCHITECTURE.md](ARCHITECTURE.md) (roll logic, weights, hedge, C++ priorities) · [NEXT_STEPS.md](NEXT_STEPS.md) (ordered roadmap) · [notes.md](notes.md) (short bullets)

---

## Python environment

Use a project-local venv at **`.venv/`** (gitignored). **One time** from the repo root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -U pip
python3 -m pip install -e ".[dev]"
```

**Whenever you work here:** `cd` into the repo, then `source .venv/bin/activate`. Use `deactivate` (or a new shell) when you switch to something else.

If `pip` is missing from your PATH, use `python3 -m pip` after activating.

**Cursor / VS Code:** **Python: Select Interpreter** → `.venv/bin/python` (see [`.vscode/settings.json`](.vscode/settings.json)).

**pyenv:** If you prefer a pyenv virtualenv instead, see [`.python-version`](.python-version) and use `pyenv virtualenv` + `pyenv local` as usual, then `pip install -e ".[dev]"` inside that env.

**PEP 668:** Install only inside a venv, not system Python.

---

## Data flow

1. **Ingest** → `data/raw/` (GHCN daily CSV, Nasdaq Data Link / CHRIS futures JSON).
2. **Clean** → normalized Polars frames matching Pydantic schemas.
3. **Feature engineering (planned)** → **weighted rainfall index** \(A\) (July pollination + October water-year weights); see [ARCHITECTURE.md](ARCHITECTURE.md) §3.
4. **Export** → `data/processed/*.parquet` for C++ (`export_for_cpp.py`).
5. **Align + roll (C++)** → `ContractManager` builds **ratio-adjusted** continuous futures; align with daily rain on trading days.
6. **MC (C++)** → `SimulationEngine` + thread pool + arena; payoff uses **TickSize** and strike \(K\).

---

## Scripts

| Script | Purpose |
|--------|---------|
| `python -m rainfall_grain.scripts.fetch_all` | NOAA + futures download |
| `python -m rainfall_grain.scripts.export_for_cpp` | Write processed Parquet |
| `python -m rainfall_grain.scripts.generate_fixtures` | Tiny Parquet + golden MC JSON |
| `python -m rainfall_grain.scripts.export_json_schemas` | Regenerate `schemas/*.schema.json` |

Environment variables: `NOAA_CDO_TOKEN` (optional, NOAA rate limits), **`NASDAQ_DATA_LINK_API_KEY`** (or **`QUANDL_API_KEY`**), optional **`NASDAQ_DATALINK_DATABASE`** (default `CHRIS`), **`NASDAQ_DATALINK_CODE`** (default `CME_ZC1` = CBOT corn continuous #1), **`FUTURES_SYMBOL`** (short label for `FuturesBar.symbol`, default `ZC`).

---

## C++ library

```bash
cmake -S cpp -B cpp/build -DCMAKE_BUILD_TYPE=Release
cmake --build cpp/build
ctest --test-dir cpp/build
```

Targets: `rainfall_mc` (static lib), `rainfall_mc_cli` (stub CLI), `rainfall_mc_tests` (Catch2 via `FetchContent`; first configure needs network for the git clone).

**Implementation priority:** `ContractManager` (multi-CSV roll) → thread-pooled `SimulationEngine` (100k+ paths, SIMD-friendly loops) → arena allocation for path batches. See [NEXT_STEPS.md](NEXT_STEPS.md).

---

## Schemas

JSON Schema mirrors Pydantic models in [`python/rainfall_grain/models.py`](python/rainfall_grain/models.py): weather observations, futures bars, aligned panel rows.

---

## Tests

```bash
pytest
```

---

## EDA

```bash
python -m rainfall_grain.eda.eda_report --fixtures
```

Requires `[dev]` (matplotlib, scipy).
