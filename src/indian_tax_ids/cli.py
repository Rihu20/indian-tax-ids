"""Command line interface: ``indian-tax-ids check <id>`` and ``indian-tax-ids bulk``."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional

from . import __version__
from .bulk import validate_file
from .validators import ID_TYPES, validate


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="indian-tax-ids",
        description="Validate Indian GSTIN, PAN, TAN, Udyam, IFSC and PIN codes.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    check = sub.add_parser("check", help="Validate one or more IDs")
    check.add_argument("ids", nargs="+", help="Identifier(s) to validate")
    check.add_argument("--type", choices=[t.lower() for t in ID_TYPES], help="Force ID type")
    check.add_argument("--json", action="store_true", help="Print JSON output")

    bulk = sub.add_parser("bulk", help="Validate a column in a CSV/Excel file")
    bulk.add_argument("file", help="Input .csv or .xlsx")
    bulk.add_argument("--column", required=True, help="Column header to validate")
    bulk.add_argument("--type", choices=[t.lower() for t in ID_TYPES], help="Force ID type")
    bulk.add_argument("--out", help="Report path (.csv or .xlsx)")
    bulk.add_argument("--sheet", help="Excel sheet name")
    bulk.add_argument("--only-errors", action="store_true", help="Report only invalid rows")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    """Entry point. Returns 0 when everything is valid, 1 otherwise, 2 on usage errors."""
    args = _build_parser().parse_args(argv)

    if args.command == "check":
        results = [validate(i, args.type) for i in args.ids]
        if args.json:
            print(json.dumps([r.to_dict() for r in results], indent=2, ensure_ascii=False))
        else:
            for r in results:
                mark = "VALID" if r.is_valid else "INVALID"
                print(f"{r.value}  [{r.id_type}]  {mark}")
                for key, val in r.details.items():
                    print(f"    {key}: {val}")
                for err in r.errors:
                    print(f"    error: {err}")
        return 0 if all(r.is_valid for r in results) else 1

    try:
        report = validate_file(
            args.file, args.column, args.type, args.out, args.sheet, args.only_errors
        )
    except (KeyError, ValueError, FileNotFoundError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(f"Checked {report.total} values: {report.valid} valid, {report.invalid} invalid")
    for row in report.errors[:20]:
        print(f"  row {row['row']}: {row['value']} -> {row['errors']}")
    if report.invalid > 20:
        print(f"  ... and {report.invalid - 20} more")
    if args.out:
        print(f"Report written to {args.out}")
    return 0 if report.invalid == 0 else 1


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
