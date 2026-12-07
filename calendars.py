"""FpML financial-centre holiday calendar metadata and multi-centre union helpers."""

from __future__ import annotations

import datetime as dt
from collections.abc import Sequence
from dataclasses import dataclass
from enum import StrEnum

from builders import CALENDAR_BUILDERS, HolidayMap

DEFAULT_FIRST_YEAR = 2026
DEFAULT_LAST_YEAR = 2080
MIN_SUPPORTED_YEAR = 2000
MAX_SUPPORTED_YEAR = 2080


class CalendarRole(StrEnum):
    """Semantic role of an atomic financial-centre holiday calendar."""

    BANK = "BANK"  # Commercial bank / ISDA BusinessCenter settlement calendar
    PAYMENT = "PAYMENT"  # Payment system settlement calendar (e.g. ECB TARGET2)
    MARKET = "MARKET"  # Fixed-income / securities market calendar (e.g. SIFMA USGS)


@dataclass(frozen=True)
class CalendarMetadata:
    """Provenance and audit metadata for a financial-centre holiday calendar."""

    code: str
    name: str
    country: str | None
    currency: str
    role: CalendarRole
    authority: str
    verification_source: str
    verified_through: int
    projected_through: int = MAX_SUPPORTED_YEAR
    caveats: tuple[str, ...] = ()

    @property
    def min_holidays_per_year(self) -> int:
        """Minimum expected weekday holidays per year for sanity validation."""
        return 3 if self.role == CalendarRole.PAYMENT else 5


