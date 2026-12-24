# pypurs: raw
import math

_MS_PER_DAY = 86_400_000


def _days_from_civil(y: int, m: int, d: int) -> int:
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


def fromDateTimeImpl(y, mo, d, h, mi, s, ms):
    qm, rm = divmod(mo - 1, 12)
    days = _days_from_civil(y + qm, rm + 1, 1) + (d - 1)
    return float(days * _MS_PER_DAY + h * 3_600_000 + mi * 60_000 + s * 1000 + ms)


def toDateTimeImpl(ctor):
    def _g(instant):
        total_i = int(math.trunc(instant))
        days, rem = divmod(total_i, _MS_PER_DAY)
        y, mo, d = _civil_from_days(days)
        h, rem = divmod(rem, 3_600_000)
        mi, rem = divmod(rem, 60_000)
        s, ms = divmod(rem, 1000)
        return ctor(y)(mo)(d)(h)(mi)(s)(ms)

    return _g
