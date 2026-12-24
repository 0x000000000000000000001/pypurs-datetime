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


def _create_utc_ms(y, mo, d, h, mi, s, ms):
    qm, rm = divmod(mo - 1, 12)
    days = _days_from_civil(y + qm, rm + 1, 1) + (d - 1)
    return days * _MS_PER_DAY + h * 3_600_000 + mi * 60_000 + s * 1000 + ms


def calcDiff(rec1, rec2):
    ms1 = _create_utc_ms(
        rec1["year"],
        rec1["month"],
        rec1["day"],
        rec1["hour"],
        rec1["minute"],
        rec1["second"],
        rec1["millisecond"],
    )
    ms2 = _create_utc_ms(
        rec2["year"],
        rec2["month"],
        rec2["day"],
        rec2["hour"],
        rec2["minute"],
        rec2["second"],
        rec2["millisecond"],
    )
    return float(ms1 - ms2)


def adjustImpl(just):
    def _g1(nothing):
        def _g2(offset):
            def _g3(rec):
                if math.isnan(offset) or math.isinf(offset):
                    return nothing
                ms0 = _create_utc_ms(
                    rec["year"],
                    rec["month"],
                    rec["day"],
                    rec["hour"],
                    rec["minute"],
                    rec["second"],
                    rec["millisecond"],
                )
                total = ms0 + offset
                if abs(total) > 8.64e15:
                    return nothing
                total_i = int(math.trunc(total))
                days, rem = divmod(total_i, _MS_PER_DAY)
                y, mo, d = _civil_from_days(days)
                h, rem = divmod(rem, 3_600_000)
                mi, rem = divmod(rem, 60_000)
                s, ms = divmod(rem, 1000)
                return just(
                    {
                        "year": y,
                        "month": mo,
                        "day": d,
                        "hour": h,
                        "minute": mi,
                        "second": s,
                        "millisecond": ms,
                    }
                )

            return _g3

        return _g2

    return _g1