CALENDAR_SPECS: tuple[CalendarMetadata, ...] = (
    CalendarMetadata(
        code="AUSY",
        name="Sydney",
        country="AU",
        currency="AUD",
        role=CalendarRole.BANK,
        authority="NSW Government (Public Holidays Act 2010; Retail Trading Act 2008 Aug Bank Holiday) & RBA",
        verification_source=(
            "https://www.nsw.gov.au/about-nsw/public-holidays | https://www.rba.gov.au/schedules-events/bank-holidays/"
        ),
        verified_through=2027,
        caveats=(
            "Includes NSW August Bank Holiday (first Monday in August) and NSW Labour Day.",
            "Weekend-Anzac-Day substitute Monday is legislated for 2026 and 2027 only (NSW review after 2027).",
        ),
    ),
    CalendarMetadata(
        code="AUME",
        name="Melbourne",
        country="AU",
        currency="AUD",
        role=CalendarRole.BANK,
        authority="Business Victoria (Public Holidays Act 1993 ss 6(ia), 9), AFL Fixture & RBA",
        verification_source="https://www.vic.gov.au/ical-calendar-downloads | https://www.rba.gov.au/schedules-events/bank-holidays/",
        verified_through=2028,
        caveats=(
            "Friday before the AFL Grand Final is included through 2027 only (announced dates); "
            "2028+ dates are added once fixed by the AFL.",
        ),
    ),
    CalendarMetadata(
        code="AUBR",
        name="Brisbane",
        country="AU",
        currency="AUD",
        role=CalendarRole.BANK,
        authority="Queensland Government (Holidays Act 1983), Brisbane City Council Ekka People's Day & RBA",
        verification_source=(
            "https://www.qld.gov.au/recreation/travel/holidays/public | "
            "https://www.rba.gov.au/schedules-events/bank-holidays/"
        ),
        verified_through=2027,
        caveats=(
            (
                "Includes Brisbane-only Royal Queensland Show (Ekka People's Day); "
                "excludes Christmas Eve part-day (from 6pm)."
            ),
            (
                "Post-2027 Ekka dates follow the RNA Show Wednesday formula "
                "(first Friday >= Aug 5, +5 days) and are verified annually."
            ),
        ),
    ),
    CalendarMetadata(
        code="AUAD",
        name="Adelaide",
        country="AU",
        currency="AUD",
        role=CalendarRole.BANK,
        authority="SafeWork SA (Holidays Act 1910 through 2023; Public Holidays Act 2023 from 2024) & RBA",
        verification_source=(
            "https://www.safework.sa.gov.au/resources/public-holidays | "
            "https://www.rba.gov.au/schedules-events/bank-holidays/"
        ),
        verified_through=2027,
        caveats=(
            (
                "Under SA's Public Holidays Act 2023 (from 1 Jan 2024), weekend Anzac Day "
                "(including Sun 25 Apr 2027) has no Monday substitute."
            ),
            "Excludes Christmas Eve and New Year's Eve part-day holidays (from 7pm).",
        ),
    ),
    CalendarMetadata(
        code="GBLO",
        name="London",
        country="GB",
        currency="GBP",
        role=CalendarRole.BANK,
        authority="UK Government / GOV.UK (Banking and Financial Dealings Act 1971, England & Wales)",
        verification_source="https://www.gov.uk/bank-holidays.json",
        verified_through=2028,
        caveats=("One-off Royal Proclamations appear only once proclaimed.",),
    ),
    CalendarMetadata(
        code="FRPA",
        name="Paris",
        country="FR",
        currency="EUR",
        role=CalendarRole.BANK,
        authority="French Government (Code du travail Art. L3133-1) union ECB TARGET (CFONB/FBF calendrier de place)",
        verification_source="https://calendrier.api.gouv.fr/jours-feries/metropole.json",
        verified_through=2027,
        caveats=(
            "Includes TARGET-only closing days (Good Friday, 26 December) per CFONB/FBF Paris calendrier de place.",
        ),
    ),
    CalendarMetadata(
        code="IEDU",
        name="Dublin",
        country="IE",
        currency="EUR",
        role=CalendarRole.BANK,
        authority="Irish Government (Organisation of Working Time Act 1997) & BPFI / Irish clearing banks",
        verification_source="https://date.nager.at/api/v3/PublicHolidays/{year}/IE + BPFI annual notices",
        verified_through=2026,
        caveats=(
            (
                "Includes BPFI commercial bank overlays "
                "(Good Friday, weekend Jan 1/Mar 17 Monday roll, 3-weekday Christmas)."
            ),
        ),
    ),
    CalendarMetadata(
        code="LULU",
        name="Luxembourg",
        country="LU",
        currency="EUR",
        role=CalendarRole.BANK,
        authority="Luxembourg Government (Code du travail Art. L.232-2) & banking collective agreement (BCL / ABBL)",
        verification_source="https://data.public.lu/api/1/datasets/?q=jours-feries",
        verified_through=2027,
        caveats=(
            (
                "Includes Good Friday (banking collective agreement); "
                "24 Dec (afternoon only) and 31 Dec (open per BCL) remain business days."
            ),
        ),
    ),
    CalendarMetadata(
        code="HKHK",
        name="Hong Kong",
        country="HK",
        currency="HKD",
        role=CalendarRole.BANK,
        authority="HKSAR Government Gazette (General Holidays Ordinance, Cap. 149) & Hong Kong Observatory (HKO)",
        verification_source="https://www.1823.gov.hk/common/ical/en.json",
        verified_through=2027,
        caveats=(
            "Ad-hoc severe weather closures (Typhoon Signal 8 / Black Rainstorm) cannot be predicted in advance.",
        ),
    ),
    CalendarMetadata(
        code="SGSI",
        name="Singapore",
        country="SG",
        currency="SGD",
        role=CalendarRole.BANK,
        authority="Ministry of Manpower Singapore (Holidays Act 1998) & data.gov.sg collection 691",
        verification_source="https://api-production.data.gov.sg/v2/public/api/collections/691/metadata",
        verified_through=2027,
        caveats=(
            (
                "Lunar, Islamic (Hari Raya Puasa/Haji), and Hindu (Deepavali/Vesak) dates beyond "
                "MOM-gazetted years (2027) are astronomical estimates."
            ),
            "Polling Days and one-off holidays appear only once gazetted.",
        ),
    ),
    CalendarMetadata(
        code="JPTO",
        name="Tokyo",
        country="JP",
        currency="JPY",
        role=CalendarRole.BANK,
        authority="Cabinet Office of Japan (Act on National Holidays) & Bank of Japan / Banking Act Art. 15",
        verification_source="https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv",
        verified_through=2027,
        caveats=(
            "Includes Dec 31 and Jan 2-3 bank holidays (Banking Act Art. 15; weekend Jan 2-3 do not roll to Jan 4).",
            "Post-2027 Vernal/Autumnal Equinox dates are astronomical projections until NAOJ gazettes each year.",
        ),
    ),
    CalendarMetadata(
        code="USNY",
        name="New York",
        country="US",
        currency="USD",
        role=CalendarRole.BANK,
        authority="Federal Reserve Board K.8 Schedule (Federal Reserve Banks / Fedwire / EFFR / ISDA USNY)",
        verification_source="https://www.federalreserve.gov/aboutthefed/k8.htm",
        verified_through=2030,
        caveats=(
            (
                "Saturday holidays are NOT moved to Friday (Reserve Banks remain open). "
                "Distinct from SIFMA/SOFR market calendar (USGS)."
            ),
        ),
    ),
    CalendarMetadata(
        code="NZAU",
        name="Auckland",
        country="NZ",
        currency="NZD",
        role=CalendarRole.BANK,
        authority="MBIE / Employment NZ (Holidays Act 2003; Matariki Act 2022) & Auckland Anniversary Day",
        verification_source="https://www.employment.govt.nz/leave-and-holidays/public-holidays/public-holidays-and-anniversary-dates",
        verified_through=2027,
        caveats=("Matariki dates are legislated through 2052 only (none projected after 2052).",),
    ),
    CalendarMetadata(
        code="NZWE",
        name="Wellington",
        country="NZ",
        currency="NZD",
        role=CalendarRole.BANK,
        authority="MBIE / Employment NZ (Holidays Act 2003; Matariki Act 2022) & Wellington Anniversary Day",
        verification_source="https://www.employment.govt.nz/leave-and-holidays/public-holidays/public-holidays-and-anniversary-dates",
        verified_through=2027,
        caveats=("Matariki dates are legislated through 2052 only (none projected after 2052).",),
    ),
    CalendarMetadata(
        code="NZBD",
        name="New Zealand (National)",
        country="NZ",
        currency="NZD",
        role=CalendarRole.BANK,
        authority="MBIE / Employment NZ national public holidays (ISDA default for NZD since 6 Oct 2025; NZFMA BKBM)",
        verification_source="https://www.employment.govt.nz/leave-and-holidays/public-holidays/public-holidays-and-anniversary-dates",
        verified_through=2027,
        caveats=(
            "Excludes Auckland and Wellington provincial anniversary days (ISDA NZD default from 6 Oct 2025).",
            "Matariki dates are legislated through 2052 only (none projected after 2052).",
        ),
    ),
    CalendarMetadata(
        code="EUTA",
        name="TARGET2",
        country=None,
        currency="EUR",
        role=CalendarRole.PAYMENT,
        authority="European Central Bank (TARGET / T2 settlement closing days)",
        verification_source="https://www.ecb.europa.eu/paym/target/t2/html/index.en.html",
        verified_through=2027,
        caveats=(
            "Fixed 6-day annual rule (1 Jan, Good Friday, Easter Monday, 1 May, 25 Dec, 26 Dec) plus 2001-12-31.",
        ),
    ),
    CalendarMetadata(
        code="USGS",
        name="US Government Securities (SIFMA)",
        country="US",
        currency="USD",
        role=CalendarRole.MARKET,
        authority="SIFMA (US fixed-income market recommended full-day closures; ISDA USGS)",
        verification_source="https://www.sifma.org/resources/general/holiday-schedule/",
        verified_through=2027,
        caveats=(
            "Full-day closures only; excludes 12:00pm/2:00pm early closes (such as Good Friday NFP days). "
            "Includes Good Friday (non-NFP years) and Friday-observed Saturday holidays.",
        ),
    ),
)

