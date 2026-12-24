# pypurs: raw
import math

# Proleptic Gregorian calendar algorithms matching ECMA-262 Date.UTC (handles years outside 1..9999 too)
_MS_PER_DAY = 86_400_000


def _days_from_civil(y: int, m: int, d: int) -> int:
    # Howard Hinnant's exact civil-to-days algorithm (Python // already floors toward -inf)
    y -= 1 if m <= 2 else 0
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    doe = yoe * 365 + yoe // 4 - yoe // 100 + doy
    return era * 146097 + doe - 719468


def _civil_from_days(z: int) -> tuple[int, int, int]:
    z += 719468
    era = z // 146097
    doe = z - era * 146097
    yoe = (doe - doe // 1460 + doe // 36524 - doe // 146096) // 365
    y = yoe + era * 400
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    d = doy - (153 * mp + 2) // 5 + 1
    m = mp + (3 if mp < 10 else -9)
    y += 1 if m <= 2 else 0
    return y, m, d


def _utc_days(y: int, m: int, d: int) -> int:
    # Normalize month overflow/underflow like JS Date.UTC
    qm, rm = divmod(m - 1, 12)
    y2 = y + qm
    m2 = rm + 1
    return _days_from_civil(y2, m2, 1) + (d - 1)


def canonicalDateImpl(ctor, y, m, d):
    days = _utc_days(y, m, d)
    cy, cm, cd = _civil_from_days(days)
    return ctor(cy)(cm)(cd)


def calcWeekday(y, m, d):
    # JS getUTCDay(): 0 = Sunday .. 6 = Saturday; 1970-01-01 was Thursday (4)
    days = _utc_days(y, m, d)
    return (days + 4) % 7


def calcDiff(y1, m1, d1, y2, m2, d2):
    return float((_utc_days(y1, m1, d1) - _utc_days(y2, m2, d2)) * _MS_PER_DAY)


def _unused():
    return math.nan
