# Financial Centre Holiday Calendars (FpML)

Audited long-horizon weekday holiday schedules (`2020–2080` pre-generated; `2000–2080` supported in code) for 17 major financial centres, identified by canonical **FpML 4-letter BusinessCenter codes**.

Built on [`vacanza/holidays`](https://github.com/vacanza/holidays) (`holidays==0.109`) with minimal, fail-fast overrides for confirmed upstream gaps so any future library upgrade that resolves an override fails loudly rather than drifting silently.

## Quick download (CSV)

No Python setup required — grab pre-generated `2020–2080` weekday holiday CSVs directly from [`output/`](output/):

- **All 17 calendars in one file:** [`output/all_calendars.csv`](output/all_calendars.csv) (`calendar_code,calendar_name,date,weekday,holiday_name`)
- **Individual financial centres:** [`output/atomic/<CODE>.csv`](output/atomic/) (`date,weekday,holiday_name`), e.g. `AUSY.csv`, `AUME.csv`, `GBLO.csv`, `USNY.csv`
- **Provenance & caveats:** [`output/metadata.json`](output/metadata.json)

## Supported calendars (17)

| Code | Financial Centre | Currency | Role | Primary Authority | Audited Through |
| --- | --- | --- | --- | --- | --- |
| `AUSY` | Sydney | AUD | BANK | NSW Government & RBA (incl. Aug Bank Holiday) | 2027 |
| `AUME` | Melbourne | AUD | BANK | Business Victoria, AFL Fixture & RBA | 2028 *(AFL Fri through 2027)* |
| `AUBR` | Brisbane | AUD | BANK | QLD Government, Brisbane Ekka & RBA | 2027 |
| `AUAD` | Adelaide | AUD | BANK | SafeWork SA (*Public Holidays Act 2023*) & RBA | 2027 |
| `GBLO` | London | GBP | BANK | GOV.UK (England & Wales bank holidays) | 2028 |
| `FRPA` | Paris | EUR | BANK | French statutory holidays union ECB TARGET (CFONB/FBF) | 2027 |
| `IEDU` | Dublin | EUR | BANK | Irish statutory holidays + BPFI commercial bank overlays | 2026 |
| `LULU` | Luxembourg | EUR | BANK | Luxembourg statutory + Good Friday (excl. 24/31 Dec) | 2027 |
| `HKHK` | Hong Kong | HKD | BANK | HKSAR General Holidays Ordinance (Cap. 149) & HKO | 2027 |
| `SGSI` | Singapore | SGD | BANK | Ministry of Manpower (Holidays Act 1998) / data.gov.sg | 2027 |
| `JPTO` | Tokyo | JPY | BANK | Cabinet Office `syukujitsu.csv` + Banking Act Art. 15 (Dec 31, Jan 2–3) | 2027 |
| `USNY` | New York | USD | BANK | Federal Reserve Bank K.8 schedule (Fedwire / EFFR) | 2030 |
| `NZAU` | Auckland | NZD | BANK | MBIE / Employment NZ + Auckland Anniversary Day | 2027 |
| `NZWE` | Wellington | NZD | BANK | MBIE / Employment NZ + Wellington Anniversary Day | 2027 |
| `NZBD` | New Zealand (National) | NZD | BANK | MBIE national public holidays (ISDA NZD default from Oct 2025; NZFMA BKBM) | 2027 |
| `EUTA` | TARGET2 | EUR | PAYMENT | European Central Bank (TARGET / T2 closing days) | 2027 |
| `USGS` | US Government Securities | USD | MARKET | SIFMA recommended full-day closures | 2027 |

## Key caveats & forward horizon notes

- **Melbourne (`AUME`) AFL Grand Final Friday:** Included only through **2027** (`2027-10-01`). Future years are added once fixed by the AFL rather than guessed by heuristic.
- **Sydney (`AUSY`) weekend Anzac Day:** NSW legislated the Monday substitute for 2026 and 2027 only; post-2027 depends on the NSW Government review.
- **Adelaide (`AUAD`) weekend Anzac Day:** Under SA's *Public Holidays Act 2023* (from 1 Jan 2024), Sunday Anzac Day (including `2027-04-25`) has **no** Monday substitute.
- **New Zealand (`NZAU`, `NZWE`, `NZBD`):** Matariki dates are legislated through **2052** only (*Te Kāhui o Matariki Public Holiday Act 2022*); none are projected beyond 2052.
- **Singapore (`SGSI`) & Japan (`JPTO`):** Post-2027 lunar/Islamic/Hindu dates (Singapore) and equinox dates (Japan) are astronomical projections until officially gazetted.
- **US New York (`USNY`) vs SIFMA (`USGS`):** `USNY` follows Federal Reserve K.8 (no Good Friday closure; Saturday holidays do not roll to Friday). `USGS` follows SIFMA full-day closures (excludes 12:00pm/2:00pm early closes).
- **One-off proclamations & weather closures:** Royal proclamations (`GBLO`), Polling Days (`SGSI`), or typhoon closures (`HKHK`) are added once officially announced.

## Usage (Python)

Requires Python 3.12+ and [`uv`](https://docs.astral.sh/uv/) (or `pip install holidays==0.109`).

```bash
# Regenerate default 2020-2080 atomic CSVs + all_calendars.csv + metadata.json
uv run export_holidays.py

# Export a custom year range
uv run export_holidays.py --first-year 2027 --last-year 2050

# Also export combined multi-centre union CSVs into output/combined/
uv run export_holidays.py --combine AUSY,AUME --combine AUSY,GBLO,USNY

# Run test suite
uv run --group dev pytest
```

## Update cadence

Schedules are reviewed against official government and central-bank feeds (RBA, GOV.UK, Business Victoria, data.gov.sg, Japan Cabinet Office, HKSAR 1823, ECB, Federal Reserve, MBIE) on a periodic basis (at least semi-annually, and after any newly gazetted holiday announcements).
