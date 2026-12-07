"""Audited long-horizon holiday builders for all 19 atomic calendars (2000-2080).

Strategy:
    Delegate all calendar rules to ``vacanza/holidays`` (pinned in ``pyproject.toml``) with
    minimal, fail-fast overrides (``_add`` / ``_remove``) for confirmed upstream gaps so any
    future package upgrade that fixes an override fails loudly instead of drifting silently.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Callable, Iterable, Mapping

import holidays
from holidays import BANK, OPTIONAL, PUBLIC

type HolidayMap = dict[dt.date, str]
type CalendarBuilder = Callable[[range], HolidayMap]


def _weekdays(calendar: Mapping[dt.date, str]) -> HolidayMap:
    """Filter a date->name mapping to Monday-Friday weekdays only."""
    return {day: name for day, name in calendar.items() if day.weekday() < 5}


def _country(
    code: str,
    years: range,
    *,
    subdiv: str | None = None,
    categories: Iterable[str] = (PUBLIC,),
    language: str | None = None,
) -> HolidayMap:
    """Weekday holidays from a vacanza/holidays country calendar."""
    return _weekdays(
        holidays.country_holidays(
            code,
            subdiv=subdiv,
            years=years,
            categories=tuple(categories),
            language=language,
        )
    )


def _market(code: str, years: range) -> HolidayMap:
    """Weekday holidays from a vacanza/holidays financial market calendar."""
    return _weekdays(holidays.financial_holidays(code, years=years))


def _add(
    calendar: HolidayMap,
    extra: Mapping[dt.date, str],
    years: range,
) -> None:
    """Add holidays missing upstream; fail fast if upstream already includes one.

    Raises:
        ValueError: If any added date is already present in ``calendar``.
    """
    for day, name in extra.items():
        if day.year in years:
            if day in calendar:
                raise ValueError(f"{day} is already a holiday ({calendar[day]}): drop it from overrides")
            calendar[day] = name


def _remove(
    calendar: HolidayMap,
    days: Iterable[dt.date],
    years: range,
) -> None:
    """Remove erroneous upstream holidays; fail fast if upstream no longer lists one.

    Raises:
        KeyError: If a removed date is not present in ``calendar``.
    """
    for day in days:
        if day.year in years:
            del calendar[day]


def _strip_holiday_name(
    calendar: Mapping[dt.date, str],
    target_name: str,
) -> HolidayMap:
    """Remove a specific named holiday from a date->semicolon-joined-names mapping."""
    cleaned: HolidayMap = {}
    for day, name in calendar.items():
        parts = [part for part in name.split("; ") if part != target_name]
        if parts:
            cleaned[day] = "; ".join(parts)
    return cleaned


# ============================================================================
# Audited Australian Overrides (NSW, VIC, QLD, SA)
# ============================================================================

# Weekday holidays before 2012 missed by vacanza/holidays, verified against RBA yearly bank
# holiday schedules and RBA/ASX publication history.
SYDNEY_EXTRA: dict[dt.date, str] = {
    dt.date(2000, 1, 3): "New Year's Day (additional day)",
    dt.date(2002, 1, 28): "Australia Day (observed)",
    dt.date(2004, 12, 28): "Boxing Day (additional day)",
    dt.date(2005, 1, 3): "New Year's Day (additional day)",
    dt.date(2007, 9, 7): "APEC Day",
    dt.date(2008, 1, 28): "Australia Day (observed)",
    dt.date(2009, 12, 28): "Boxing Day (additional day)",
    dt.date(2010, 12, 28): "Boxing Day (additional day)",
    dt.date(2011, 4, 26): "Easter Monday (moved, as Anzac Day fell on it)",
}

MELBOURNE_EXTRA: dict[dt.date, str] = {
    dt.date(2000, 1, 3): "New Year's Day (additional day)",
    dt.date(2002, 1, 28): "Australia Day (observed)",
    dt.date(2003, 1, 27): "Australia Day (observed)",
    dt.date(2004, 12, 28): "Boxing Day (additional day)",
    dt.date(2005, 1, 3): "New Year's Day (additional day)",
    dt.date(2005, 12, 27): "Christmas Day (additional day)",
    dt.date(2008, 1, 28): "Australia Day (observed)",
    dt.date(2010, 4, 26): "Anzac Day (observed)",
    dt.date(2011, 4, 26): "Easter Monday (moved, as Anzac Day fell on it)",
}

# Friday before the AFL Grand Final (Victorian Public Holidays Act 1993 s 6(ia), from 2015).
# vacanza/holidays uses a heuristic ("Friday before last Saturday in September") for unhardcoded
# future years, which is wrong for 2027 (and would have been wrong for 2015, 2016 and 2020).
# Only gazetted/AFL-announced dates are listed; add each new year once confirmed.
GRAND_FINAL_FRIDAY = "Friday before the AFL Grand Final"
GRAND_FINAL_FRIDAYS: tuple[dt.date, ...] = (
    dt.date(2015, 10, 2),
    dt.date(2016, 9, 30),
    dt.date(2017, 9, 29),
    dt.date(2018, 9, 28),
    dt.date(2019, 9, 27),
    dt.date(2020, 10, 23),
    dt.date(2021, 9, 24),
    dt.date(2022, 9, 23),
    dt.date(2023, 9, 29),
    dt.date(2024, 9, 27),
    dt.date(2025, 9, 26),
    dt.date(2026, 9, 25),
    dt.date(2027, 10, 1),  # AFL 2027 fixture statement
)

# Queensland pre-2012 substitute/additional weekday holidays missed by vacanza/holidays, plus
# Brisbane City Council LGA's one-off 2014 G20 Leaders Summit public holiday.
BRISBANE_EXTRA: dict[dt.date, str] = {
    dt.date(2000, 1, 3): "New Year's Day (additional day)",
    dt.date(2004, 12, 28): "Boxing Day (additional day)",
    dt.date(2005, 1, 3): "New Year's Day (additional day)",
    dt.date(2009, 12, 28): "Boxing Day (additional day)",
    dt.date(2011, 4, 26): "Easter Tuesday (additional day, as Anzac Day fell on Easter Monday)",
    dt.date(2014, 11, 14): "G20 Leaders Summit Public Holiday (Brisbane)",
}

# Royal Queensland Show (Ekka People's Day) — Brisbane City Council LGA holiday, observed by ISDA
# AUBR and RBA. Standard rule: Wednesday 5 days after the first Friday on or after 5 August
# (equivalently, the unique Wednesday falling in August 10-16). Historical exceptions below were
# verified against Queensland Government & RBA lists for 2000-2027.
ROYAL_QUEENSLAND_SHOW = "Royal Queensland Show (Ekka People's Day)"
_UPSTREAM_QLD_EKKA_NAME = "The Royal Queensland Show"  # Present in holidays<=0.109 (wrong in 2011), removed in 0.110
BRISBANE_EKKA_EXCEPTIONS: dict[int, dt.date] = {
    2011: dt.date(2011, 8, 17),  # Ekka ran 11-20 Aug 2011 (one week later than formula)
    2020: dt.date(2020, 8, 14),  # COVID-19: People's Long Weekend Friday
    2021: dt.date(2021, 10, 29),  # COVID-19: Brisbane Ekka holiday postponed to October
}

# South Australia: Holidays (Easter Tuesday) Proclamation 2010 (s 4 Holidays Act 1910) proclaimed
# Tue 26 April 2011 as a public and bank holiday when Anzac Day collided with Easter Monday.
# Note: under SA's Public Holidays Act 2023 (from 1 Jan 2024), Sunday Anzac Day (e.g. 2027-04-25)
# has NO Monday substitute — vacanza/holidays AU/SA already matches RBA 2027 & SafeWork SA 2027.
ADELAIDE_EXTRA: dict[dt.date, str] = {
    dt.date(2011, 4, 26): "Easter Tuesday (additional public and bank holiday)",
}


def _brisbane_ekka_date(year: int) -> dt.date:
    """Compute Brisbane's Royal Queensland Show (Ekka People's Day) date for ``year``."""
    if year in BRISBANE_EKKA_EXCEPTIONS:
        return BRISBANE_EKKA_EXCEPTIONS[year]
    # First Friday on or after 5 August, plus 5 days = Wednesday of show week (Aug 10..16).
    aug_5 = dt.date(year, 8, 5)
    days_to_friday = (4 - aug_5.weekday()) % 7
    return aug_5 + dt.timedelta(days=days_to_friday + 5)


# ============================================================================
# Individual Atomic Calendar Builders (19 total)
# ============================================================================


def build_ausy(years: range) -> HolidayMap:
    """Sydney (AUSY): NSW public holidays plus the NSW August Bank Holiday.

    Matches RBA yearly bank holiday lists (2002-2027) and NSW Government lists (2021-2027),
    including the 2026-2027 weekend-Anzac-Day substitute Monday trial.
    """
    calendar = _country("AU", years, subdiv="NSW", categories=(PUBLIC, BANK))
    _add(calendar, SYDNEY_EXTRA, years)
    return calendar


def build_aume(years: range) -> HolidayMap:
    """Melbourne (AUME): Victorian public holidays (all bank holidays per s 9 Public Holidays Act 1993).

    Includes Melbourne Cup Day for 2000-2008 (metro Melbourne holiday prior to 2009 statewide
    adoption) and explicit AFL Grand Final Fridays through 2027 (stripping vacanza/holidays'
    unreliable post-2027 heuristic).
    """
    calendar = _strip_holiday_name(_country("AU", years, subdiv="VIC", categories=(PUBLIC,)), GRAND_FINAL_FRIDAY)
    _add(calendar, MELBOURNE_EXTRA, years)
    for year in range(max(years.start, 2000), min(years.stop, 2009)):
        first = dt.date(year, 11, 1)
        cup_day = first + dt.timedelta(days=(1 - first.weekday()) % 7)  # First Tuesday in November
        _add(calendar, {cup_day: "Melbourne Cup Day"}, years)
    _add(calendar, dict.fromkeys(GRAND_FINAL_FRIDAYS, GRAND_FINAL_FRIDAY), years)
    return calendar


def build_aubr(years: range) -> HolidayMap:
    """Brisbane (AUBR): QLD public holidays plus Brisbane-only Royal Queensland Show & 2014 G20.

    Excludes Christmas Eve (from 6pm) HALF_DAY. Replaces upstream's statewide Ekka approximation
    (present in holidays<=0.109 with wrong 2011-08-10; removed in 0.110) with the audited Brisbane
    People's Day schedule.
    """
    calendar = _strip_holiday_name(_country("AU", years, subdiv="QLD", categories=(PUBLIC,)), _UPSTREAM_QLD_EKKA_NAME)
    _add(calendar, BRISBANE_EXTRA, years)
    ekka_dates = {_brisbane_ekka_date(year): ROYAL_QUEENSLAND_SHOW for year in years}
    _add(calendar, ekka_dates, years)
    return calendar


def build_auad(years: range) -> HolidayMap:
    """Adelaide (AUAD): South Australia public holidays (all bank holidays) plus 2011 Easter Tuesday.

    Includes Adelaide Cup Day (handling the 2006 May->March move) and Proclamation Day weekend
    roll rules across 2000-2080, excludes Dec 24/31 HALF_DAY (from 7pm), and reflects SA's
    Public Holidays Act 2023 (no Monday substitute for Sunday Anzac Day from 2024).
    """
    calendar = _country("AU", years, subdiv="SA", categories=(PUBLIC,))
    _add(calendar, ADELAIDE_EXTRA, years)
    return calendar


def build_gblo(years: range) -> HolidayMap:
    """London (GBLO): England & Wales bank holidays (Banking and Financial Dealings Act 1971).

    Matches official GOV.UK / DTI lists 2000-2028 (including Jubilee/Funeral/Coronation one-offs).
    24 and 31 December are business days.
    """
    return _country("GB", years, subdiv="ENG", categories=(PUBLIC,))


def build_euta(years: range) -> HolidayMap:
    """TARGET2 (EUTA): ECB TARGET/T2 settlement closing days (1 Jan, Good Friday, Easter Mon, 1 May, 25-26 Dec).

    Includes the one-off 2001-12-31 euro changeover TARGET closure.
    """
    return _market("XECB", years)


def build_frpa(years: range) -> HolidayMap:
    """Paris (FRPA): French statutory holidays union ECB TARGET closing days (CFONB/FBF calendrier de place).

    Adds TARGET-only days (Good Friday, 26 December, 2001-12-31) where wholesale euro settlement
    is closed while keeping French statutory names for shared holidays.
    """
    calendar = _country("FR", years, categories=(PUBLIC,), language="en_US")
    for day, name in build_euta(years).items():
        calendar.setdefault(day, name)
    return calendar


def build_iedu(years: range) -> HolidayMap:
    """Dublin (IEDU): Irish statutory holidays plus BPFI commercial bank closures.

    Applies explicit Irish banking overlays missing from statute:
    - Good Friday (from vacanza/holidays OPTIONAL category);
    - Monday bank holiday following weekend 1 Jan or 17 Mar;
    - First three weekdays from 25 Dec (Christmas Day, St Stephen's Day, Christmas bank holiday);
    - Fixes upstream typo dating S.I. 419/2001 National Day of Mourning to 2011-09-14 instead of
      2001-09-14, and adds 2001-12-31 euro changeover closure.
    """
    calendar: HolidayMap = {}
    for day, name in holidays.country_holidays("IE", years=years, categories=(PUBLIC, OPTIONAL)).items():
        if (day.month, day.day) in ((12, 25), (12, 26)):
            continue  # Handled by the 3-weekday Christmas rule below
        if (day.month, day.day) in ((1, 1), (3, 17)) and day.weekday() >= 5:
            day = day + dt.timedelta(days=7 - day.weekday())
            name = f"{name} (bank holiday)"
        if day.weekday() < 5:
            calendar[day] = name

    for year in years:
        christmas = dt.date(year, 12, 25)
        weekdays_from_xmas = [
            day for offset in range(7) if (day := christmas + dt.timedelta(days=offset)).weekday() < 5
        ][:3]
        for day in weekdays_from_xmas:
            calendar[day] = {25: "Christmas Day", 26: "St Stephen's Day"}.get(day.day, "Christmas bank holiday")

    # Upstream bug in holidays/countries/ireland.py: S.I. 419/2001 is dated 2011-09-14 instead of 2001-09-14.
    _remove(calendar, [dt.date(2011, 9, 14)], years)
    _add(
        calendar,
        {
            dt.date(2001, 9, 14): "National Day of Mourning",
            dt.date(2001, 12, 31): "Euro changeover bank closure",
        },
        years,
    )
    return calendar


def build_lulu(years: range) -> HolidayMap:
    """Luxembourg (LULU): Statutory public holidays plus Good Friday (banking collective agreement).

    Excludes 24 Dec (afternoon closure only, HALF_DAY) and 31 Dec (open per BCL opening-days tables),
    both of which vacanza/holidays currently places in the LU BANK category.
    """
    calendar = _country("LU", years, categories=(PUBLIC, BANK), language="en_US")
    return {day: name for day, name in calendar.items() if (day.month, day.day) not in ((12, 24), (12, 31))}


def build_hkhk(years: range) -> HolidayMap:
    """Hong Kong (HKHK): General Holidays Ordinance (Cap. 149) holidays binding all banks and CHATS.

    Uses vacanza/holidays OPTIONAL category (general holidays, not the shorter statutory PUBLIC list)
    plus two audited post-2036 fixes verified against Hong Kong Observatory (HKO) lunar tables:
    - Removes erroneous 2057-10-08 (Chung Yeung 2057 falls on Sat 6 Oct per HKO, not Sun 7 Oct).
    - Implements Cap. 149 s 6(2): when two general holidays coincide, the next day that is neither
      a Sunday nor a general holiday becomes an additional general holiday (first case: 2037).
    """
    calendar = dict(holidays.country_holidays("HK", years=years, categories=(OPTIONAL,), language="en_HK").items())
    _remove(calendar, [dt.date(2057, 10, 8)], years)
    for day in sorted(calendar):
        if "; " in calendar[day]:
            extra = day + dt.timedelta(days=1)
            while extra.weekday() == 6 or extra in calendar:
                extra += dt.timedelta(days=1)
            calendar[extra] = f"Additional general holiday ({calendar[day]})"
    return _weekdays(calendar)


def build_sgsi(years: range) -> HolidayMap:
    """Singapore (SGSI): MOM statutory public holidays (Holidays Act 1998).

    Follows s 4(2) Sunday->Monday substitute rule (Saturday holidays stay unshifted). Verified
    against data.gov.sg collection 691 / MOM for 2020-2027. Beyond gazetted years, lunar, Islamic,
    and Hindu dates are astronomical estimates.
    """
    calendar = _country("SG", years, categories=(PUBLIC,))
    # MOM press release (11 Apr 2003) moved Deepavali 2003 from 23 Oct to 24 Oct; fixed upstream in
    # holidays 0.110 (fail-fast remove/add will alert when bumping past 0.109).
    _remove(calendar, [dt.date(2003, 10, 23)], years)
    _add(calendar, {dt.date(2003, 10, 24): "Deepavali"}, years)
    return calendar


def build_jpto(years: range) -> HolidayMap:
    """Tokyo (JPTO): Japanese national holidays plus Dec 31 and Jan 2-3 bank holidays.

    PUBLIC matches Japan Cabinet Office syukujitsu.csv 100% across 2000-2027 (486/486 dates).
    BANK adds Dec 31 and Jan 1-3 per Banking Act Art. 15 / Bank of Japan Act Art. 41 without
    rolling weekend Jan 2-3 onto Jan 4.
    """
    return _country("JP", years, categories=(PUBLIC, BANK), language="en_US")


def build_usny(years: range) -> HolidayMap:
    """New York (USNY): Federal Reserve Bank K.8 schedule (Fedwire, EFFR, ISDA USNY).

    Saturday holidays are not rolled to Friday (Reserve Banks remain open). Good Friday, days of
    mourning, 9/11, and Hurricane Sandy were Fedwire business days.
    """
    return _market("USNY", years)


def build_usgs(years: range) -> HolidayMap:
    """US Government Securities (USGS): SIFMA recommended full-day closures (ISDA USGS definition).

    Note:
        Matches SIFMA's literal full-day closure schedule (excluding 12:00pm/2:00pm early closes
        such as Good Friday NFP days like 2023-04-07 and 2026-04-03, Gerald Ford mourning
        2007-01-02, and Jimmy Carter mourning 2025-01-09). Note that NY Fed did not publish SOFR
        on Good Friday NFP early-close days (ISDA fallback applied).
    """
    return _market("USGS", years)


def build_nzau(years: range) -> HolidayMap:
    """Auckland (NZAU): New Zealand national public holidays plus Auckland Anniversary Day."""
    return _country("NZ", years, subdiv="AUK", categories=(PUBLIC,))


def build_nzwe(years: range) -> HolidayMap:
    """Wellington (NZWE): New Zealand national public holidays plus Wellington Anniversary Day."""
    return _country("NZ", years, subdiv="WGN", categories=(PUBLIC,))


def build_nzbd(years: range) -> HolidayMap:
    """New Zealand National (NZBD): NZ national public holidays only (no provincial anniversary days).

    ISDA's default financial centre for NZD swaps since 6 October 2025, and the NZFMA BKBM
    publication calendar. Equals the intersection of NZAU and NZWE across 2000-2080.
    """
    return _country("NZ", years, categories=(PUBLIC,))


def build_utility_empty(years: range) -> HolidayMap:
    """Utility builder for BUS and ALL (no holiday dates; business days depend only on week_mask)."""
    del years
    return {}


CALENDAR_BUILDERS: dict[str, CalendarBuilder] = {
    "AUSY": build_ausy,
    "AUME": build_aume,
    "AUBR": build_aubr,
    "AUAD": build_auad,
    "GBLO": build_gblo,
    "FRPA": build_frpa,
    "IEDU": build_iedu,
    "LULU": build_lulu,
    "HKHK": build_hkhk,
    "SGSI": build_sgsi,
    "JPTO": build_jpto,
    "USNY": build_usny,
    "NZAU": build_nzau,
    "NZWE": build_nzwe,
    "NZBD": build_nzbd,
    "EUTA": build_euta,
    "USGS": build_usgs,
    "BUS": build_utility_empty,
    "ALL": build_utility_empty,
}
