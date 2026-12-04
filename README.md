# COSC760FinancialRiskUsingNLP

Determining financial risk using NLP on EDGAR documents.

## Step 1: Acquire SEC filings

Requires Python 3.10 or newer. The acquisition command uses only Python's standard
library; no installation or API key is needed. Run commands from the repository root.

Set a User-Agent identifying this project and your real contact email:

```bash
export SEC_USER_AGENT="BDA SEC NLP Research your.name@example.com"
python3 scripts/acquire_sec.py --ticker AAPL --forms 10-K --limit-per-form 1
```

Replace the example contact before running. You can pass `--user-agent` instead of
setting the environment variable. The original `test.py` is an independent prototype;
it is not required by the acquisition command.

Use a CIK if you already know the company's SEC identifier. Specify both `--cik`
and `--ticker` to pin the EDGAR identity and the price symbol independently.
With a single identifier, the other is resolved through the SEC's current ticker
list. [SEC ticker and CIK associations](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data)

```bash
python3 scripts/acquire_sec.py --cik 320193 --forms 10-K 10-Q --limit-per-form 3
```

Without `--forms`, the command requests the latest one each of 10-K, 10-Q and 8-K.
Forms match exactly: add `10-K/A` explicitly if amendments are needed. A limit is
an upper bound per form; shortfalls appear as warnings in the manifest and console.

### Historical filings and explicit accessions

By default, selection searches only the recent submissions block. For older
filings, add `--include-history`; this fetches the SEC's additional submissions
blocks, skipping blocks outside the requested filing-date range.

```bash
python3 scripts/acquire_sec.py --ticker AAPL --forms 10-K \
  --from-date 2020-01-01 --as-of 2025-12-31 \
  --include-history --limit-per-form 6
```

Dates are inclusive **filing dates**, not report-period dates. An as-of cutoff
filters today's filing metadata; it is not a historical snapshot of that metadata.
The command selects the most recent matching filings within the range, up to the
limit. Use `--all-matching` with both dates to remove the cap.

Use `--accession 0000320193-25-000079` for an exact filing; repeat the option for
multiple accessions. Accessions override forms and limits and cannot be combined
with date filters. Add `--include-history` if the accession is outside recent
submissions. An accession absent from searched history causes a failure.

### Saved data

Each run creates a separate folder under:

```text
data/sec/CIK<10-digit-CIK>/<UTC-timestamp>-<unique-id>/
  submissions_CIK<CIK>.json
  CIK<CIK>-submissions-001.json       # only when historical blocks are fetched
  <accession>_<primary-document>     # original primary filing bytes
  companyfacts_CIK<CIK>.json         # only with --companyfacts
  manifest.json
```

Use `--output /path/to/folder` to choose a different base directory. Generated SEC
data is ignored by Git. Repeated runs create new folders and download fresh copies.

The manifest records company identity, selection settings, original source URLs,
filing and report dates, byte counts and SHA-256 hashes. Its status is `complete`
only after all selected files and any requested companyfacts have been saved.
A failed or interrupted run retains completed files and a `failed` manifest with
an error and the planned accessions (when selection completed). A forcibly killed
process may leave `in_progress` or `.part` files. Treat only `complete` manifests
as ready for the next pipeline step. Restart with the same arguments to create a
new run; partial runs are not automatically resumed.

Add `--companyfacts` to save the SEC's aggregated XBRL facts separately. It is
optional because acquiring filing text does not require structured financial facts.

This step downloads primary HTML, text or XML documents with simple filenames.
It does not download exhibits, attachments, PDFs or transformed document paths,
extract clean text, or classify risk. In particular, an 8-K's earnings release may
be in Exhibit 99.1 and is not acquired here. Original markup is preserved for a
subsequent text-extraction step.

### SEC access and failures

The client spaces requests at 0.2 seconds by default (at most five per second for
one process), sends the supplied User-Agent, and retries temporary network errors
and HTTP 429/5xx responses up to four attempts. HTTP 403 stops immediately; check
your contact identity and retry later. Do not run concurrent collectors that
collectively exceed the SEC's rate limit. Use `--min-interval 0.5` to slow requests.
Ticker lookup and filing downloads use `www.sec.gov`, which can reject requests
even when `data.sec.gov` metadata works. Using a CIK avoids ticker lookup but does
not bypass archive access restrictions.

