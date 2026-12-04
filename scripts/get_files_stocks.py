"""Acquire a cohort's SEC filings and daily prices from the repository root."""

import argparse
from collections import Counter
import csv
from datetime import date
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __package__:
    from . import acquire_sec, stock_extraction
else:
    import acquire_sec
    import stock_extraction


FORMS = ("10-K", "10-Q")
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "data/sec"


def parse_arguments(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("companies", type=Path, help="CSV with ticker and optional SEC CIK columns")
    parser.add_argument("--forms", nargs="+", choices=FORMS, default=list(FORMS))
    parser.add_argument("--from-date", help="Inclusive filing-date lower bound (YYYY-MM-DD)")
    parser.add_argument("--as-of", help="Inclusive filing-date upper bound (YYYY-MM-DD)")
    parser.add_argument("--reports", type=int,
                        help="Combined cap per issuer. Defaults to 20 without a complete date range.")
    parser.add_argument("--prices-through", type=date.fromisoformat,
                        help="Inclusive final price date (YYYY-MM-DD)")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT,
                        help="Destination for this cohort's manifests and prices")
    parser.add_argument("--min-interval", type=float, default=0.2,
                        help="Minimum seconds between SEC requests")
    parser.add_argument("--resume", action="store_true",
                        help="Reuse matching complete SEC runs and verified coverage at a fixed price date")
    return parser.parse_args(argv)


def read_companies(path):
    companies = {}
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if "ticker" not in (reader.fieldnames or ()):
            raise ValueError("Company CSV must contain a 'ticker' column")
        for row in reader:
            ticker = (row.get("ticker") or "").strip().upper()
            cik = (row.get("cik") or "").strip()
            if not ticker and not cik:
                continue
            if not ticker:
                raise ValueError(f"Missing ticker on CSV line {reader.line_num}")
            if cik:
                if not cik.isascii() or not cik.isdecimal() or len(cik) > 10 or int(cik) == 0:
                    raise ValueError(f"Invalid CIK on CSV line {reader.line_num}")
                cik = cik.zfill(10)
            if ticker in companies and companies[ticker] != cik:
                raise ValueError(f"Conflicting CIKs for {ticker}")
            companies[ticker] = cik
    if not companies:
        raise ValueError("No valid company tickers found in the CSV file")
    ciks = [cik for cik in companies.values() if cik]
    if len(ciks) != len(set(ciks)):
        raise ValueError("Use one ticker per CIK in the company CSV")
    return companies


def filing_arguments(batch, ticker, cik):
    argv = ["--ticker", ticker, "--forms", *dict.fromkeys(batch.forms),
            "--include-history", "--min-interval", str(batch.min_interval), "--output", str(batch.output)]
    if cik:
        argv.extend(["--cik", cik])
    if batch.from_date:
        argv.extend(["--from-date", batch.from_date])
    if batch.as_of:
        argv.extend(["--as-of", batch.as_of])
    if batch.reports is None and batch.from_date and batch.as_of:
        argv.append("--all-matching")
    else:
        argv.extend(["--limit-per-form", str(20 if batch.reports is None else batch.reports)])
    args = acquire_sec.arguments(argv)
    args.combined = True
    acquire_sec.validate(args)
    return args


def reusable_manifest(args):
    expected = {"forms": args.forms, "limit_per_form": args.limit_per_form,
                "accessions": [], "from_date": args.from_date, "as_of": args.as_of,
                "include_history": args.include_history, "combined": args.combined}
    directory = f"CIK{args.cik}" if args.cik else "CIK*"
    for path in sorted(args.output.expanduser().glob(f"{directory}/*/manifest.json"), reverse=True):
        try:
            manifest = json.loads(path.read_text(encoding="utf-8"))
            if (manifest.get("status") == "complete" and manifest.get("ticker") == args.ticker
                    and (not args.cik or manifest.get("cik") == args.cik)
                    and manifest.get("selection") == expected and manifest.get("filings")
                    and all(sha256((path.parent / row["file"]).read_bytes()).hexdigest() == row["sha256"]
                            for row in manifest["filings"])):
                return path
        except (OSError, ValueError, KeyError):
            continue
    return None


def reusable_prices(manifest_path, prices_through):
    if prices_through is None:
        return None
    folder = manifest_path.parent / "Stock Report"
    try:
        report = json.loads((folder / "reporting_dates.json").read_text(encoding="utf-8"))
        if (report.get("stock_data_end") == prices_through.isoformat()
                and report.get("stock_data_provider") == stock_extraction.PRICE_PROVIDER
                and report.get("stock_data_adjustment") == stock_extraction.PRICE_ADJUSTMENT
                and report.get("post_filing_windows")
                and all(row["status"] == "complete" for row in report["post_filing_windows"])
                and report.get("stock_data_sha256") == sha256((folder / "historical_stock_data.json").read_bytes()).hexdigest()):
            return report
    except (OSError, ValueError, KeyError):
        pass
    return None


def main(argv=None):
    batch = parse_arguments(argv)
    try:
        companies = read_companies(batch.companies)
        selections = [filing_arguments(batch, ticker, cik) for ticker, cik in companies.items()]
        if not os.environ.get("TWELVE_DATA_API_KEY"):
            raise ValueError("Set TWELVE_DATA_API_KEY before acquiring prices")
    except (OSError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    sec_client = acquire_sec.SecClient(selections[0].user_agent, batch.min_interval)
    complete = 0
    for index, args in enumerate(selections, start=1):
        print(f"\nIssuer {index}/{len(selections)} — {args.ticker}", flush=True)
        try:
            manifest = reusable_manifest(args) if batch.resume else None
            if manifest is None:
                manifest = acquire_sec.acquire(args, client=sec_client)
            else:
                print(f"Reusing SEC manifest {manifest}")

            report = reusable_prices(manifest, batch.prices_through) if batch.resume else None
            if report is None:
                report = stock_extraction.process_stock_data(manifest, prices_through=batch.prices_through)
            else:
                print(f"Reusing verified prices through {batch.prices_through}")
            coverage = report["post_filing_windows"]
            counts = Counter(row["form"] for row in coverage)
            incomplete = [row for row in coverage if row["status"] != "complete"]
            print(f"{args.ticker} {dict(counts)}. {len(coverage) - len(incomplete)}/{len(coverage)} complete windows.")
            for row in incomplete:
                print(f"  {row['accession']}: {row['status']}", file=sys.stderr)
            if not incomplete:
                complete += 1
        except Exception as error:
            print(f"{args.ticker}: {error}", file=sys.stderr)

    print(f"\nCompleted filing and price coverage for {complete}/{len(selections)} issuers.")
    return int(complete != len(selections))


if __name__ == "__main__":
    raise SystemExit(main())
