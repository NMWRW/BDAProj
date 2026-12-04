# Agent guide

Read [project-overview.md](project-overview.md) for the research question, current results, and remaining work. Check Git status before editing. This project has ongoing notebook and acquisition work in the checkout.

## Where to work

| Path | Role |
| --- | --- |
| [scripts/acquire_sec.py](scripts/acquire_sec.py) | Downloads EDGAR primary filings and writes provenance manifests. |
| [scripts/get_files_stocks.py](scripts/get_files_stocks.py) | Downloads filings and prices for the [pilot](scripts/Company.csv) or [expanded cohort](scripts/companies_expanded.csv). `--reports` caps the combined total across selected forms. |
| [scripts/stock_extraction.py](scripts/stock_extraction.py) | Reads a manifest, fetches Twelve Data prices, and records price coverage by accession alongside the daily and fiscal-period reports. |
| [scripts/parse_sections.py](scripts/parse_sections.py) | Form-aware HTML parser used by the notebook. Review the source filing when changing heading or table heuristics. |
| [project.ipynb](project.ipynb) | Runnable analysis notebook. Use this exact filename in commands. |
| [tests/](tests/) | Offline acquisition and batch coverage tests. |

## Run and verify

Run commands from the repository root. Use the saved data in `data/sec/` for offline work. Live downloads use `SEC_USER_AGENT` for the project name and contact email and `TWELVE_DATA_API_KEY` for stock prices. Keep credentials in the environment. [Acquisition setup](README.md)

The notebook uses the **Python (BDAProj)** kernel. Create `.venv` under Python 3.12 and install the pinned packages and kernel. With JupyterLab available, launch it with the project kernel path.

```bash
uv venv --python 3.12
uv pip sync --python .venv/bin/python requirements.txt
.venv/bin/python -m ipykernel install --prefix .venv --name bdaproj --display-name 'Python (BDAProj)'
JUPYTER_PATH="$PWD/.venv/share/jupyter" jupyter lab project.ipynb
```

After an analysis change, run all notebook cells with local data. Check extraction counts, model split dates, and chart rendering. Keep Markdown and comments focused on what each step does, why it matters, and how to read the result.

```bash
.venv/bin/python -m unittest discover -s tests -v
```

## Data and evaluation conventions

- Use completed manifests under the selected cohort directory, which defaults to `data/sec`. Set `BDA_SEC_DATA_DIR` for a separate cohort. Deduplicate filings by accession. Daily prices live in `Stock Report/historical_stock_data.json` beside the manifest. A complete SEC manifest can exist before stock data is saved. Keep raw downloads in the Git-ignored data directory.
- Join filings to daily prices by CIK and date. Use the **report date** to match fiscal periods and the **filing date** to determine when the text became public.
- Match both form and part when extracting. MD&A is 10-K Part II Item 7 or 10-Q Part I Item 2. Risk Factors is 10-K Part I Item 1A or 10-Q Part II Item 1A. Keep short quarterly references visible for review.
- The volatility label uses 21 recorded closes strictly after filing to calculate 20 log returns. Keep training outcome windows before the holdout cutoff. Fit TF-IDF vocabulary and weights only on training text for evaluation, and use the same filings for each model comparison.