The manifest path is printed even when a run fails after its output folder was
created. Validation and ticker-lookup failures happen before a run folder exists.

References: [SEC API documentation](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
and [SEC access guidance](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data).

## Verification

The offline test suite checks selection, history pagination, ticker lookup,
validation, provenance hashes, retry handling, and partial-run failures:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

## Step 2: Acquire stock data

The batch script downloads SEC filings and split-adjusted daily U.S. equity
prices from Twelve Data. It saves the daily series and `reporting_dates.json`
in `Stock Report/` beside each manifest. The latter records the price request
dates, the daily file's SHA-256 hash, and coverage by filing accession. Each
complete window has 21 positive, finite closes strictly after the filing date.
[Twelve Data time-series documentation](https://twelvedata.com/docs/market-data/time-series)

From the repository root, install the pinned acquisition and notebook packages
with Python 3.12.

```bash
uv venv --python 3.12
uv pip sync --python .venv/bin/python requirements.txt
```

Set `SEC_USER_AGENT` with your real contact email as shown in Step 1, then enter
your Twelve Data API key at the prompt.

```bash
read -rsp 'Twelve Data API key: ' TWELVE_DATA_API_KEY
echo
export TWELVE_DATA_API_KEY
```

### Expanded annual cohort

[`scripts/companies_expanded.csv`](scripts/companies_expanded.csv) fixes 40
issuers by ticker and CIK, with five in each of eight sectors. The command below
selects every 10-K filed from 2018 through 2025 and requests prices through
February 28, 2026. The target is about 320 filings. The cohort represents
selected established U.S.-listed companies.

```bash
.venv/bin/python scripts/get_files_stocks.py scripts/companies_expanded.csv \
  --forms 10-K --from-date 2018-01-01 --as-of 2025-12-31 \
  --prices-through 2026-02-28 --output data/sec/expanded-10k --resume
```

Run the same command again after a failed download. `--resume` verifies and
reuses completed SEC manifests for the same selection and verified prices for
the same fixed end date. The batch prints incomplete windows by accession and
exits nonzero if an issuer fails or any window is incomplete. To retry prices
for one completed SEC run, pass its manifest path and `--prices-through` to
`scripts/stock_extraction.py`.

Use a separate output folder if you include quarterlies with `--forms 10-K 10-Q`
or change the date range. Save the manifests and daily price files to replay
the exact inputs from a run. The manifests retain the selected accessions and
filing hashes, and later requests can reflect provider revisions.

For the original pilot recipe, run the batch with `scripts/Company.csv` and no
date flags. It selects up to 20 filings per issuer across both forms. A custom
CSV needs a `ticker` column and can include `cik`. Supplying both filing dates
selects all matches unless you set a combined cap with `--reports`.

### Run the analysis

```bash
.venv/bin/python -m ipykernel install --prefix .venv --name bdaproj --display-name 'Python (BDAProj)'
BDA_SEC_DATA_DIR=data/sec/expanded-10k JUPYTER_PATH="$PWD/.venv/share/jupyter" \
  uvx --from jupyterlab jupyter-lab project.ipynb
```

Select **Python (BDAProj)** and run all cells from the repository root. The
notebook uses `data/sec` by default for the pilot.

The main experiment compares paragraph changes in consecutive fiscal years of
10-Ks. It uses the same filing pairs, chronological holdouts, and Ridge settings
for recent volatility alone, recent volatility with TF-IDF change features, and
recent volatility with Sentence-BERT change features. The notebook reviews
quarterly Risk Factors during extraction coverage and presents the earlier
whole-section forecast before the paragraph experiment.

The first eligible run downloads a pinned public `all-MiniLM-L6-v2` ONNX model
and tokenizer into `data/models` (about 91 MB). Allow time for CPU encoding.
The notebook can run offline after caching the model and saving the filing and
price data. [Model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2)
