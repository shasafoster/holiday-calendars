"""Generate deterministic CSV holiday schedules and JSON provenance metadata.

Usage:
    uv run export_holidays.py
    uv run export_holidays.py --first-year 2027 --last-year 2080
    uv run export_holidays.py --combine AUSY,AUME --combine AUSY,GBLO,USNY
"""

from __future__ import annotations

import argparse
import csv
import json
from collections.abc import Sequence
from pathlib import Path

import holidays

from calendars import (
    CALENDAR_SPECS,
    DEFAULT_FIRST_YEAR,
    DEFAULT_LAST_YEAR,
    build_combined_holidays,
    build_holidays,
    parse_codes,
)


def _write_atomic_csv(
    path: Path,
    first_year: int,
    last_year: int,
    code: str,
) -> int:
    """Write a single-centre CSV (date, weekday, holiday_name) and return row count."""
    holidays_map = build_holidays(code, first_year=first_year, last_year=last_year)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["date", "weekday", "holiday_name"])
        for day, name in holidays_map.items():
            writer.writerow([day.isoformat(), day.strftime("%A"), name])
    return len(holidays_map)


def _write_combined_csv(
    path: Path,
    codes: tuple[str, ...],
    first_year: int,
    last_year: int,
) -> int:
    """Write a multi-centre union CSV (date, weekday, holiday_name) and return row count."""
    holidays_map = build_combined_holidays(codes, first_year=first_year, last_year=last_year)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["date", "weekday", "holiday_name"])
        for day, name in holidays_map.items():
            writer.writerow([day.isoformat(), day.strftime("%A"), name])
    return len(holidays_map)


def export_all(
    output_dir: Path,
    *,
    first_year: int = DEFAULT_FIRST_YEAR,
    last_year: int = DEFAULT_LAST_YEAR,
    combinations: Sequence[str] = (),
) -> dict[str, int]:
    """Export all 17 atomic calendars, combined long-format CSV, optional unions, and metadata.json."""
    atomic_dir = output_dir / "atomic"
    atomic_dir.mkdir(parents=True, exist_ok=True)

    counts: dict[str, int] = {}
    all_rows: list[tuple[str, str, str, str, str]] = []
    metadata_calendars: list[dict[str, object]] = []

    for spec in CALENDAR_SPECS:
        atomic_path = atomic_dir / f"{spec.code}.csv"
        holidays_map = build_holidays(spec.code, first_year=first_year, last_year=last_year)
        counts[spec.code] = _write_atomic_csv(atomic_path, first_year, last_year, spec.code)
        for day, name in holidays_map.items():
            all_rows.append((spec.code, spec.name, day.isoformat(), day.strftime("%A"), name))
        metadata_calendars.append(
            {
                "code": spec.code,
                "name": spec.name,
                "country": spec.country,
                "currency": spec.currency,
                "role": str(spec.role),
                "authority": spec.authority,
                "verification_source": spec.verification_source,
                "verified_through": spec.verified_through,
                "projected_through": spec.projected_through,
                "holiday_count": counts[spec.code],
                "caveats": list(spec.caveats),
            }
        )

    all_csv_path = output_dir / "all_calendars.csv"
    with all_csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["calendar_code", "calendar_name", "date", "weekday", "holiday_name"])
        writer.writerows(all_rows)

    if combinations:
        combined_dir = output_dir / "combined"
        combined_dir.mkdir(parents=True, exist_ok=True)
        for combo_spec in combinations:
            codes = parse_codes(combo_spec)
            label = "_".join(codes)
            combo_path = combined_dir / f"{label}.csv"
            counts[",".join(codes)] = _write_combined_csv(combo_path, codes, first_year, last_year)

    metadata = {
        "holidays_package_version": holidays.__version__,
        "first_year": first_year,
        "last_year": last_year,
        "calendar_count": len(CALENDAR_SPECS),
        "calendars": metadata_calendars,
    }
    metadata_path = output_dir / "metadata.json"
    metadata_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return counts


def main(argv: Sequence[str] | None = None) -> int:
    """CLI entrypoint."""
    parser = argparse.ArgumentParser(description="Export audited FpML holiday schedules to CSV and JSON.")
    parser.add_argument(
        "--first-year",
        type=int,
        default=DEFAULT_FIRST_YEAR,
        help=f"First calendar year to export (default: {DEFAULT_FIRST_YEAR}).",
    )
    parser.add_argument(
        "--last-year",
        type=int,
        default=DEFAULT_LAST_YEAR,
        help=f"Last calendar year to export (default: {DEFAULT_LAST_YEAR}).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("output"),
        help="Directory to write CSV and metadata files (default: output).",
    )
    parser.add_argument(
        "--combine",
        action="append",
        default=[],
        help="Optional comma-separated FpML codes to export as a union CSV (repeatable, e.g. --combine AUSY,AUME).",
    )
    args = parser.parse_args(argv)

    counts = export_all(
        args.output_dir,
        first_year=args.first_year,
        last_year=args.last_year,
        combinations=args.combine,
    )
    print(
        f"Exported {len(CALENDAR_SPECS)} atomic calendars "
        f"({args.first_year}-{args.last_year}, holidays=={holidays.__version__}) to {args.output_dir}"
    )
    for code, count in counts.items():
        print(f"  {code}: {count} weekday holidays")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
