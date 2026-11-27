import csv
import json

import pytest

from indian_tax_ids import validate_file, validate_values
from indian_tax_ids.cli import main

ROWS = [
    {"Party": "A", "GSTIN": "27AAPFU0939F1ZV"},
    {"Party": "B", "GSTIN": "27AAPFU0939F1ZX"},  # bad check digit
    {"Party": "C", "GSTIN": ""},  # blank -> skipped
    {"Party": "D", "GSTIN": "XX"},
]


@pytest.fixture
def csv_file(tmp_path):
    path = tmp_path / "parties.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["Party", "GSTIN"])
        w.writeheader()
        w.writerows(ROWS)
    return path


@pytest.fixture
def xlsx_file(tmp_path):
    from openpyxl import Workbook

    path = tmp_path / "parties.xlsx"
    wb = Workbook()
    ws = wb.active
    ws.append(["Party", "GSTIN"])
    for r in ROWS:
        ws.append([r["Party"], r["GSTIN"] or None])
    wb.save(path)
    return path


def test_validate_values_skips_blank():
    report = validate_values(["ABCPE1234F", "", None, "bad"], "PAN")
    assert report.total == 2
    assert report.valid == 1 and report.invalid == 1
    assert report.errors[0]["row"] == 5


def test_bulk_csv_with_report(csv_file, tmp_path):
    out = tmp_path / "report.csv"
    report = validate_file(csv_file, "gstin", "GSTIN", out)
    assert (report.total, report.valid, report.invalid) == (3, 1, 2)
    rows = list(csv.DictReader(out.open(encoding="utf-8")))
    assert len(rows) == 3
    assert rows[1]["row"] == "3" and "Check digit" in rows[1]["errors"]


def test_bulk_xlsx_with_xlsx_report(xlsx_file, tmp_path):
    from openpyxl import load_workbook

    out = tmp_path / "report.xlsx"
    report = validate_file(xlsx_file, "GSTIN", output=out, only_errors=True)
    assert report.invalid == 2
    wb = load_workbook(out)
    assert wb["Validation"].max_row == 3  # header + 2 errors
    assert wb["Summary"]["B1"].value == 3


def test_bulk_missing_column(csv_file):
    with pytest.raises(KeyError):
        validate_file(csv_file, "PAN")


def test_bulk_unsupported_ext(tmp_path):
    p = tmp_path / "x.json"
    p.write_text("{}")
    with pytest.raises(ValueError):
        validate_file(p, "a")


def test_cli_check_valid(capsys):
    assert main(["check", "27AAPFU0939F1ZV"]) == 0
    out = capsys.readouterr().out
    assert "VALID" in out and "Maharashtra" in out


def test_cli_check_invalid_json(capsys):
    assert main(["check", "ABCXE1234F", "--type", "pan", "--json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data[0]["is_valid"] is False


def test_cli_bulk(csv_file, tmp_path, capsys):
    out = tmp_path / "r.csv"
    assert main(["bulk", str(csv_file), "--column", "GSTIN", "--out", str(out)]) == 1
    assert "1 valid, 2 invalid" in capsys.readouterr().out
    assert out.exists()


def test_cli_bulk_bad_column(csv_file, capsys):
    assert main(["bulk", str(csv_file), "--column", "Nope"]) == 2