CALENDAR_SPECS_BY_CODE: dict[str, CalendarMetadata] = {spec.code: spec for spec in CALENDAR_SPECS}


def parse_codes(spec: str) -> tuple[str, ...]:
    """Parse and canonicalize a comma-separated list of FpML codes into a sorted tuple."""
    parts = [part.strip().upper() for part in spec.split(",") if part.strip()]
    if not parts:
        raise ValueError(f"Empty calendar specification: {spec!r}")
    unknown = [code for code in parts if code not in CALENDAR_SPECS_BY_CODE]
    if unknown:
        raise ValueError(f"Unknown calendar code(s): {', '.join(unknown)}")
    return tuple(sorted(set(parts)))


def build_holidays(
    code: str,
    first_year: int = DEFAULT_FIRST_YEAR,
    last_year: int = DEFAULT_LAST_YEAR,
) -> HolidayMap:
    """Build and sanity-check the weekday holiday map for one FpML calendar code."""
    normalized = code.strip().upper()
    if normalized not in CALENDAR_SPECS_BY_CODE:
        raise KeyError(f"Unknown calendar code: {code!r}")
    if first_year > last_year:
        raise ValueError(f"first_year ({first_year}) cannot exceed last_year ({last_year})")
    if first_year < MIN_SUPPORTED_YEAR or last_year > MAX_SUPPORTED_YEAR:
        raise ValueError(f"Supported year range is {MIN_SUPPORTED_YEAR}-{MAX_SUPPORTED_YEAR}")

    spec = CALENDAR_SPECS_BY_CODE[normalized]
    years = range(first_year, last_year + 1)
    result = dict(sorted(CALENDAR_BUILDERS[normalized](years).items()))

    counts_by_year: dict[int, int] = dict.fromkeys(years, 0)
    for day in result:
        if day.weekday() >= 5:
            raise ValueError(f"{normalized}: non-weekday holiday generated on {day}")
        if day.year in counts_by_year:
            counts_by_year[day.year] += 1

    for year, count in counts_by_year.items():
        if count < spec.min_holidays_per_year:
            raise ValueError(
                f"{normalized}: only {count} weekday holidays in {year} "
                f"(expected >= {spec.min_holidays_per_year})"
            )

    return result


def build_combined_holidays(
    codes: Sequence[str],
    first_year: int = DEFAULT_FIRST_YEAR,
    last_year: int = DEFAULT_LAST_YEAR,
) -> HolidayMap:
    """Build the union of weekday holidays across one or more FpML calendar codes."""
    canonical = parse_codes(",".join(codes))
    if len(canonical) == 1:
        return build_holidays(canonical[0], first_year=first_year, last_year=last_year)
    combined: dict[dt.date, list[str]] = {}
    for code in canonical:
        for day, name in build_holidays(code, first_year=first_year, last_year=last_year).items():
            combined.setdefault(day, []).append(f"{code}: {name}")
    return {day: "; ".join(labels) for day, labels in sorted(combined.items())}


def is_business_day(codes: str | Sequence[str], day: dt.date) -> bool:
    """Return True if ``day`` is a weekday business day across all centres in ``codes``."""
    if day.weekday() >= 5:
        return False
    canonical = parse_codes(codes) if isinstance(codes, str) else parse_codes(",".join(codes))
    return all(day not in build_holidays(code, first_year=day.year, last_year=day.year) for code in canonical)
