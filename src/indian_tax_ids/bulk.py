"""Bulk-validate a column of a CSV or Excel file and write an error report."""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Union

from .validators import ValidationResult, validate

PathLike = Union[str, Path]

REPORT_COLUMNS = ["row", "value", "id_type", "is_valid", "errors", "details"]


@dataclass
class BulkReport:
    """Summary of a bulk validation run."""

    rows: List[Dict[str, Any]] = field(default_factory=list)

    @property
    def total(self) -> int:
        return len(self.rows)

    @property
    def valid(self) -> int:
        return sum(1 for r in self.rows if r["is_valid"])

    @property
    def invalid(self) -> int:
        return self.total - self.valid

    @property
    def errors(self) -> List[Dict[str, Any]]:
        """Only the invalid rows."""
        return [r for r in self.rows if not r["is_valid"]]


def _read_rows(path: Path, sheet: Optional[str]) -> List[Dict[str, Any]]:
    suffix = path.suffix.lower()
    if suffix in (".csv", ".txt"):
        with path.open(newline="", encoding="utf-8-sig") as handle:
            return list(csv.DictReader(handle))
    if suffix in (".xlsx", ".xlsm"):
        try:
            from openpyxl import load_workbook
        except ImportError as exc:  # pragma: no cover - depends on env
            raise ImportError(
                "Reading Excel needs openpyxl: pip install 'indian-tax-ids[excel]'"
            ) from exc
        wb = load_workbook(path, read_only=True, data_only=True)
        ws = wb[sheet] if sheet else wb.active
        values = list(ws.iter_rows(values_only=True))
        wb.close()
        if not values:
            return []
        header = ["" if h is None else str(h).strip() for h in values[0]]
        return [dict(zip(header, row)) for row in values[1:]]
    raise ValueError(f"Unsupported file type '{suffix}'. Use .csv or .xlsx")


def validate_values(values: Iterable[Any], id_type: Optional[str] = None, start_row: int = 2) -> BulkReport:
    """Validate an iterable of values. ``start_row`` is the spreadsheet row of the first value."""
    report = BulkReport()
    for offset, value in enumerate(values):
        if value is None or str(value).strip() == "":
            continue  # blank cells are skipped, not reported
        res: ValidationResult = validate(value, id_type)
        report.rows.append(
            {
                "row": start_row + offset,
                "value": res.value,
                "id_type": res.id_type,
                "is_valid": res.is_valid,
                "errors": "; ".join(res.errors),
                "details": ", ".join(f"{k}={v}" for k, v in res.details.items()),
            }
        )
    return report


def validate_file(
    path: PathLike,
    column: str,
    id_type: Optional[str] = None,
    output: Optional[PathLike] = None,
    sheet: Optional[str] = None,
    only_errors: bool = False,
) -> BulkReport:
    """Validate every value in ``column`` of a CSV/Excel file.

    Args:
        path: Input ``.csv`` or ``.xlsx`` file. First row must be headers.
        column: Header name of the column to check (case-insensitive).
        id_type: Force an ID type; auto-detected per value if omitted.
        output: Optional report path (``.csv`` or ``.xlsx``).
        sheet: Excel sheet name (default: active sheet).
        only_errors: Write only invalid rows to the report.

    Raises:
        KeyError: if the column is not found.
    """
    src = Path(path)
    rows = _read_rows(src, sheet)
    headers = list(rows[0].keys()) if rows else []
    match = next((h for h in headers if h and h.strip().lower() == column.strip().lower()), None)
    if match is None:
        raise KeyError(f"Column '{column}' not found. Available: {headers}")
    report = validate_values((r.get(match) for r in rows), id_type)
    if output:
        write_report(report, output, only_errors=only_errors)
    return report


def write_report(report: BulkReport, output: PathLike, only_errors: bool = False) -> Path:
    """Write the report to ``.csv`` or ``.xlsx`` and return the path."""
    out = Path(output)
    rows = report.errors if only_errors else report.rows
    if out.suffix.lower() == ".xlsx":
        from openpyxl import Workbook
        from openpyxl.styles import Font, PatternFill

        wb = Workbook()
        ws = wb.active
        ws.title = "Validation"
        ws.append(REPORT_COLUMNS)
        for cell in ws[1]:
            cell.font = Font(bold=True)
        red = PatternFill("solid", fgColor="FFC7CE")
        for r in rows:
            ws.append([r[c] for c in REPORT_COLUMNS])
            if not r["is_valid"]:
                for cell in ws[ws.max_row]:
                    cell.fill = red
        summary = wb.create_sheet("Summary")
        summary.append(["Total", report.total])
        summary.append(["Valid", report.valid])
        summary.append(["Invalid", report.invalid])
        wb.save(out)
    else:
        with out.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=REPORT_COLUMNS)
            writer.writeheader()
            writer.writerows(rows)
    return out
