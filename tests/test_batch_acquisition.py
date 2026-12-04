"""Exercise the expanded cohort workflow against offline SEC and price responses."""
import contextlib
from datetime import date, timedelta
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from scripts import acquire_sec, get_files_stocks, stock_extraction


CIK = "0000320193"


def filing(sequence, filing_date, form="10-K"):
    return {"form": form, "filingDate": filing_date, "reportDate": f"{int(filing_date[:4]) - 1}-12-31",
            "accessionNumber": f"{CIK}-{filing_date[2:4]}-{sequence:06}",
            "primaryDocument": f"filing-{sequence}.htm"}


class BatchAcquisitionTests(unittest.TestCase):
    def test_annual_batch_reuses_filings_and_checks_fixed_price_windows(self):
        selected = [filing(1, "2024-01-26"), filing(2, "2025-01-24")]
        filings = [*selected, filing(3, "2025-01-24", "10-Q"), filing(4, "2026-01-30")]
        submissions = {"cik": int(CIK), "name": "APPLE INC", "filings": {
            "recent": {key: [row[key] for row in filings] for key in filings[0]}, "files": []}}
        sec_data = {f"https://data.sec.gov/submissions/CIK{CIK}.json": json.dumps(submissions).encode(),
                    **{acquire_sec.archive_url(CIK, row): b"<html>Test filing</html>" for row in selected}}

        def price_response(url, *, params, headers, timeout):
            self.assertEqual(params["symbol"], "AAPL")
            self.assertEqual(params["adjust"], "splits")
            self.assertNotIn("apikey", params)
            start = date.fromisoformat(params["start_date"])
            end = date.fromisoformat(params["end_date"])
            days = (start + timedelta(days=offset) for offset in range((end - start).days + 1))
            response = Mock()
            response.json.return_value = {"values": [{"datetime": day.isoformat(), "close": "100"}
                                                     for day in days if day.weekday() < 5]}
            return response

        with (tempfile.TemporaryDirectory() as folder,
              patch.dict("os.environ", {"SEC_USER_AGENT": "BDA tests contact@example.com",
                                        "TWELVE_DATA_API_KEY": "test-key"}),
              patch.object(acquire_sec.SecClient, "get", side_effect=sec_data.__getitem__) as sec_get,
              patch.object(stock_extraction.requests, "get", side_effect=price_response) as price_get,
              contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO())):
            output = Path(folder)
            companies = output / "companies.csv"
            companies.write_text(f"ticker,cik\nAAPL,{CIK}\n", encoding="utf-8")
            args = [str(companies), "--forms", "10-K", "--from-date", "2024-01-01",
                    "--as-of", "2025-02-28", "--output", str(output), "--resume"]
            self.assertEqual(get_files_stocks.main([*args, "--prices-through", "2025-01-31"]), 1)
            manifests = list(output.glob("CIK*/*/manifest.json"))
            self.assertEqual(len(manifests), 1)
            manifest = json.loads(manifests[0].read_text())
            self.assertEqual(manifest["selected_accessions"], [row["accessionNumber"] for row in selected])
            report_path = manifests[0].parent / "Stock Report" / "reporting_dates.json"
            report = json.loads(report_path.read_text())
            self.assertEqual(report["post_filing_windows"][1]["status"], "fewer_than_21_closes")

            fixed = [*args, "--prices-through", "2025-03-31"]
            self.assertEqual(get_files_stocks.main(fixed), 0)
            self.assertEqual(get_files_stocks.main(fixed), 0)
            self.assertEqual(sec_get.call_count, 3)
            self.assertEqual(price_get.call_count, 2)
            report = json.loads(report_path.read_text())
            record = report["post_filing_windows"][1]
            self.assertEqual(record["first_close_date"], "2025-01-27")
            self.assertEqual(record["last_close_date"], "2025-02-24")
            self.assertEqual(record["recorded_closes"], 21)
            history = report_path.with_name("historical_stock_data.json").read_bytes()
            self.assertEqual(report["stock_data_sha256"], hashlib.sha256(history).hexdigest())

    def test_invalid_close_inside_first_window_cannot_be_skipped(self):
        start = date(2025, 1, 1)
        stock = [{"date": (start + timedelta(days=offset)).isoformat(), "close": "100"}
                 for offset in range(23)]
        stock[1]["close"] = "NaN"
        result, = stock_extraction.post_filing_coverage([filing(1, start.isoformat())], stock)
        self.assertEqual(result["status"], "invalid_close")
        self.assertEqual(result["valid_closes"], 20)

    def test_unbounded_batch_keeps_legacy_combined_cap(self):
        batch = get_files_stocks.parse_arguments(["companies.csv"])
        with patch.dict("os.environ", {"SEC_USER_AGENT": "BDA tests contact@example.com"}):
            args = get_files_stocks.filing_arguments(batch, "AAPL", "")
        self.assertEqual(args.limit_per_form, 20)
        self.assertTrue(args.combined)
