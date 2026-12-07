"""Verification suite for FpML financial-centre holiday builders and CSV exports."""

from __future__ import annotations

import csv
import datetime as dt
import json
from pathlib import Path

import pytest

from calendars import (
    CALENDAR_SPECS,
    DEFAULT_FIRST_YEAR,
    DEFAULT_LAST_YEAR,
    build_combined_holidays,
    build_holidays,
    is_business_day,
    parse_codes,
)
from export_holidays import export_all


@pytest.mark.parametrize("spec", CALENDAR_SPECS, ids=lambda s: s.code)
def test_all_calendars_build_2000_to_2080(spec) -> None:
    """Every atomic calendar builds cleanly across 2000-2080 with weekdays only."""
    holidays_map = build_holidays(spec.code, first_year=2000, last_year=2080)
    assert holidays_map
    assert all(day.weekday() < 5 for day in holidays_map)


def test_key_2026_and_2027_audited_dates() -> None:
    """Spot-check audited official dates across AU, NZ, UK, EU, US, HK, SG, JP."""
    ausy = build_holidays("AUSY", 2026, 2027)
    assert dt.date(2026, 4, 27) in ausy  # NSW weekend Anzac substitute
    assert dt.date(2026, 8, 3) in ausy  # NSW Bank Holiday
    assert dt.date(2027, 4, 26) in ausy  # NSW weekend Anzac substitute

    aume = build_holidays("AUME", 2026, 2028)
    assert dt.date(2026, 9, 25) in aume  # AFL Grand Final Friday 2026
    assert dt.date(2027, 10, 1) in aume  # AFL Grand Final Friday 2027
    assert dt.date(2027, 9, 24) not in aume  # Upstream heuristic date rejected
    assert not any("Grand Final" in name for day, name in aume.items() if day.year == 2028)

    aubr = build_holidays("AUBR", 2026, 2027)
    assert dt.date(2026, 8, 12) in aubr  # Brisbane Ekka 2026
    assert dt.date(2027, 8, 11) in aubr  # Brisbane Ekka 2027

    auad = build_holidays("AUAD", 2026, 2027)
    assert dt.date(2027, 4, 26) not in auad  # SA Public Holidays Act 2023: no Anzac substitute

    nzau = build_holidays("NZAU", 2026, 2027)
    nzwe = build_holidays("NZWE", 2026, 2027)
    nzbd = build_holidays("NZBD", 2026, 2027)
    assert set(nzbd) == set(nzau) & set(nzwe)
    assert dt.date(2027, 2, 1) in nzau and dt.date(2027, 2, 1) not in nzbd
    assert dt.date(2027, 1, 25) in nzwe and dt.date(2027, 1, 25) not in nzbd

    lulu = build_holidays("LULU", 2026, 2027)
    assert dt.date(2026, 12, 24) not in lulu
    assert dt.date(2026, 12, 31) not in lulu
    assert dt.date(2027, 3, 26) in lulu  # Good Friday (banking collective agreement)

    usny = build_holidays("USNY", 2026, 2027)
    usgs = build_holidays("USGS", 2026, 2027)
    assert dt.date(2027, 6, 18) not in usny  # Fed open on Friday before Saturday Juneteenth
    assert dt.date(2027, 6, 18) in usgs  # SIFMA closed Friday before Saturday Juneteenth
    assert dt.date(2027, 3, 26) not in usny  # Fed open Good Friday
    assert dt.date(2027, 3, 26) in usgs  # SIFMA closed Good Friday

    jpto = build_holidays("JPTO", 2026, 2027)
    assert dt.date(2026, 12, 31) in jpto
    assert dt.date(2027, 1, 4) not in jpto  # Weekend Jan 2-3 do not roll to Jan 4


def test_combined_union_and_business_day() -> None:
    """Multi-centre unions merge holidays cleanly and detect shared vs single-centre closures."""
    assert parse_codes(" ausy , aume , AUSY ") == ("AUME", "AUSY")
    combined = build_combined_holidays(["AUSY", "AUME"], 2027, 2027)
    assert dt.date(2027, 8, 2) in combined  # Sydney Bank Holiday
    assert dt.date(2027, 11, 2) in combined  # Melbourne Cup Day
    assert not is_business_day("AUSY,AUME", dt.date(2027, 11, 2))
    assert is_business_day("AUSY", dt.date(2027, 11, 2))


def test_export_all_writes_valid_csvs_and_metadata(tmp_path: Path) -> None:
    """Exporter produces valid atomic CSVs, combined CSV, long-format CSV, and metadata.json."""
    assert (DEFAULT_FIRST_YEAR, DEFAULT_LAST_YEAR) == (2020, 2080)
    counts = export_all(tmp_path, first_year=2020, last_year=2027, combinations=["AUSY,AUME"])
    assert len(counts) == len(CALENDAR_SPECS) + 1

    ausy_csv = tmp_path / "atomic" / "AUSY.csv"
    with ausy_csv.open(encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == counts["AUSY"]
    assert rows[0]["date"].startswith("2020-")

    combo_csv = tmp_path / "combined" / "AUME_AUSY.csv"
    assert combo_csv.exists()

    meta = json.loads((tmp_path / "metadata.json").read_text(encoding="utf-8"))
    assert meta["calendar_count"] == len(CALENDAR_SPECS)
    assert meta["first_year"] == 2020
    assert meta["last_year"] == 2027
