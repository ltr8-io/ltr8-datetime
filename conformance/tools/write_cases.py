"""Writes the suite's families into ``../cases/`` and its disputed cases into ``../disputed/``.

usage: write_cases.py [--check]

Every verdict and value read is computed here twice, by two means that share no code. ``standard``
reads a text by regular expressions written from RFC 3339 section 5.6's ABNF (a date, a time, a
date-time), from XML Schema 1.1 Part 2 section 3.3.6.2's duration regex cut as section 3.4.27 cuts
``dayTimeDuration`` and 3.4.26 ``yearMonthDuration``, and from RFC 3339 Appendix A's ``dur-week``,
with Python's ``calendar`` for the length of a month and ``fractions`` for a span's exact value.
``scan`` reads it by the rules ``../cases/README.md`` states, which give the reason and the index.
Where the two differ on the verdict the case must be in a ``choice-`` family, whose answers are the
library's own; anywhere else the writer stops, since one of them is wrong.

``--check`` writes nothing, and exits 1 if a file differs from what this script would write.
"""

from __future__ import annotations

import calendar
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import epoch_seconds  # noqa: E402
import ltr8cases as lc  # noqa: E402

NANOS = 10**9
LONGEST_NANOS = 2**63 - 1
INT_MIN, INT_MAX = -(2**31), 2**31 - 1
LENGTHS = ("min_length", "max_length")
MAX_LENGTH = 64  # of a span's text, where a case sets none
UPPER = 512  # the greatest max_length
SPANS = ("duration", "period")
READS = ("date", "time", "date-time", "duration", "period")
Z_READINGS = ("rfc9557", "rfc3339")  # the values of z_reading, of a time and a date-time
Z_DEFAULT = "rfc9557"


class Refused(Exception):
    def __init__(self, reason: str, index: int | None = None):
        super().__init__(reason, index)
        self.reason = reason
        self.index = index


# The rules the README states, as a scan over code points (or octets).


def is_digit(c: int) -> bool:
    return 0x30 <= c <= 0x39


def number(u: list[int], at: int, n: int) -> int:
    return int("".join(chr(c) for c in u[at : at + n]))


def form(u: list[int], at: int, pattern: str, to: int) -> int:
    for k, f in enumerate(pattern):
        i = at + k
        if i == to:
            raise Refused("END", i)
        if f == "d":
            if not is_digit(u[i]):
                raise Refused("DIGIT", i)
        elif u[i] != ord(f):
            raise Refused("SEPARATOR", i)
    return at + len(pattern)


def time_form(u: list[int], at: int, to: int) -> int:
    i = form(u, at, "dd:dd:dd", to)
    if i < to and u[i] == ord("."):
        i += 1
        if i == to:
            raise Refused("END", i)
        if not is_digit(u[i]):
            raise Refused("DIGIT", i)
        while i < to and is_digit(u[i]):
            i += 1
    offset = i
    if i == to:
        raise Refused("END", i)
    c = chr(u[i]) if u[i] < 0x80 else ""
    if c in ("Z", "z"):
        i += 1
    elif c in ("+", "-"):
        i = form(u, i + 1, "dd:dd", to)
    else:
        raise Refused("OFFSET", i)
    if i < to:
        raise Refused("TRAILING", i)
    return offset


def month_length(year: int, month: int) -> int:
    if month == 2:
        return 29 if (year % 4 == 0 and year % 100 != 0) or year % 400 == 0 else 28
    return 30 if month in (4, 6, 9, 11) else 31


def date_fault(u: list[int], at: int) -> None:
    month = number(u, at + 5, 2)
    if not 1 <= month <= 12:
        raise Refused("MONTH", at + 5)
    day = number(u, at + 8, 2)
    if not 1 <= day <= month_length(number(u, at, 4), month):
        raise Refused("DAY", at + 8)


def time_fault(u: list[int], at: int, offset: int) -> None:
    if number(u, at, 2) > 23:
        raise Refused("HOUR", at)
    if number(u, at + 3, 2) > 59:
        raise Refused("MINUTE", at + 3)
    second = number(u, at + 6, 2)
    if second == 60:
        raise Refused("LEAP_SECOND", at + 6)
    if second > 60:
        raise Refused("SECOND", at + 6)
    if u[offset] in (ord("+"), ord("-")):
        if number(u, offset + 1, 2) > 23:
            raise Refused("OFFSET_HOUR", offset + 1)
        if number(u, offset + 4, 2) > 59:
            raise Refused("OFFSET_MINUTE", offset + 4)


def fraction_length(at: int, offset: int) -> None:
    if offset - at - 9 > 9:
        raise Refused("FRACTION_LENGTH", at + 18)


def time_fields(u: list[int], at: int, offset: int, z: str) -> dict:
    digits = "".join(chr(c) for c in u[at + 9 : offset])
    sign = chr(u[offset])
    minutes = 0 if sign in "Zz" else number(u, offset + 1, 2) * 60 + number(u, offset + 4, 2)
    # -00:00 is the unknown offset under both readings, and Z and z under RFC 9557's alone.
    unknown = (sign == "-" and minutes == 0) or (sign in "Zz" and z == "rfc9557")
    return {"hour": number(u, at, 2), "minute": number(u, at + 3, 2), "second": number(u, at + 6, 2),
            "nanosecond": int((digits + "000000000")[:9]) if digits else 0,
            "offset_minutes": -minutes if sign == "-" else minutes,
            "unknown_offset": unknown}  # fmt: skip


def scan_date(u: list[int]) -> dict:
    end = form(u, 0, "dddd-dd-dd", len(u))
    if end < len(u):
        raise Refused("TRAILING", end)
    date_fault(u, 0)
    return {"year": number(u, 0, 4), "month": number(u, 5, 2), "day": number(u, 8, 2)}


def scan_time(u: list[int], z: str = Z_DEFAULT) -> dict:
    offset = time_form(u, 0, len(u))
    fraction_length(0, offset)
    time_fault(u, 0, offset)
    return time_fields(u, 0, offset, z)


def scan_date_time(u: list[int], z: str = Z_DEFAULT) -> dict:
    to = len(u)
    separator = form(u, 0, "dddd-dd-dd", to)
    if separator == to:
        raise Refused("END", to)
    if u[separator] not in (ord("T"), ord("t")):
        raise Refused("SEPARATOR", separator)
    offset = time_form(u, 11, to)
    fraction_length(11, offset)
    date_fault(u, 0)
    time_fault(u, 11, offset)
    fields = {"year": number(u, 0, 4), "month": number(u, 5, 2), "day": number(u, 8, 2)}
    return fields | time_fields(u, 11, offset, z)


def digits_end(u: list[int], i: int, to: int) -> int:
    while i < to and is_digit(u[i]):
        i += 1
    return i


def component(u: list[int], start: int, end: int, unit: int, extra: int = 0) -> int:
    return int("".join(chr(c) for c in u[start:end])) * unit + extra


def nano_of(u: list[int], at: int, end: int) -> int:
    return int(("".join(chr(c) for c in u[at:end]) + "000000000")[:9])


def ch(u: list[int], i: int) -> str:
    return chr(u[i]) if u[i] < 0x80 else ""


def scan_duration(u: list[int]) -> dict:
    to = len(u)
    negative = to > 0 and u[0] == ord("-")
    i = 1 if negative else 0
    if i == to or u[i] != ord("P"):
        raise Refused("END" if i == to else "DESIGNATOR", i)
    i += 1
    total, past_at, any_component, fraction = 0, -1, False, -1
    unit = {"W": 7 * 86400 * NANOS, "D": 86400 * NANOS, "H": 3600 * NANOS, "M": 60 * NANOS, "S": NANOS}  # fmt: skip

    def add(value: int, start: int) -> None:
        nonlocal total, past_at
        if total <= LONGEST_NANOS < total + value and past_at < 0:
            past_at = start
        total += value

    if i < to and is_digit(u[i]):
        start = i
        i = digits_end(u, i, to)
        if i == to:
            raise Refused("END", i)
        d = ch(u, i)
        if d in ("Y", "M"):
            raise Refused("COMPONENT", i)
        if d not in ("W", "D"):
            raise Refused("DESIGNATOR", i)
        add(component(u, start, i, unit[d]), start)
        any_component = True
        i += 1
        if d == "W" and i < to:
            raise Refused("TRAILING", i)
    if i < to:
        if u[i] != ord("T"):
            raise Refused("DESIGNATOR" if any_component else "DIGIT", i)
        i += 1
        if i == to and any_component:
            raise Refused("END", i)
        passed = 0
        while i < to:
            if not is_digit(u[i]):
                raise Refused("DIGIT", i)
            start = i
            i = digits_end(u, i, to)
            if i == to:
                raise Refused("END", i)
            c = ch(u, i)
            nano, end = 0, i
            if c == ".":
                i += 1
                fraction = i
                if i == to or not is_digit(u[i]):
                    raise Refused("END" if i == to else "DIGIT", i)
                i = digits_end(u, i, to)
                if i == to or u[i] != ord("S"):
                    raise Refused("END" if i == to else "DESIGNATOR", i)
                c = "S"
                nano = nano_of(u, fraction, i)
            rank = {"H": 1, "M": 2, "S": 3}.get(c, 0)
            if rank == 0:
                raise Refused("DESIGNATOR", i)
            if rank <= passed:
                raise Refused("ORDER", i)
            add(component(u, start, end, unit[c], nano), start)
            any_component = True
            passed = rank
            i += 1
            if rank == 3:
                break
        if i < to:
            raise Refused("TRAILING", i)
    if not any_component:
        raise Refused("EMPTY", to)
    if fraction >= 0 and fraction + 9 < to and is_digit(u[fraction + 9]):
        raise Refused("FRACTION_LENGTH", fraction + 9)
    if total > LONGEST_NANOS:
        raise Refused("MAGNITUDE", past_at)
    return {"nanoseconds": str(-total if negative else total)}


def scan_period(u: list[int]) -> dict:
    to = len(u)
    negative = to > 0 and u[0] == ord("-")
    i = 1 if negative else 0
    if i == to or u[i] != ord("P"):
        raise Refused("END" if i == to else "DESIGNATOR", i)
    i += 1
    limit = -INT_MIN if negative else INT_MAX
    total, past_at, passed = 0, -1, 0
    while i < to:
        c = ch(u, i)
        if c == "T":
            raise Refused("COMPONENT", i)
        if not is_digit(u[i]):
            raise Refused("DIGIT", i)
        start = i
        i = digits_end(u, i, to)
        if i == to:
            raise Refused("END", i)
        c = ch(u, i)
        rank = {"Y": 1, "M": 2}.get(c, 0)
        if rank == 0:
            raise Refused("COMPONENT" if c in ("W", "D") else "DESIGNATOR", i)
        if rank <= passed:
            raise Refused("ORDER", i)
        value = component(u, start, i, 12 if rank == 1 else 1)
        if total <= limit < total + value and past_at < 0:
            past_at = start
        total += value
        passed = rank
        i += 1
        if rank == 2:
            break
    if i < to:
        raise Refused("TRAILING", i)
    if passed == 0:
        raise Refused("EMPTY", to)
    if total > limit:
        raise Refused("MONTHS_RANGE", past_at)
    return {"months": -total if negative else total}


def scan(fmt: str, u: list[int], z: str = Z_DEFAULT) -> dict:
    """What ``fmt`` reads of ``u``, under the reading of ``Z`` that a time and a date-time take."""
    return SCANS[fmt](u, z) if fmt in ("time", "date-time") else SCANS[fmt](u)


SCANS = {"date": scan_date, "time": scan_time, "date-time": scan_date_time,
         "duration": scan_duration, "period": scan_period}  # fmt: skip


# The standards, read by regular expressions that share nothing with the scan.

D = "[0-9]"
DATE = rf"({D}{{4}})-({D}{{2}})-({D}{{2}})"
TIME = rf"({D}{{2}}):({D}{{2}}):({D}{{2}})(?:\.({D}+))?(?:([Zz])|([+-])({D}{{2}}):({D}{{2}}))"
SECOND = rf"{D}+(?:\.{D}+)?S"
TIME_FRAG = rf"T(?:{D}+H(?:{D}+M)?(?:{SECOND})?|{D}+M(?:{SECOND})?|{SECOND})"
DAY_TIME = re.compile(rf"-?P(?:{D}+D(?:{TIME_FRAG})?|{TIME_FRAG})")
WEEK = re.compile(rf"P{D}+W")
YEAR_MONTH = re.compile(rf"-?P(?:{D}+Y(?:{D}+M)?|{D}+M)")


def standard_date(text: str) -> dict | None:
    m = re.fullmatch(DATE, text)
    if not m:
        return None
    year, month, day = map(int, m.groups())
    if not 1 <= month <= 12:
        return None
    return (
        {"year": year, "month": month, "day": day}
        if 1 <= day <= calendar.monthrange(year, month)[1]
        else None
    )


def standard_time(text: str, z: str = Z_DEFAULT) -> dict | None:
    m = re.fullmatch(TIME, text)
    if not m:
        return None
    hour, minute, second = int(m[1]), int(m[2]), int(m[3])
    if hour > 23 or minute > 59 or second > 60:
        return None
    offset = 0
    if m[6]:
        oh, om = int(m[7]), int(m[8])
        if oh > 23 or om > 59:
            return None
        offset = (oh * 60 + om) * (-1 if m[6] == "-" else 1)
    nano = Fraction("0." + m[4]) * NANOS if m[4] else Fraction(0)
    return {"hour": hour, "minute": minute, "second": second, "nanosecond": nano,
            "offset_minutes": offset,
            "unknown_offset": (m[6] == "-" and offset == 0) or (bool(m[5]) and z == "rfc9557")}  # fmt: skip


def standard_date_time(text: str, z: str = Z_DEFAULT) -> dict | None:
    if len(text) < 11 or text[10] not in "Tt":
        return None
    date, time = standard_date(text[:10]), standard_time(text[11:], z)
    return None if date is None or time is None else date | time


def standard_duration(text: str) -> dict | None:
    if not (DAY_TIME.fullmatch(text) or WEEK.fullmatch(text)):
        return None
    total = Fraction(0)
    units = {"W": 604800, "D": 86400, "H": 3600, "M": 60, "S": 1}
    body = text.lstrip("-")[1:].replace("T", "")
    for amount, designator in re.findall(r"([0-9.]+)([WDHMS])", body):
        total += Fraction(amount) * units[designator]
    nanos = total * NANOS * (-1 if text.startswith("-") else 1)
    return {"nanos": nanos}


def standard_period(text: str) -> dict | None:
    if not YEAR_MONTH.fullmatch(text):
        return None
    months = sum(int(n) * (12 if d == "Y" else 1) for n, d in re.findall(r"([0-9]+)([YM])", text))
    return {"months": -months if text.startswith("-") else months}


STANDARDS = {"date": standard_date, "time": standard_time, "date-time": standard_date_time,
             "duration": standard_duration, "period": standard_period}  # fmt: skip


def standard_of(fmt: str, text: str, z: str = Z_DEFAULT) -> dict | None:
    """What the standards make of ``text``, under the reading of ``Z`` a time and a date-time take."""
    if fmt in ("time", "date-time"):
        return STANDARDS[fmt](text, z)
    return STANDARDS[fmt](text)


def agrees(fmt: str, scanned: dict, standard: dict) -> bool:
    if fmt == "duration":
        return int(scanned["nanoseconds"]) == standard["nanos"]
    return scanned == standard


# Writing


def fraction_text(nano: int) -> str:
    return "" if nano == 0 else "." + f"{nano:09d}".rstrip("0")


def offset_text(minutes: int, unknown: bool, z: str) -> str:
    """The offset's text. Under RFC 9557's reading the unknown offset is ``Z`` and a known zero
    ``+00:00``; under RFC 3339's a known zero is ``Z`` and the unknown offset ``-00:00``."""
    if minutes == 0:
        if z == "rfc9557":
            return "Z" if unknown else "+00:00"
        return "-00:00" if unknown else "Z"
    return ("-" if minutes < 0 else "+") + f"{abs(minutes) // 60:02d}:{abs(minutes) % 60:02d}"


def date_text(v: dict) -> str:
    return f"{v['year']:04d}-{v['month']:02d}-{v['day']:02d}"


def time_text(v: dict, z: str) -> str:
    return (f"{v['hour']:02d}:{v['minute']:02d}:{v['second']:02d}{fraction_text(v['nanosecond'])}"
            + offset_text(v["offset_minutes"], v.get("unknown_offset", False), z))  # fmt: skip


def duration_text(total: int) -> str:
    if total == 0:
        return "PT0S"
    whole, frac = divmod(abs(total), NANOS)
    hours, rest = divmod(whole, 3600)
    minutes, second = divmod(rest, 60)
    out = ("-" if total < 0 else "") + "PT"
    out += f"{hours}H" if hours else ""
    out += f"{minutes}M" if minutes else ""
    if second or frac:
        out += f"{second}{fraction_text(frac)}S"
    return out


def period_text(months: int) -> str:
    if months == 0:
        return "P0M"
    years, rest = divmod(abs(months), 12)
    return (
        ("-" if months < 0 else "")
        + "P"
        + (f"{years}Y" if years else "")
        + (f"{rest}M" if rest else "")
    )


def written(fmt: str, v: dict, z: str = Z_DEFAULT) -> str:
    if fmt == "date":
        return date_text(v)
    if fmt == "time":
        return time_text(v, z)
    if fmt == "date-time":
        return date_text(v) + "T" + time_text(v, z)
    if fmt == "duration":
        return duration_text(int(v["nanoseconds"]))
    return period_text(v["months"])


def write_value(fmt: str, v: dict, z: str = Z_DEFAULT):
    """What a format writes for a value that may be wider than a read gives: ``("written", text)``
    or ``("refused", reason)``."""
    if fmt in ("date", "date-time") and not 0 <= v["year"] <= 9999:
        return ("refused", "YEAR")
    if fmt == "duration" and abs(int(v["nanoseconds"])) > LONGEST_NANOS:
        return ("refused", "MAGNITUDE")
    if fmt == "period" and not INT_MIN <= v["months"] <= INT_MAX:
        return ("refused", "MONTHS_RANGE")
    return ("written", written(fmt, v, z))


def write_under(fmt: str, v: dict, options: dict):
    """What a format made with ``options`` writes for a value, by the rule of a write: the value
    is judged as the read of the text it would write is, in the read's order, a length first. It
    answers ``("written", text)``, ``("reason", reason)`` for a writer's reason, or
    ``("constraint", name, count)``, the count the code points of that text where ``name`` bounds a
    length. A value the form cannot spell, or the library cannot hold, is refused for its writer's
    reason first, before the lengths and every option: it has no text to judge, or is past the
    library's range whatever its text's length."""
    z = options.get("z_reading", Z_DEFAULT)
    answer = write_value(fmt, v, z)
    if answer[0] == "refused":
        return ("reason", answer[1])
    text = answer[1]
    units = lc.code_points(text)
    # The text written reads back as the value, by the scan and by the standard's means: a write
    # appends a text that the same parser reads as the same value.
    standard = standard_of(fmt, text, z)
    if scan(fmt, units, z) != v or standard is None or not agrees(fmt, v, standard):
        raise SystemExit(f"{fmt} {v}: written {text!r}, which reads back otherwise")
    length = length_refusal(fmt, options, len(units))
    if length:
        return ("constraint", length, len(units))
    broken = constraint(fmt, options, v)
    return ("constraint", broken, None) if broken else ("written", text)


def counted_twice(text: str, octets: bytes | None) -> int:
    """The code points of the text a case reads, the count of a refusal for a length: Python's
    decoder, which puts one U+FFFD for each maximal subpart of ill-formed UTF-8, and the table of
    well-formed sequences, which ``epoch_seconds`` counts by; for a text, its code points and the
    UTF-16 units less the pairs among them."""
    if octets is not None:
        first, second = (
            len(octets.decode("utf-8", "replace")),
            epoch_seconds.utf8_code_points(octets),
        )
    else:
        units = text.encode("utf-16-le", "surrogatepass")
        pairs = sum(1 for c in text if ord(c) > 0xFFFF)
        first, second = len(lc.code_points(text)), len(units) // 2 - pairs
    if first != second:
        raise SystemExit(f"{text!r} {octets!r}: counted {first} and {second} code points")
    return first


# Options


def key(fmt: str, v: dict):
    """A value's place in the order a format's bounds compare in."""
    if fmt == "date":
        return (v["year"], v["month"], v["day"])
    if fmt == "time":
        local = (v["hour"] * 3600 + v["minute"] * 60 + v["second"]) * NANOS + v["nanosecond"]
        return (local - v["offset_minutes"] * 60 * NANOS) % (86400 * NANOS)
    if fmt == "date-time":
        days = ordinal(v["year"], v["month"], v["day"])
        minutes = days * 1440 + v["hour"] * 60 + v["minute"] - v["offset_minutes"]
        return (minutes * 60 + v["second"]) * NANOS + v["nanosecond"]
    if fmt == "duration":
        return int(v["nanoseconds"])
    return v["months"]


def ordinal(year: int, month: int, day: int) -> int:
    days = year * 365 + (year + 3) // 4 - (year + 99) // 100 + (year + 399) // 400
    return days + sum(month_length(year, m) for m in range(1, month)) + day


def bound(fmt: str, text: str):
    return key(fmt, scan(fmt, lc.code_points(text)))


def length_refusal(fmt: str, options: dict, length: int) -> str | None:
    """The option a text of ``length`` code points breaks."""
    if fmt not in SPANS:
        return None
    if length < options.get("min_length", 0):
        return "min_length"
    return "max_length" if length > options.get("max_length", MAX_LENGTH) else None


def builds(fmt: str, options: dict) -> bool:
    # The reading of Z is an option of a time and a date-time alone, one of two values; it admits
    # and refuses no value.
    if "z_reading" in options and (
        fmt not in ("time", "date-time") or options["z_reading"] not in Z_READINGS
    ):
        return False
    if fmt in SPANS:
        # No span is empty, so a greatest length of 0 admits nothing.
        least = options.get("min_length", 0)
        if least < 0 or not max(least, 1) <= options.get("max_length", MAX_LENGTH) <= UPPER:
            return False
    if "min" in options and "exclusive_min" in options:
        return False
    if "max" in options and "exclusive_max" in options:
        return False
    digits = options.get("fraction_digits")
    if digits is not None and not 0 <= digits <= 9:
        return False
    step = options.get("multiple_of")
    if step is not None and bound(fmt, step) <= 0:
        return False
    lower = options.get("min", options.get("exclusive_min"))
    upper = options.get("max", options.get("exclusive_max"))
    if lower is not None and upper is not None:
        lo, hi = bound(fmt, lower), bound(fmt, upper)
        if lo > hi or (lo == hi and ("exclusive_min" in options or "exclusive_max" in options)):
            return False
    return True


def constraint(fmt: str, options: dict, v: dict) -> str | None:
    nanoseconds = int(v["nanoseconds"]) if fmt == "duration" else v.get("nanosecond", 0)
    if "fraction_digits" in options and nanoseconds % 10 ** (9 - options["fraction_digits"]):
        return "fraction_digits"
    k = key(fmt, v)
    if "min" in options and k < bound(fmt, options["min"]):
        return "min"
    if "exclusive_min" in options and k <= bound(fmt, options["exclusive_min"]):
        return "exclusive_min"
    if "max" in options and k > bound(fmt, options["max"]):
        return "max"
    if "exclusive_max" in options and k >= bound(fmt, options["exclusive_max"]):
        return "exclusive_max"
    if "multiple_of" in options and abs(k) % bound(fmt, options["multiple_of"]):
        return "multiple_of"
    return None


# Cases


# The library's choices, each a family: a case on which the scan and the standards differ is put in
# the family of its difference, wherever it was drawn, and a difference none names stops the writer.
CHOICES = {
    "choice-leap-second": "Second 60, which RFC 3339 sections 5.6 and 5.7 admit and the library refuses"
    " with a reason of its own, as its README states and its owner has ruled.",
    "choice-fraction-length": "Fractions of a second of ten digits or more, which RFC 3339 and XML Schema"
    " admit and the library refuses whatever the digits, finer than a nanosecond.",
    "choice-duration-forms": "Duration forms on which RFC 3339 Appendix A, XML Schema 1.1 Part 2"
    " section 3.4.27 and the library differ, and a T with nothing after it, which all three refuse.",
    "choice-length-limit": "Durations and periods at the length limit and past it, by default, set lower, set"
    " higher and to its upper bound, and below and at a least length, spans and not, in ASCII and beyond"
    " it, a length being the code points of the text; and lengths that admit nothing.",
    "choice-span-range": "Spans past the library's range, a duration past 2^63 - 1 nanoseconds and a"
    " period past an int of months, refused though both standards admit them.",
    "choice-z-reading": "A time and a date-time with Z, z, +00:00 and -00:00, read and written under"
    " each reading of Z, RFC 9557's by default and RFC 3339's as first written.",
    "choice-writing": "Values of each format written as text, in the library's own form: the fewest"
    " fraction digits, a zero offset as the reading of Z writes it, hours carrying days, years carrying"
    " months.",
}


# Drawn cases kept in the choice- family whose ids they hold, though the scan and the standards agree on
# each: P1DT, a T with nothing after it, which the library once admitted.
KEPT = {("duration-grammar", "duration", "P1DT"): "choice-duration-forms"}


def choice(fmt: str, answer, standard) -> str | None:
    if isinstance(answer, Refused) and standard is not None:
        named = {"LEAP_SECOND": "choice-leap-second", "FRACTION_LENGTH": "choice-fraction-length",
                 "MAGNITUDE": "choice-span-range", "MONTHS_RANGE": "choice-span-range"}  # fmt: skip
        if answer.reason in named:
            return named[answer.reason]
    return "choice-duration-forms" if fmt == "duration" else None


class Writer:
    def __init__(self):
        self.families: dict[str, lc.Family] = {}
        self.disputed: dict[str, list[dict]] = {}
        self.counters: dict[str, int] = {}
        self.current = ""

    def family(self, name: str, about: str | None = None) -> None:
        if name not in self.families:
            self.families[name] = lc.Family(name, about or CHOICES[name], [])
        self.current = name

    def add(self, family: str, group: str, case: dict) -> dict:
        if family not in self.families:
            self.families[family] = lc.Family(family, CHOICES[family], [])
        k = f"{family}.{group}"
        self.counters[k] = self.counters.get(k, 0) + 1
        case = {"id": f"{k}.{self.counters[k]}"} | case
        self.families[family].cases.append(case)
        return case

    def read(
        self,
        group: str,
        fmt: str,
        text: str,
        options: dict | None = None,
        octets: bytes | None = None,
    ):
        family = self.current
        assert not options or builds(fmt, options), options
        z = (options or {}).get("z_reading", Z_DEFAULT)
        units = list(octets) if octets is not None else lc.code_points(text)
        # A lone surrogate is one code point, and octets count one a well-formed character and one a
        # maximal subpart of an ill-formed sequence, the U+FFFD a decoder puts in its place.
        counted = octets.decode("utf-8", "replace") if octets is not None else text
        length = length_refusal(fmt, options or {}, len(counted))
        if length and family != "choice-length-limit":
            raise SystemExit(
                f"{family}: {fmt} {text!r}: of a length refused, in a family not of it"
            )
        try:
            answer = scan(fmt, units, z)
        except Refused as r:
            answer = r
        if octets is None:
            standard = standard_of(fmt, text, z)
            accepted = not isinstance(answer, Refused)
            if (family, fmt, text) in KEPT:
                family = KEPT[family, fmt, text]
                group = f"{self.current}-{group}"
            elif accepted != (standard is not None) and not family.startswith("choice-"):
                family = choice(fmt, answer, standard)
                if family is None:
                    raise SystemExit(f"{self.current}: {fmt} {text!r}: the scan answers {vars_of(answer)},"
                                     f" the standard {standard!r}")  # fmt: skip
                group = f"{self.current}-{group}"
            if accepted and standard is not None and not agrees(fmt, answer, standard):
                raise SystemExit(
                    f"{fmt} {text!r}: the scan reads {answer}, the standard {standard}"
                )
        case: dict = {"format": fmt}
        if options:
            case["options"] = options
        if octets is not None:
            case["octets"] = octets.hex()
        else:
            case["input"] = lc.text(text)
        if length:
            case["refused"] = {"constraint": length, "count": counted_twice(text, octets)}
        elif isinstance(answer, Refused):
            case["refused"] = {"reason": answer.reason, "index": answer.index}
        else:
            broken = constraint(fmt, options or {}, answer)
            if broken:
                case["refused"] = {"constraint": broken}
            else:
                case["accepted"] = answer
                case["written"] = written(fmt, answer, z)
        return self.add(family, group, case)

    def value(self, group: str, fmt: str, value: dict, options: dict | None = None) -> dict:
        assert not options or builds(fmt, options), options
        case: dict = {"format": fmt}
        if options:
            case["options"] = options
        case["value"] = value
        answer = write_under(fmt, value, options or {})
        if answer[0] == "written":
            case["written"] = answer[1]
        elif answer[0] == "reason":
            case["refused"] = {"reason": answer[1]}
        elif answer[1] in LENGTHS:
            case["refused"] = {"constraint": answer[1], "count": answer[2]}
        else:
            case["refused"] = {"constraint": answer[1]}
        return self.add(self.current, group, case)

    def retire(self, group: str) -> None:
        """Takes the next id of the group without a case: an id taken out is never given again."""
        k = f"{self.current}.{group}"
        self.counters[k] = self.counters.get(k, 0) + 1

    def refuse_options(self, group: str, fmt: str, options: dict) -> None:
        assert not builds(fmt, options), options
        self.add(
            self.current, group, {"format": fmt, "options": options, "refused": {"options": True}}
        )


def vars_of(answer) -> object:
    return (answer.reason, answer.index) if isinstance(answer, Refused) else answer


def families() -> tuple[list[lc.Family], list[lc.Family]]:
    w = Writer()
    rfc_examples(w)
    dates(w)
    times(w)
    date_times(w)
    first_fault(w)
    durations(w)
    periods(w)
    octets(w)
    options(w)
    module_tables(w)
    sampled(w)
    choice_leap_second(w)
    choice_fraction_length(w)
    choice_duration_forms(w)
    choice_span_range(w)
    choice_writing(w)
    choice_length_limit(w)
    choice_z_reading(w)
    host_patterns(w)
    host_values(w)
    writing_options(w)
    epoch_seconds.cases(w)
    epoch_seconds.coverage([c for f in w.families.values() for c in f.cases])
    hold_default_lengths([c for f in w.families.values() for c in f.cases])
    apply_disputes(w)
    disputed = [lc.Family(name, f"The cases of {name} on which the Java module and this suite"
                          " differ.", cases) for name, cases in w.disputed.items()]  # fmt: skip
    return list(w.families.values()), disputed


# The constraints on the value read, which the read of a case leaves out to have the value.
ON_THE_VALUE = ("fraction_digits", "min", "exclusive_min", "max", "exclusive_max", "multiple_of")


def again_length(case: dict) -> tuple[str, int] | None:
    """For a case refused for a constraint on the value read, of a format with lengths, whose
    case sets no max_length: the format and the code points of the text its value is written
    again as, under all the case's options; None for any other case, or where no read gives the
    value."""
    refused, options = case.get("refused"), case.get("options", {})
    if not isinstance(refused, dict) or refused.get("constraint") not in ON_THE_VALUE:
        return None
    if "input" not in case and "octets" not in case:
        return None
    fmt = case["format"]
    if "max_length" in options or fmt not in (*SPANS, epoch_seconds.FORMAT):
        return None
    if fmt == epoch_seconds.FORMAT:
        kept = {k: v for k, v in options.items() if k not in epoch_seconds.BOUNDS}
        widest = {"min": -epoch_seconds.WIDEST, "max": epoch_seconds.WIDEST}
        read = epoch_seconds.answer({**case, "options": kept | widest})
        return (fmt, len(str(read[1]))) if read[0] == "accepted" else None
    units = (
        list(bytes.fromhex(case["octets"])) if "octets" in case else lc.code_points(case["input"])
    )
    text = written(fmt, scan(fmt, units), options.get("z_reading", Z_DEFAULT))
    return (fmt, len(lc.code_points(text)))


def hold_default_lengths(cases: list[dict]) -> dict[str, int]:
    """The contract's A value written again past a default length: no case refused for a
    constraint on the value read has a value whose text, written again under all the case's
    options, breaks the max_length held by its default, which the case does not set. Such a write
    is a value case of its own. A case that would be one stops the writer. Answers the longest such
    text of each format."""
    longest: dict[str, int] = {}
    for case in cases:
        found = again_length(case)
        if found is None:
            continue
        fmt, count = found
        longest[fmt] = max(longest.get(fmt, 0), count)
        if count > MAX_LENGTH:
            raise SystemExit(
                f"{case['id']}: refused for {case['refused']['constraint']}, and its value is written"
                f" again in {count} code points, past the default max_length of {MAX_LENGTH}: state"
                " that write as a value case of its own"
            )
    return longest


# Cases the Java module answers otherwise, by id, with what it answers; none at present.
DISPUTES: dict[str, str] = {}


def apply_disputes(w: Writer) -> None:
    for family in w.families.values():
        kept = []
        for case in family.cases:
            if case["id"] in DISPUTES:
                w.disputed.setdefault(family.name, []).append(
                    case | {"dispute": DISPUTES[case["id"]]}
                )
            else:
                kept.append(case)
        family.cases[:] = kept


def rfc_examples(w: Writer) -> None:
    w.family(
        "rfc-examples",
        "RFC 3339 section 5.8's examples that the library reads, whole and as"
        " their full-date and full-time.",
    )
    for text in [
        "1985-04-12T23:20:50.52Z",
        "1996-12-19T16:39:57-08:00",
        "1937-01-01T12:00:27.87+00:20",
    ]:
        w.read("date-time", "date-time", text)
        w.read("date", "date", text[:10])
        w.read("time", "time", text[11:])


def edits(text: str, replacements: str) -> list[str]:
    """``text`` with each character in turn put to each of ``replacements``, then cut at each length,
    then with one more character after it."""
    out = []
    for i in range(len(text)):
        for r in replacements:
            if r != text[i]:
                out.append(text[:i] + r + text[i + 1 :])
    out += [text[:n] for n in range(len(text))]
    out += [text + "0", text + "Z", text + " "]
    return out


def dates(w: Writer) -> None:
    w.family(
        "date-grammar",
        "A full-date with each character put to a digit, a separator, a letter,"
        " a space and characters beyond ASCII, cut at each length, and continued.",
    )
    for text in edits("2026-01-31", "5-:/xT \u00e9\uff12\u0661"):
        w.read("date", "date", text)
    for text in ["+2026-01-31", "-2026-01-31", "20260-01-31", "2026-1-31", "2026-01-1", "26-01-31",
                 "2026-01-31T", "2026-01-31Z", "\t2026-01-31", "2026\u201301-31", "2026-01-31\u0000"]:  # fmt: skip
        w.read("date", "date", text)
    w.family(
        "date-fields",
        "Every month from 00 to 13 and the days about each month's end, in leap and"
        " common years and centuries, and February and the year's ends in years 0000 to 9999.",
    )
    for year in [1900, 2000, 2023, 2024]:
        for month in range(14):
            for day in [0, 1, 28, 29, 30, 31, 32] if 1 <= month <= 12 else [1]:
                w.read("date", "date", f"{year:04d}-{month:02d}-{day:02d}")
    for year in [0, 1, 4, 100, 400, 2100, 9999]:
        for month, day in [(0, 1), (13, 1), (1, 31), (2, 28), (2, 29), (2, 30), (12, 31), (12, 32)]:
            w.read("year", "date", f"{year:04d}-{month:02d}-{day:02d}")
    for month in range(1, 13):
        last = calendar.monthrange(2026, month)[1]
        for day in (last, last + 1):
            w.read("last-day", "date", f"2026-{month:02d}-{day:02d}")
    for text in ["2026-99-99", "2026-00-00", "2026-13-00", "2026-02-99"]:
        w.read("both", "date", text)


def times(w: Writer) -> None:
    w.family(
        "time-grammar",
        "A full-time with each character put to a digit, a separator, a letter,"
        " a space and characters beyond ASCII, cut at each length, and continued.",
    )
    for base in ["12:34:56Z", "12:34:56.789+05:30", "12:34:56-08:00"]:
        for text in edits(base, "5:.-+Zz \u00e9\u2212"):
            w.read("time", "time", text)
    for text in ["12:34:56", "12:34:56.", "12:34:56.Z", "12:34:56.5", "12:34:56+0530", "12:34:56+05",
                 "12:34:56+05:3", "12:34:56 Z", "12:34:56UTC", "12:34:56GMT", "12:34Z", "1:02:03Z",
                 "12:34:56.5.5Z", "12:34:56,5Z", "T12:34:56Z", "12:34:56Zz", "12:34:56+05:30Z"]:  # fmt: skip
        w.read("time", "time", text)
    w.family(
        "time-fields",
        "Each field of a time at the edges of its range and past them: hour,"
        " minute and second, and the offset's hour and minute.",
    )
    for hour in [0, 9, 10, 19, 20, 23, 24, 29, 99]:
        w.read("hour", "time", f"{hour:02d}:00:00Z")
    for minute in [0, 9, 50, 59, 60, 99]:
        w.read("minute", "time", f"00:{minute:02d}:00Z")
    for second in [0, 9, 50, 59, 61, 69, 99]:
        w.read("second", "time", f"00:00:{second:02d}Z")
    for sign in "+-":
        for oh in [0, 1, 12, 17, 18, 19, 23, 24, 99]:
            for om in [0, 30, 59, 60]:
                w.read("offset", "time", f"10:15:30{sign}{oh:02d}:{om:02d}")
    for text in ["24:60:61+24:60", "23:60:61+24:60", "23:59:61+24:60", "23:59:59+24:60", "23:59:59+23:60"]:  # fmt: skip
        w.read("first", "time", text)
    w.family(
        "fractions",
        "A time's fraction of one to nine digits, read to nanoseconds and written"
        " in the fewest digits that state it.",
    )
    for n in range(1, 10):
        for digits in ["1" * n, "0" * (n - 1) + "1", "9" * n, "0" * n, "5" + "0" * (n - 1), "123456789"[:n]]:  # fmt: skip
            w.read("time", "time", f"23:59:59.{digits}Z")
            w.read("date-time", "date-time", f"2026-12-31T23:59:59.{digits}+01:00")
    w.family(
        "offsets",
        "Offsets of every kind: Z, z, +00:00 and -00:00, read as RFC 9557 has them, and the"
        " widest RFC 3339 writes, past the eighteen hours some hosts hold.",
    )
    for offset in ["Z", "z", "+00:00", "-00:00", "+00:01", "-00:01", "+05:30", "-05:30", "+14:00", "-12:00",
                   "+18:00", "-18:00", "+18:01", "-18:01", "+20:00", "-20:00", "+23:59", "-23:59"]:  # fmt: skip
        w.read("time", "time", f"21:30:00{offset}")
        w.read("date-time", "date-time", f"2026-12-31T21:30:00{offset}")
        w.read("date-time-edge", "date-time", f"0000-01-01T00:00:00.5{offset}")
        w.read("date-time-edge", "date-time", f"9999-12-31T23:59:59.999999999{offset}")


def date_times(w: Writer) -> None:
    w.family(
        "date-time-grammar",
        "A date-time with each character put to another, its separator T, t,"
        " a space and others, its parts cut and continued, and the order its faults are judged in.",
    )
    for text in edits("2026-01-31T12:34:56Z", "5-:Tt .\u00e9"):
        w.read("date-time", "date-time", text)
    for sep in ["T", "t", " ", "_", "Z", "\u00a0", "TT", ""]:
        w.read("separator", "date-time", f"2026-01-31{sep}12:34:56Z")
    for text in ["2026-01-31", "2026-01-31T", "2026-01-31T12", "2026-01-31T12:34:56", "2026-01-31T12:34:56.",
                 "2026-01-31t12:34:56z", "2026-01-31T12:34:56.123456789-23:59"]:  # fmt: skip
        w.read("parts", "date-time", text)


def first_fault(w: Writer) -> None:
    w.family(
        "first-fault",
        "Texts breaking two rules, refused for the one judged first: the form"
        " from the left, then the fraction's length, then each field from the left.",
    )
    for text in ["2026-13-32T25:61:61+24:60", "2026-02-30T24:00:00Z", "2026-13-01T24:00:00Z",
                 "2026-01-01T24:60:00Z", "2026-01-01T23:60:61Z", "2026-01-01T23:59:61+24:00",
                 "2026-01-01T23:59:59+24:61", "2026-01-01T23:59:59+23:61", "2026-13-01T00:00:00.1234567890Z",
                 "2026-13-01T00:00:00.1234567890", "2026-13-01T00:00:00", "2026-13-01X00:00:00Z",
                 "2026-13-01T00:00:00Zx", "2026-02-29T23:59:60Z", "2026-01-01T23:59:60+24:00"]:  # fmt: skip
        w.read("date-time", "date-time", text)
    for text in ["24:60:60Z", "23:60:60Z", "23:59:60+24:00", "25:00:00.1234567890Z", "25:00:00.1234567890",
                 "25:00:00Zz", "99:99:99+99:99"]:  # fmt: skip
        w.read("time", "time", text)
    for text in ["2026-13-32x", "2026-13-3", "2026-00-00"]:
        w.read("date", "date", text)
    for text in ["P1Y1Y", "PT1M1H1H", "PT0.1234567890M", "-P", "PT1H1H0.1234567890S", "PT99999999999999999999H1H",
                 "P99999999999999999999DT0.0000000000S"]:  # fmt: skip
        w.read("duration", "duration", text)
    for text in ["P1M1Y", "P99999999999Y1Y", "P99999999999Y1M1Y", "-P1D"]:
        w.read("period", "period", text)


def durations(w: Writer) -> None:
    w.family(
        "duration-grammar",
        "A duration with each character put to a digit, a designator, a sign"
        " or a character beyond ASCII, cut at each length, and continued.",
    )
    for base in ["P1DT2H3M4.5S", "PT36H", "P2W", "-PT0.5S"]:
        for text in edits(base, "1WDTHMSY.-+ \u00e9"):
            w.read("duration", "duration", text)
    w.family(
        "duration-values",
        "Durations of each component and their sums, read to seconds and"
        " nanoseconds as a signed count of seconds holds them, and written in hours.",
    )
    for text in ["PT0S", "P0D", "-PT0S", "PT0H", "PT0M", "PT0.0S", "P0DT0H0M0S", "PT1S", "PT1M", "PT1H", "P1D",
                 "PT90M", "PT1H30M", "P0DT5400S", "PT59S", "PT60S", "PT3600S", "PT86400S", "P1DT1H1M1S",
                 "P1DT1H1M1.5S", "-P1DT1H1M1.5S", "-PT1.5S", "-PT0.000000001S", "PT0.000000001S",
                 "PT10.12S", "PT1H30S", "PT1M1S", "P9DT1H", "PT100H0.000000001S", "P365D",
                 "P10000D", "PT2562047H47M16.854775807S", "-PT2562047H47M16.854775807S", "P106751D",
                 "P106751DT23H47M16.854775807S", "-P106751DT23H47M16.854775807S", "PT9223372036.854775807S",
                 "PT00001S", "P007D", "PT000.000S", "PT1.100S", "PT0.999999999S", "-PT0.999999999S"]:  # fmt: skip
        w.read("duration", "duration", text)


def periods(w: Writer) -> None:
    w.family(
        "period-grammar",
        "A period with each character put to a digit, a designator, a sign or"
        " a character beyond ASCII, cut at each length, and continued.",
    )
    for base in ["P1Y2M", "-P18M", "P3Y"]:
        for text in edits(base, "1YMDWT.-+ \u00e9"):
            w.read("period", "period", text)
    w.family(
        "period-values",
        "Periods of years, months and both, read to a signed number of months"
        " and written with years carrying every twelve.",
    )
    for text in ["P0Y", "P0M", "-P0M", "P0Y0M", "P1Y", "P12M", "P1Y6M", "P18M", "P6M", "-P3M", "-P1Y6M",
                 "P2147483647M", "-P2147483648M", "P178956970Y7M", "-P178956970Y8M", "P11M", "P13M",
                 "P0Y12M", "P001Y", "P10Y11M", "P100Y", "P1Y0M"]:  # fmt: skip
        w.read("period", "period", text)


def octets(w: Writer) -> None:
    w.family(
        "octets",
        "Octets that are no UTF-8, read where a text's octets are: refused at the first"
        " octet out of place, the index counting octets.",
    )
    cases = [("date", "2026-0", "-01"), ("date", "", "026-01-01"), ("date", "2026-01-01", ""),
             ("time", "12:3", "4:56Z"), ("time", "12:34:56", ""), ("time", "12:34:56.5", "Z"),
             ("date-time", "2026-01-01", "12:00:00Z"), ("date-time", "2026-01-01T12:00:00", ""),
             ("duration", "P", "1D"), ("duration", "PT1", "H"), ("period", "P1", "Y"), ("period", "", "P1Y")]  # fmt: skip
    for fmt, before, after in cases:
        for bad in (b"\xff", b"\x80", b"\xc3", b"\xed\xa0\x80"):
            w.read(fmt, fmt, "", octets=before.encode() + bad + after.encode())
    # A text or two of each format, and an octet or more that are no UTF-8 in each place of it.
    stems = [("date", b"2026-01-01"), ("time", b"12:34:56.5+01:30"), ("time", b"12:34:56Z"),
             ("date-time", b"2026-01-01T12:34:56.5-01:30"), ("duration", b"-P1DT2H3M4.5S"),
             ("duration", b"P3W"), ("period", b"-P1Y2M")]  # fmt: skip
    cuts = [b"\xc2", b"\xe2\x82", b"\xf0\x9f\x98"]
    wholes = ["\u00e9".encode(), "\U0001f600".encode()]
    for fmt, stem in stems:

        def add(group: str, *texts: bytes, fmt: str = fmt, options: dict | None = None) -> None:
            for text in texts:
                w.read(f"{fmt}.{group}", fmt, "", options, octets=text)

        n = len(stem)
        # An octet that continues no character, before each character, at the end, and in place of each.
        add("added", *(stem[:at] + b"\xbf" + stem[at:] for at in range(n + 1)))
        add("placed", *(stem[:at] + b"\xbf" + stem[at + 1 :] for at in range(n)))
        add("alone", b"\xbf" * n, b"\xff" * n, b"\xc3" * n)
        # One that begins a character and is not continued to its end, where the text ends.
        for cut in cuts:
            add("cut", stem[:-1] + cut, stem + cut)
        # A whole character beyond ASCII beside a fault.
        for whole in wholes:
            add("whole", whole + b"\xbf" + stem, b"\xbf" + whole + stem[1:])
            add("whole", stem[:2] + whole + b"\xff" + stem[2:], stem[:-1] + whole + b"\xbf")
            add("whole", stem + whole + b"\xbf", stem + b"\xbf" + whole)
    for fmt in READS:
        for text in [b"\x80", b"\xff", *cuts]:
            w.read(f"{fmt}.alone", fmt, "", octets=text)
    # Beside a fault in ASCII. The form is judged from the left, before a field, a fraction's length
    # and a magnitude, and all of them before an option of the value.
    faults = {
        "date": [b"2026-13-01\xbf", b"2026-13-0\xbf", b"2026-02-30\xff", b"2026/01\xbf01",
                 b"2026\xbf01/01", b"2026-01-01 \xbf", b"20260101\xbf"],
        "time": [b"25:00:00Z\xbf", b"12:34:60\xbf", b"12:34:60Z\xff", b"12:34:56.1234567890\xbf",
                 b"12:34:56.1234567890Z\xbf", b"12:34:56.123456789\xbfZ", b"12:34:56.\xbf",
                 b"12:34:56+24:00\xbf", b"12-34:56\xbf", b"12\xbf34-56Z"],
        "date-time": [b"2026-13-01T12:00:00Z\xbf", b"2026-13-01\xbf12:00:00Z", b"2026-01-01 12:00:00\xbf",
                      b"2026-01-01T25:00:00\xbf", b"2026-01-01T12:00:00.1234567890\xbf",
                      b"2026-01-01T12:34:60Z\xbf", b"2026/01-01\xbf"],
        "duration": [b"PT1.1234567890\xbf", b"PT1.1234567890S\xbf", b"PT99999999999999999999S\xbf",
                     b"PT99999999999999999999\xbf", b"P1Y\xbf", b"P1\xbfY", b"PT\xbf", b"P1W\xbf", b"PT1S2\xbf"],
        "period": [b"P99999999999Y\xbf", b"P99999999999\xbf", b"P1M2\xbf", b"P1D\xbf", b"P1\xbfD", b"P\xbf"],
    }  # fmt: skip
    bounds = {"date": "2030-01-01", "time": "23:00:00Z", "date-time": "2030-01-01T00:00:00Z",
              "duration": "P2D", "period": "P9Y"}  # fmt: skip
    whole_texts = {"date": b"2026-01-01", "time": b"12:34:56Z", "date-time": b"2026-01-01T12:34:56Z",
                   "duration": b"P1D", "period": b"P1Y"}  # fmt: skip
    for fmt, texts in faults.items():
        for text in texts:
            w.read(f"{fmt}.order", fmt, "", octets=text)
        for bad in (b"\xbf", b"\xff"):
            w.read(f"{fmt}.options", fmt, "", {"min": bounds[fmt]}, octets=whole_texts[fmt] + bad)


def options(w: Writer) -> None:
    w.family(
        "options",
        "Each option of each format at its bound and either side, together, after a"
        " text refused for its form, and options that admit nothing, which build no parser.",
    )
    date_opts = [{"min": "2026-01-01"}, {"exclusive_min": "2026-01-01"}, {"max": "2026-12-31"},
                 {"exclusive_max": "2026-12-31"}, {"min": "2026-01-01", "max": "2026-12-31"},
                 {"min": "2026-06-15", "max": "2026-06-15"}, {"exclusive_min": "2025-12-31", "exclusive_max": "2027-01-01"}]  # fmt: skip
    for opts in date_opts:
        for text in ["2025-12-31", "2026-01-01", "2026-01-02", "2026-06-15", "2026-12-30", "2026-12-31",
                     "2027-01-01", "2026-13-01"]:  # fmt: skip
            w.read("date", "date", text, opts)
    time_opts = [{"fraction_digits": 0}, {"fraction_digits": 3}, {"fraction_digits": 9}, {"min": "09:00:00Z"},
                 {"exclusive_min": "09:00:00Z"}, {"max": "17:00:00+01:00"}, {"exclusive_max": "17:00:00Z"},
                 {"min": "09:00:00Z", "max": "17:00:00Z", "fraction_digits": 3},
                 {"min": "02:00:00+20:00", "max": "23:30:00Z"}]  # fmt: skip
    for opts in time_opts:
        for text in ["08:59:59.999Z", "09:00:00Z", "09:00:00.001Z", "10:00:00+01:00", "12:00:00.5Z",
                     "12:00:00.0001Z", "16:00:00Z", "17:00:00Z", "18:00:00+01:00", "17:00:00.000000001Z",
                     "03:30:00+20:00", "23:00:00Z", "25:00:00Z"]:  # fmt: skip
            w.read("time", "time", text, opts)
    dt_opts = [{"fraction_digits": 0}, {"fraction_digits": 6}, {"min": "2026-01-01T00:00:00Z"},
               {"exclusive_min": "2026-01-01T00:00:00Z"}, {"max": "2026-01-01T00:00:00+01:00"},
               {"exclusive_max": "2026-01-01T00:00:00Z"},
               {"min": "2025-12-31T23:00:00-01:00", "max": "2026-01-01T00:00:00.5Z", "fraction_digits": 1}]  # fmt: skip
    for opts in dt_opts:
        for text in ["2025-12-31T23:59:59.999999999Z", "2026-01-01T00:00:00Z", "2026-01-01T01:00:00+01:00",
                     "2025-12-31T23:00:00-01:00", "2026-01-01T00:00:00.5Z", "2026-01-01T00:00:00.000001Z",
                     "2026-01-01T00:00:00.0000001Z", "2026-01-01T19:00:00+20:00", "2026-01-01T00:00:00-00:00",
                     "2026-02-30T00:00:00Z"]:  # fmt: skip
            w.read("date-time", "date-time", text, opts)
    dur_opts = [{"fraction_digits": 0}, {"fraction_digits": 3}, {"min": "PT0S"}, {"exclusive_min": "PT0S"},
                {"max": "PT8H"}, {"exclusive_max": "PT8H"}, {"multiple_of": "PT15M"}, {"multiple_of": "PT0.001S"},
                {"min": "-PT1H", "max": "P1D", "multiple_of": "PT1H"},
                {"min": "PT0S", "max": "PT8H", "multiple_of": "PT15M", "fraction_digits": 0}]  # fmt: skip
    for opts in dur_opts:
        for text in ["-PT1H", "-PT15M", "-PT0.001S", "PT0S", "PT0.001S", "PT0.0001S", "PT15M", "PT1H45M",
                     "PT1H50M", "PT8H", "PT8H0.5S", "P1D", "P1W", "PT1X"]:  # fmt: skip
            w.read("duration", "duration", text, opts)
    per_opts = [{"min": "P0M"}, {"exclusive_min": "P0M"}, {"max": "P1Y"}, {"exclusive_max": "P1Y"},
                {"multiple_of": "P3M"}, {"multiple_of": "P1Y"}, {"min": "-P1Y", "max": "P2Y", "multiple_of": "P6M"}]  # fmt: skip
    for opts in per_opts:
        for text in ["-P2Y", "-P1Y", "-P3M", "P0M", "P1M", "P3M", "P6M", "P1Y", "P13M", "P2Y", "P3Y", "P1D"]:  # fmt: skip
            w.read("period", "period", text, opts)
    bounds = {"date": ("2026-01-01", "2026-12-31"), "time": ("09:00:00Z", "17:00:00Z"),
              "date-time": ("2026-01-01T00:00:00Z", "2026-12-31T00:00:00Z"), "duration": ("PT0S", "PT8H"),
              "period": ("P0M", "P1Y")}  # fmt: skip
    for fmt, (lo, hi) in bounds.items():
        for opts in [{"min": lo, "exclusive_min": lo}, {"max": hi, "exclusive_max": hi}, {"min": hi, "max": lo},
                     {"exclusive_min": lo, "max": lo}, {"min": lo, "exclusive_max": lo},
                     {"exclusive_min": hi, "exclusive_max": lo}]:  # fmt: skip
            w.refuse_options(fmt, fmt, opts)
        if fmt in ("time", "date-time", "duration"):
            for digits in (-1, 10):
                w.refuse_options(fmt, fmt, {"fraction_digits": digits})
    w.refuse_options("time", "time", {"min": "10:00:00+01:00", "max": "08:59:59Z"})
    w.refuse_options("time", "time", {"min": "22:00:00Z", "max": "23:30:00+20:00"})
    w.refuse_options(
        "date-time",
        "date-time",
        {"min": "2026-01-01T01:00:00+01:00", "exclusive_max": "2026-01-01T00:00:00Z"},
    )
    for step in ["PT0S", "-PT1S", "-PT0.000000001S", "P0D"]:
        w.refuse_options("duration", "duration", {"multiple_of": step})
    for step in ["P0M", "-P1M", "P0Y"]:
        w.refuse_options("period", "period", {"multiple_of": step})


def module_tables(w: Writer) -> None:
    w.family(
        "module-tables",
        "Refusals first stated as one port's test tables, of which no port is the reference, each"
        " answered here by the README's rules and the standards.",
    )
    rows = [("date", "2026-0x-01"), ("date", "+2026-01-01"), ("date", "\uff12026-01-01"), ("date", "2026/01-01"),
            ("date", "20260-01-01"), ("date", "2026-01-1"), ("date", ""), ("date", "2026-01-011"),
            ("date", "2026-13-01"), ("date", "2026-00-01"), ("date", "2026-13-32x"), ("date", "2026-01-00"),
            ("date", "2026-01-32"), ("date", "2023-02-29"), ("date", "1900-02-29"), ("date", "2026-04-31"),
            ("time", "1a:00:00Z"), ("time", "12:00:00.Z"), ("time", "12:00:00+0a:00"), ("time", "12-00:00Z"),
            ("time", "12:00:00+0000"), ("time", "12:00:00 Z"), ("time", "12:00:00.5x"),
            ("time", "12:00:00\u221201:00"), ("time", "12:00:00"), ("time", "12:00:00."), ("time", "12:00:00.5"),
            ("time", "12:00:00+01"), ("time", "12:00:00ZZ"), ("time", "12:00:00+01:000"),
            ("time", "24:00:00.1234567890"), ("time", "24:00:00Z"), ("time", "99:99:99Z"), ("time", "23:60:00Z"),
            ("time", "23:59:61Z"), ("time", "12:00:00+24:00"), ("time", "12:00:00-00:60"),
            ("date-time", "2026-01-01 00:00:00Z"), ("date-time", "2026-01-01"), ("date-time", "2026-01-01T0:00:00Z"),
            ("date-time", "2026-01-01T00:00:00"), ("date-time", "2026-02-30T24:00:00Z"),
            ("date-time", "2026-13-01T00:00:00Z"), ("date-time", "2026-01-01T24:00:00Z"),
            ("date-time", "2026-01-01T00:60:00Z"), ("date-time", "2026-01-01T00:00:61Z"),
            ("date-time", "2026-01-01T00:00:00+30:00"), ("date-time", "2026-01-01T00:00:00+00:61"),
            ("date-time", "2026-02-29T00:00:00+20:00"),
            ("duration", "PX"), ("duration", "P-1D"), ("duration", "PT1Hx"), ("duration", "PT0.xS"),
            ("duration", "P\uff11D"), ("duration", "pt1h"), ("duration", "+PT1S"), ("duration", "--PT1S"),
            ("duration", "P1H"), ("duration", "P1.5D"), ("duration", "P1D1H"), ("duration", "PT1.5H"),
            ("duration", "PT0,5S"), ("duration", "PT1D"), ("duration", "P1Y"), ("duration", "P1M"),
            ("duration", "P1Y2M3DT4H5M6S"), ("duration", "PT1M1H"), ("duration", "PT1H1H"), ("duration", ""),
            ("duration", "-"), ("duration", "P1"), ("duration", "PT1"), ("duration", "PT1H5"), ("duration", "PT0."),
            ("duration", "PT0.5"), ("duration", "P1W2D"), ("duration", "P1WT1H"), ("duration", "PT1S1H"),
            ("duration", "PT0.5SS"), ("duration", "P"), ("duration", "-PT"),
            ("period", "PX"), ("period", "P1Yx"), ("period", "1Y"), ("period", "P1.5Y"), ("period", "P1H"),
            ("period", "P2W"), ("period", "P1Y0D"), ("period", "PT1H"), ("period", "P1YT1H"), ("period", "P1Y1Y"),
            ("period", "-"), ("period", "P1"), ("period", "P1Y1"), ("period", "P6M1Y"), ("period", "P1M15D"),
            ("period", "P"), ("period", "-P")]  # fmt: skip
    for fmt, text in rows:
        w.read(fmt, fmt, text)


def sampled(w: Writer) -> None:
    w.family(
        "sampled",
        "Valid texts of each format with one to three characters changed, removed or"
        " added at random, seeded so that every run draws the same.",
    )
    rng = random.Random(3339)
    bases = {"date": ["2024-02-29", "1999-12-31", "0001-01-01"],
             "time": ["23:59:59.999999999-23:59", "00:00:00Z", "12:30:45.5+05:45"],
             "date-time": ["2024-02-29T12:30:45.123+05:30", "1985-04-12T23:20:50.52Z"],
             "duration": ["P1DT2H3M4.5S", "-PT36H", "P2W", "PT0.25S"], "period": ["P1Y2M", "-P18M", "P3Y"]}  # fmt: skip
    pool = "0123456789-:.TtZz+PWDHMSY \u00e9"
    for fmt, items in bases.items():
        for _ in range(80):
            text = list(rng.choice(items))
            for _ in range(rng.randint(1, 3)):
                kind = rng.randrange(3)
                at = rng.randrange(len(text) + (1 if kind == 2 else 0)) if text else 0
                if kind == 0 and text:
                    text[at] = rng.choice(pool)
                elif kind == 1 and text:
                    del text[at]
                else:
                    text.insert(at, rng.choice(pool))
            w.read(fmt, fmt, "".join(text))


def choice_leap_second(w: Writer) -> None:
    w.family("choice-leap-second")
    for text in ["1990-12-31T23:59:60Z", "1990-12-31T15:59:60-08:00", "2016-12-31T23:59:60Z",
                 "2016-12-31T23:59:60.5Z", "2026-06-30T23:59:60+00:00", "2026-01-01T00:00:60+19:00",
                 "2026-01-01T12:34:60z"]:  # fmt: skip
        w.read("date-time", "date-time", text)
    for text in ["23:59:60Z", "00:00:60+19:00", "23:59:60.999999999-23:59", "12:00:60Z"]:
        w.read("time", "time", text)


def choice_fraction_length(w: Writer) -> None:
    w.family("choice-fraction-length")
    for digits in ["1234567890", "0000000000", "1000000000", "9" * 20, "1" * 10 + "0"]:
        w.read("time", "time", f"12:00:00.{digits}Z")
        w.read("date-time", "date-time", f"2026-01-01T12:00:00.{digits}+01:00")
        w.read("duration", "duration", f"PT0.{digits}S")
        w.read("duration", "duration", f"-P1DT1H1M1.{digits}S")


def choice_duration_forms(w: Writer) -> None:
    w.family("choice-duration-forms")
    for text in ["P1W", "P0W", "-P1W", "P52W", "P1WT1H", "P1W1D", "P1DT", "-P1DT", "P0DT", "PT1H1S",
                 "PT1.5S", "PT.5S", "PT1.S", "P1.5W", "-P2W"]:  # fmt: skip
        w.read("duration", "duration", text)


def choice_span_range(w: Writer) -> None:
    w.family("choice-span-range")
    for text in ["PT9223372036.854775808S", "-PT9223372036.854775808S", "P106752D", "-P106752D",
                 "P106751DT23H47M16.854775808S", "P106751DT24H", "PT99999999999999999999999H",
                 "P15250W", "P15251W", "PT2562047H47M17S", "PT2562048H", "P1DT2562047H", "PT153722867M281S"]:  # fmt: skip
        w.read("duration", "duration", text)
    for text in ["P2147483648M", "-P2147483649M", "P178956970Y8M", "-P178956970Y9M", "P99999999999999999999Y",
                 "P178956971Y", "P178956970Y99999999999M"]:  # fmt: skip
        w.read("period", "period", text)
    # A later component, which moves no index from the one that passes the range.
    for text in ["PT99999999H1M", "-PT99999999H1M1S", "P99999999DT1H", "PT1H999999999999M1S",
                 "P99999999DT99999999H"]:  # fmt: skip
        w.read("duration", "duration", text)
    for text in ["P178956971Y1M", "-P178956971Y1M", "P178956971Y0M", "P178956971Y99999999999M"]:
        w.read("period", "period", text)


def choice_writing(w: Writer) -> None:
    w.family("choice-writing")
    for v in [{"year": 2026, "month": 1, "day": 31}, {"year": 0, "month": 1, "day": 1},
              {"year": 9999, "month": 12, "day": 31}, {"year": 10000, "month": 1, "day": 1},
              {"year": -1, "month": 12, "day": 31}, {"year": 1, "month": 2, "day": 3}]:  # fmt: skip
        w.value("date", "date", v)
    # None keeps retired an id whose case held an offset of seconds, which a value of minutes cannot state.
    times = [{"hour": 10, "minute": 15, "second": 30, "nanosecond": 250000000, "offset_minutes": 330},
             {"hour": 0, "minute": 0, "second": 0, "nanosecond": 0, "offset_minutes": 0},
             {"hour": 23, "minute": 59, "second": 59, "nanosecond": 999999999, "offset_minutes": -1080},
             {"hour": 12, "minute": 0, "second": 0, "nanosecond": 1, "offset_minutes": 1080},
             {"hour": 12, "minute": 0, "second": 0, "nanosecond": 500, "offset_minutes": -1},
             None, None]  # fmt: skip
    times = [t and t | {"unknown_offset": False} for t in times]
    for v in times:
        if v is None:
            w.retire("time")
        else:
            w.value("time", "time", v)
    for date in [
        {"year": 2026, "month": 1, "day": 31},
        {"year": 10000, "month": 1, "day": 1},
        {"year": -5, "month": 1, "day": 1},
    ]:
        for time in times[:2] + times[-2:]:
            if time is None:
                w.retire("date-time")
            else:
                w.value("date-time", "date-time", date | time)
    for seconds, nano in [(0, 0), (5400, 0), (21 * 86400, 0), (9 * 86400 + 3600, 0), (3630, 0), (61, 0),
                          (-3600, 0), (0, 500000000), (-2, 500000000), (0, 1), (-1, 999999990),
                          (10, 120000000), (360000, 1), (9223372036, 854775807), (-9223372037, 145224193),
                          (9223372036, 854775808), (-9223372037, 145224192), (10**12, 0), (-(10**12), 0)]:  # fmt: skip
        w.value("duration", "duration", {"nanoseconds": str(seconds * NANOS + nano)})
    # A period's value is its count of months: None keeps retired an id whose case spelled a count of months
    # another holds, or days, which a period has none of.
    for months in [0, 12, None, 18, None, 6, -3, -18, INT_MAX, INT_MIN, None, INT_MAX + 1, INT_MIN - 1, None, None,
                   None]:  # fmt: skip
        if months is None:
            w.retire("period")
        else:
            w.value("period", "period", {"months": months})
    # A duration of a day or more is written in hours, which may break a length its read keeps: P1D
    # reads under a max_length of 3, and PT24H is refused under it.
    for seconds, options in [(86400, {"max_length": 3}), (86400, {"max_length": 5}),
                             (21 * 86400, {"max_length": 5}), (21 * 86400, {"max_length": 6})]:  # fmt: skip
        w.value("duration-length", "duration", {"nanoseconds": str(seconds * NANOS)}, options)


def choice_z_reading(w: Writer) -> None:
    w.family("choice-z-reading")
    spellings = ["Z", "z", "+00:00", "-00:00"]
    others = ["+00:01", "-00:01", "+05:30", "-05:30"]
    clocks = {"time": ["21:30:00", "21:30:00.5", "00:00:00", "23:59:59.999999999"],
              "date-time": ["2026-12-31T21:30:00", "2026-12-31T21:30:00.5", "2026-12-31t21:30:00",
                            "0000-01-01T00:00:00.5", "9999-12-31T23:59:59.999999999"]}  # fmt: skip
    for z in Z_READINGS:
        for fmt, texts in clocks.items():
            for text in texts:
                for offset in spellings + others:
                    w.read(fmt, fmt, text + offset, {"z_reading": z})
    # A bound of any spelling orders as the instant does, and a text of any spelling is judged by it.
    for z in Z_READINGS:
        for fmt, text in [("time", "21:30:00"), ("date-time", "2026-12-31T21:30:00")]:
            for bound in spellings:
                for offset in spellings:
                    w.read(
                        f"{fmt}-bound", fmt, text + offset, {"z_reading": z, "min": text + bound}
                    )
                    w.read(f"{fmt}-bound", fmt, text + offset,
                           {"z_reading": z, "exclusive_min": text + bound})  # fmt: skip
    # Every other refusal is the same under both, and so is an option of the value.
    for z in Z_READINGS:
        for text in [
            "21:30:00",
            "21:30:00Zz",
            "21:30:00+24:00",
            "21:30:00-00:60",
            "25:00:00Z",
            "21:30:00z ",
        ]:
            w.read("time-refused", "time", text, {"z_reading": z})
            w.read("date-time-refused", "date-time", "2026-12-31T" + text, {"z_reading": z})
        for offset in spellings:
            w.read(
                "time-fraction",
                "time",
                f"21:30:00.5{offset}",
                {"z_reading": z, "fraction_digits": 0},
            )
            w.read(
                "time-fraction",
                "time",
                f"21:30:00.5{offset}",
                {"z_reading": z, "fraction_digits": 1},
            )
            w.read("date-time-fraction", "date-time", f"2026-12-31T21:30:00.5{offset}",
                   {"z_reading": z, "fraction_digits": 0})  # fmt: skip
    # The writer, under each reading, of a known zero and of the unknown offset, and of an offset
    # that is neither; with no option it writes as RFC 9557 does.
    clock = {"hour": 21, "minute": 30, "second": 0, "nanosecond": 500000000}
    edge = {"hour": 0, "minute": 0, "second": 0, "nanosecond": 0}
    date = {"year": 2026, "month": 12, "day": 31}
    first = {"year": 0, "month": 1, "day": 1}
    for z in [None, *Z_READINGS]:
        options = {"z_reading": z} if z else None
        for offset, unknown in [
            (0, False),
            (0, True),
            (1, False),
            (-1, False),
            (330, False),
            (-1080, False),
        ]:
            for time in (clock, edge):
                v = time | {"offset_minutes": offset, "unknown_offset": unknown}
                w.value("written-time", "time", v, options)
                for day in (date, first):
                    w.value("written-date-time", "date-time", day | v, options)
    # An upper bound of any spelling and at any instant, an accepted date-time under a fraction, and
    # a text refused after an offset of zero.
    for z in Z_READINGS:
        for fmt, text in [("time", "21:30:00"), ("date-time", "2026-12-31T21:30:00")]:
            for bound in (text, text[:-8] + "21:29:59", text[:-2] + "01"):
                for bound_offset in ("Z", "+00:00", "-00:00"):
                    for offset in spellings:
                        for name in ("max", "exclusive_max"):
                            w.read(f"{fmt}-upper", fmt, text + offset,
                                   {"z_reading": z, name: bound + bound_offset})  # fmt: skip
        for offset in spellings:
            for digits in (1, 3, 9):
                w.read("date-time-fraction-accepted", "date-time", f"2026-12-31T21:30:00.5{offset}",
                       {"z_reading": z, "fraction_digits": digits})  # fmt: skip
        for tail in ["Z", "-00:0", "-00:", "-00", "-0", "-00:00-00:00", " ", "z", "+00:0"]:
            for offset in ("+00:00", "-00:00"):
                w.read("time-after-zero", "time", f"21:30:00{offset}{tail}", {"z_reading": z})
                w.read("date-time-after-zero", "date-time", f"2026-12-31T21:30:00{offset}{tail}",
                       {"z_reading": z})  # fmt: skip


def host_patterns(w: Writer) -> None:
    w.family(
        "host-patterns",
        "Texts that a host's own reader, its pattern or its reading of a number takes, and the"
        " grammar does not: ISO 8601's other forms, digits of other scripts, a sign, a space or an"
        " underscore in a number, a letter that folds to ASCII's, and a line's end.",
    )
    iso = {
        "date": ["20260131", "2026-W05-6", "2026W056", "2026-W05", "2026-031", "2026031", "2026-01", "2026",
                 "+002026-01-31", "-0001-01-31", "2026-01-31+01:00"],
        "time": ["123456Z", "1234Z", "12Z", "12:34:56,5Z", "12:34.5Z", "12:34:56+05", "12:34:56+0530",
                 "12:34:56+05:30:15", "12:34:56 +05:30", "12:34:56 UTC", "12:34:56+05:30[Asia/Kolkata]",
                 "12:34:56Z[UTC]", "4:56:07Z"],
        "date-time": ["20260131T123456Z", "2026-01-31T123456Z", "20260131T12:34:56Z", "2026-W05-6T12:34:56Z",
                      "2026-031T12:34:56Z", "2026-01-31T12:34Z", "2026-01-31T12:34:56,5Z",
                      "2026-01-31T12:34:56+05", "2026-01-31T12:34:56+0530", "2026-01-31T12:34:56+05:30:15",
                      "2026-01-31T12:34:56+05:30[Asia/Kolkata]", "2026-01-31T12:34:56 Z", "2026-01-31  12:34:56Z",
                      "2026-01-31_12:34:56Z", "1769862896", "2026-01-31T4:56:07Z"],
        "duration": ["1h30m", "PT1H30", "PT1e3S", "PT1_000S", "PT+1H", "PT-1H", "P1DT-1H", "PT 1H", "PT1H ",
                     "P0000-00-01T01:30:00", "PT1.5M", "PT1.0H", "PT0x10S", "PT1,5S"],
        "period": ["P1_0M", "P+1Y", "P-1Y", "P1Y-6M", "P 1Y", "P0001-06", "P1Y6", "P1.0Y", "P1Y6M0D"],
    }  # fmt: skip
    for fmt, texts in iso.items():
        for text in texts:
            w.read(fmt, fmt, text)
    plain = {"date": "2026-01-31", "time": "12:34:56.78+05:30", "date-time": "2026-01-31T12:34:56.78+05:30",
             "duration": "P1DT2H3M4.5S", "period": "P1Y2M"}  # fmt: skip
    # An Arabic, a fullwidth and a superscript digit, in the place of each digit.
    for fmt, text in plain.items():
        for i, c in enumerate(text):
            if c.isdigit():
                for d in "\u0661\uff11\u00b9":
                    w.read("digit", fmt, text[:i] + d + text[i + 1 :])
    # Two characters that a reading of a number takes for one or two digits.
    for fmt, text, places in [("date", "2026-01-31", (0, 5, 8)), ("time", "12:34:56+05:30", (0, 3, 6, 9, 12)),
                              ("date-time", "2026-01-31T12:34:56+05:30", (0, 5, 8, 11, 14, 17, 20, 23))]:  # fmt: skip
        for i in places:
            for two in ("+1", "-1", " 1", "1 ", "1_"):
                w.read("number", fmt, text[:i] + two + text[i + 2 :])
    for text in [
        "12:34:56.+5Z",
        "12:34:56.-5Z",
        "12:34:56. 5Z",
        "12:34:56.5 Z",
        "12:34:56.1_0Z",
        "12:34:56.5e1Z",
    ]:
        w.read("number", "time", text)
    # A long s, an S to a pattern that takes no notice of case.
    for text in ["PT1\u017f", "PT1.5\u017f"]:
        w.read("folded", "duration", text)
    for fmt, text in plain.items():
        for t in (
            text + "\n",
            text + "\r\n",
            "\n" + text,
            text + "\u2028",
            text[:4] + "\n" + text[4:],
        ):
            w.read("line-end", fmt, t)
    for fmt, text in [("time", "12:34:56Z\n"), ("date-time", "2026-01-31T12:34:56Z\n"), ("duration", "P3W\n"),
                      ("date", "2026-01-31\x00"), ("time", "12:34:56Z\x00")]:  # fmt: skip
        w.read("line-end", fmt, text)


def host_values(w: Writer) -> None:
    w.family(
        "host-values",
        "Values at the edges of what a host's types hold and compare: instants before year 0000"
        " and after 9999, bounds further apart than 64 bits of nanoseconds, a time that its offset"
        " carries into another day, -00:00 as a bound, each number of fraction digits, and steps"
        " past what a floating point number holds.",
    )
    for text in ["0000-01-01T00:00:00+00:01", "0000-01-01T00:00:00+23:59", "0001-01-01T00:00:00+00:01",
                 "0001-01-01T00:00:00+23:59", "0000-02-29T12:00:00-00:00", "0000-12-31T23:59:59.999999999-05:00",
                 "9999-12-31T23:59:59.999999999-00:01", "9999-12-31T23:59:59.999999999-23:59",
                 "1677-09-21T00:12:43.145224191Z", "2262-04-11T23:47:16.854775808Z"]:  # fmt: skip
        w.read("instant", "date-time", text)
    first, last = "0000-01-01T00:00:00Z", "9999-12-31T23:59:59.999999999Z"
    texts = [first, "0000-01-01T00:00:00+00:01", "0000-01-01T00:00:00-00:01", "0000-02-29T00:00:00Z",
             "1677-09-21T00:12:43Z", "2026-01-01T00:00:00Z", "2262-04-11T23:47:17Z", last,
             "9999-12-31T23:59:59.999999999+00:01", "9999-12-31T23:59:59.999999999-00:01"]  # fmt: skip
    for opts in [{"min": first}, {"exclusive_min": first}, {"max": first}, {"min": last}, {"max": last},
                 {"exclusive_max": last}, {"min": "2026-01-01T00:00:00Z"}, {"max": "2026-01-01T00:00:00Z"},
                 {"min": first, "max": last}]:  # fmt: skip
        for text in texts:
            w.read("bound", "date-time", text, opts)
    for opts in [
        {"min": "0000-02-29"},
        {"max": "0000-02-29"},
        {"min": "0001-01-01"},
        {"max": "9999-12-30"},
    ]:
        for text in [
            "0000-01-01",
            "0000-02-28",
            "0000-02-29",
            "0000-03-01",
            "0000-12-31",
            "0001-01-01",
            "9999-12-31",
        ]:
            w.read("bound", "date", text, opts)
    # The unknown offset orders as UTC, and so does a bound that has it.
    for opts in [
        {"min": "09:00:00-00:00"},
        {"exclusive_min": "09:00:00-00:00"},
        {"max": "09:00:00-00:00"},
    ]:
        for text in [
            "08:59:59-00:00",
            "09:00:00Z",
            "09:00:00-00:00",
            "10:00:00+01:00",
            "09:00:01-00:00",
        ]:
            w.read("unknown", "time", text, opts)
    noon = "2026-01-01T12:00:00"
    for opts in [{"min": noon + "-00:00"}, {"exclusive_max": noon + "-00:00"}]:
        for text in [noon + "Z", noon + "-00:00", noon + "+00:01", noon + "-00:01"]:
            w.read("unknown", "date-time", text, opts)
    # A time of day at UTC is of the one day, whatever its offset carries it into.
    for opts in [{"min": "23:00:00Z"}, {"max": "01:00:00Z"}, {"min": "00:00:00Z", "max": "23:59:59.999999999Z"},
                 {"exclusive_min": "00:00:00Z"}, {"max": "00:30:00+01:00"}]:  # fmt: skip
        for text in ["00:30:00+01:00", "23:30:00-01:00", "00:00:00+23:59", "23:59:59-23:59", "00:00:00+00:00",
                     "01:00:00+01:00", "23:00:00-01:00", "23:30:00Z"]:  # fmt: skip
            w.read("day", "time", text, opts)
    for n in range(10):
        for text in [f"PT0.{'0' * k}1S" for k in (n - 1, n) if 0 <= k < 9] + [
            "PT0.100000000S",
            "-PT1.123456789S",
        ]:
            w.read("digits", "duration", text, {"fraction_digits": n})
        for text in [f"12:00:00.{'0' * k}1Z" for k in (n - 1, n) if 0 <= k < 9] + [
            "12:00:00.100000000Z"
        ]:
            w.read("digits", "time", text, {"fraction_digits": n})
    for step, texts in [
        ("PT0.000000002S", ["PT9007199.254740993S", "PT9007199.254740992S", "-PT9007199.254740993S", "PT0S"]),
        ("PT0.1S", ["PT0.3S", "PT0.7S", "PT0.35S", "-PT0.3S", "PT0.300000001S"]),
        ("PT2562047H47M16.854775807S", ["PT2562047H47M16.854775807S", "-PT2562047H47M16.854775807S",
                                         "PT2562047H47M16.854775806S", "PT0S"]),
    ]:  # fmt: skip
        for text in texts:
            w.read("step", "duration", text, {"multiple_of": step})
    longest = "PT2562047H47M16.854775807S"
    for opts in [{"max": longest}, {"exclusive_max": longest}, {"min": "-" + longest}, {"exclusive_min": "-" + longest},
                 {"min": "-" + longest, "max": longest}]:  # fmt: skip
        for text in [longest, "-" + longest, "PT2562047H47M16.854775806S", "PT0S"]:
            w.read("bound", "duration", text, opts)
    for opts in [{"max": "P2147483647M"}, {"exclusive_max": "P2147483647M"}, {"min": "-P2147483648M"},
                 {"exclusive_min": "-P2147483648M"}, {"multiple_of": "P2147483647M"}, {"multiple_of": "P5M"}]:  # fmt: skip
        for text in ["P2147483647M", "P2147483646M", "-P2147483648M", "-P2147483647M", "P0M"]:
            w.read("bound", "period", text, opts)
    midnight = {"hour": 0, "minute": 0, "second": 0, "nanosecond": 0, "unknown_offset": False}
    evening = {
        "hour": 23,
        "minute": 59,
        "second": 59,
        "nanosecond": 999999999,
        "unknown_offset": False,
    }
    for day, time, offset in [((0, 1, 1), midnight, 330), ((0, 2, 29), midnight, 0), ((1, 1, 1), midnight, 1080),
                              ((987, 6, 5), midnight, -1), ((9999, 12, 31), evening, -1080), ((9999, 12, 31), evening, 0),
                              ((-1, 12, 31), evening, -330), ((10000, 1, 1), midnight, 330)]:  # fmt: skip
        date = dict(zip(("year", "month", "day"), day, strict=True))
        w.value("written", "date-time", date | time | {"offset_minutes": offset})


def writing_options(w: Writer) -> None:
    w.family(
        "writing-options",
        "Values written under options, judged as the read of the text each would write: within"
        " the bounds and at them, past a max_length and short of a min_length, past a bound on the"
        " value, and with two faults, refused for the one judged first; and values the writer"
        " refuses for its reason before the options are judged.",
    )

    def date(year: int, month: int, day: int) -> dict:
        return {"year": year, "month": month, "day": day}

    def time(hour: int, minute: int, second: int, nano: int, offset: int, unknown=False) -> dict:
        return {"hour": hour, "minute": minute, "second": second, "nanosecond": nano,
                "offset_minutes": offset, "unknown_offset": unknown}  # fmt: skip

    year = {"min": "2026-01-01", "max": "2026-12-31"}
    for v, options in [
        (date(2026, 6, 15), year),
        (date(2026, 1, 1), {"min": "2026-01-01"}),
        (date(2025, 12, 31), {"min": "2026-01-01"}),
        (date(2026, 1, 1), {"exclusive_min": "2026-01-01"}),
        (date(2026, 1, 2), {"exclusive_min": "2026-01-01"}),
        (date(2026, 12, 31), {"max": "2026-12-31"}),
        (date(2027, 1, 1), {"max": "2026-12-31"}),
        (date(2026, 12, 31), {"exclusive_max": "2026-12-31"}),
        (date(0, 1, 1), {"min": "0000-01-01", "max": "9999-12-31"}),
        (date(9999, 12, 31), {"exclusive_max": "9999-12-31"}),
        (date(2025, 12, 31), {"min": "2026-01-01", "exclusive_max": "2026-06-01"}),
        (date(2026, 6, 1), {"min": "2026-01-01", "exclusive_max": "2026-06-01"}),
    ]:
        w.value("date", "date", v, options)
    # A time is bounded by its time of day at UTC, the offset as written taken from it.
    for v, options in [
        (time(10, 15, 30, 250000000, 330), {"fraction_digits": 2}),
        (time(10, 15, 30, 250000000, 330), {"fraction_digits": 1}),
        (time(10, 15, 30, 250000000, 330),
         {"fraction_digits": 9, "min": "04:00:00Z", "max": "05:00:00Z"}),
        (time(10, 15, 30, 0, 330), {"max": "04:00:00Z"}),
        (time(12, 0, 0, 0, 0, True), {"min": "12:00:00Z"}),
        (time(12, 0, 0, 0, 0, True), {"exclusive_min": "12:00:00+00:00"}),
        (time(12, 0, 0, 0, 0, True), {"z_reading": "rfc3339", "max": "12:00:00Z"}),
        (time(12, 0, 0, 0, 0), {"z_reading": "rfc3339", "exclusive_max": "12:00:00-00:00"}),
        (time(23, 30, 0, 500000000, 0), {"fraction_digits": 0, "max": "12:00:00Z"}),
        (time(3, 0, 0, 0, 0), {"min": "04:00:00Z"}),
        # 01:00+05:30 is 19:30 at UTC, the day before. Before 20:00Z it is written; after 18:00Z
        # it is refused for max, and after 12:00Z written under min, which a clock taken with no
        # modulo of a day, -04:30, would answer the other way.
        (time(1, 0, 0, 0, 330), {"max": "20:00:00Z"}),
        (time(1, 0, 0, 0, 330), {"max": "18:00:00Z"}),
        (time(1, 0, 0, 0, 330), {"min": "12:00:00Z"}),
    ]:  # fmt: skip
        w.value("time", "time", v, options)
    day = date(2026, 12, 31)
    for v, options in [
        (day | time(21, 30, 0, 500000000, 0, True),
         {"fraction_digits": 1, "min": "2026-01-01T00:00:00Z"}),
        (day | time(21, 30, 0, 500000000, 0, True), {"fraction_digits": 0}),
        (day | time(21, 30, 0, 0, 330), {"max": "2026-12-31T16:00:00Z"}),
        (day | time(21, 30, 1, 0, 330), {"max": "2026-12-31T16:00:00Z"}),
        (day | time(21, 30, 0, 0, 330), {"exclusive_max": "2026-12-31T16:00:00Z"}),
        (date(0, 1, 1) | time(0, 0, 0, 0, 0, True), {"min": "0000-01-01T00:00:00Z"}),
        (date(9999, 12, 31) | time(23, 59, 59, 999999999, -1),
         {"max": "9999-12-31T23:59:59.999999999Z"}),
        (day | time(21, 30, 0, 500000000, 0), {"fraction_digits": 0, "max": "2026-01-01T00:00:00Z"}),
        (day | time(21, 30, 0, 0, 0), {"z_reading": "rfc3339", "min": "2026-12-31T21:30:00-00:00"}),
        (day | time(21, 30, 0, 0, 0), {"min": "2027-01-01T00:00:00Z"}),
        (day | time(21, 30, 0, 0, 330), {"exclusive_min": "2026-12-31T16:00:00Z"}),
        (day | time(21, 30, 1, 0, 330), {"exclusive_min": "2026-12-31T16:00:00Z"}),
    ]:  # fmt: skip
        w.value("date-time", "date-time", v, options)

    def duration(seconds: int, nano: int = 0) -> dict:
        return {"nanoseconds": str(seconds * NANOS + nano)}

    for v, options in [
        (duration(5400), {"min_length": 7, "max_length": 7}),
        (duration(5400), {"max_length": 6}),
        (duration(5400), {"min_length": 8}),
        (duration(5), {"min_length": 5, "max_length": 8}),
        (duration(5415, 500000000), {"max_length": 11}),
        (duration(-5400), {"max_length": 7}),
        (duration(0), {"max_length": 4}),
        (duration(0), {"min_length": 5}),
        (duration(1, 500000000), {"fraction_digits": 1, "max": "PT2S"}),
        (duration(1, 250000000), {"fraction_digits": 1}),
        (duration(3 * 3600), {"max": "PT2H"}),
        (duration(2 * 3600), {"exclusive_max": "PT2H"}),
        (duration(-3600), {"min": "-PT30M"}),
        (duration(-3600), {"exclusive_min": "-PT1H"}),
        (duration(45 * 60), {"multiple_of": "PT15M"}),
        (duration(50 * 60), {"multiple_of": "PT15M"}),
        (duration(3 * 3600), {"min_length": 5, "max": "PT2H"}),
        (duration(3 * 3600 + 50 * 60), {"max_length": 6, "max": "PT2H", "multiple_of": "PT15M"}),
        (duration(3 * 3600 + 50 * 60), {"max": "PT2H", "multiple_of": "PT15M"}),
        (duration(0, 250000000), {"fraction_digits": 1, "min": "PT1S"}),
        (duration(2 * 3600), {"max": "PT2H"}),
        # multiple_of judges the magnitude, so a negative multiple is written, and a negative
        # that is no multiple refused.
        (duration(-45 * 60), {"multiple_of": "PT15M"}),
        (duration(-50 * 60), {"multiple_of": "PT15M"}),
    ]:
        w.value("duration", "duration", v, options)
    for months, options in [
        (18, {"min_length": 5, "max_length": 5}),
        (18, {"max_length": 4}),
        (6, {"min_length": 4}),
        (-18, {"max_length": 5}),
        (24, {"max": "P1Y"}),
        (12, {"exclusive_max": "P1Y"}),
        (-13, {"min": "-P1Y"}),
        (-12, {"exclusive_min": "-P1Y"}),
        (18, {"multiple_of": "P6M"}),
        (19, {"multiple_of": "P6M"}),
        (25, {"max_length": 4, "max": "P1Y"}),
        (1, {"min_length": 4, "multiple_of": "P3M"}),
        (25, {"max": "P1Y", "multiple_of": "P6M"}),
        (12, {"max_length": 3}),
        (INT_MAX, {"max_length": 13}),
        (INT_MAX, {"max_length": 12}),
        (-18, {"multiple_of": "P6M"}),
        (-19, {"multiple_of": "P6M"}),
    ]:
        w.value("period", "period", {"months": months}, options)
    # A writer's reason is judged first, before the lengths and every option: the text of each
    # breaks the length or the bound beside it.
    w.value("writer-reason", "duration", {"nanoseconds": str(2**63)}, {"max_length": 5})
    w.value("writer-reason", "period", {"months": INT_MAX + 1}, {"max_length": 12})
    w.value("writer-reason", "date", date(10000, 1, 1), {"max": "2026-12-31"})
    # A date-time's year is judged before its bounds too, either side of the range.
    w.value("writer-reason", "date-time", date(10000, 1, 1) | time(0, 0, 0, 0, 0),
            {"max": "2026-12-31T23:59:59Z"})  # fmt: skip
    w.value("writer-reason", "date-time", date(-1, 12, 31) | time(23, 59, 59, 0, 0),
            {"min": "2026-01-01T00:00:00Z"})  # fmt: skip


# Characters of two, three and four octets of UTF-8, and each half of a pair by itself.
WIDE = ("\u00e9", "\u20ac", "\U0001f600", "\ud800", "\udc00")


def lead_pairs() -> list[str]:
    """The first and the last character that each octet from C2 to F4 begins in UTF-8, by the Unicode
    Standard's Table 3-7: 102 characters, of 256 octets."""
    pairs = []
    for lead in range(0xC2, 0xF5):
        least = {0xE0: 0xA0, 0xF0: 0x90}.get(lead, 0x80)
        greatest = {0xED: 0x9F, 0xF4: 0x8F}.get(lead, 0xBF)
        after = (lead >= 0xE0) + (lead >= 0xF0)
        first = bytes([lead, least]) + b"\x80" * after
        last = bytes([lead, greatest]) + b"\xbf" * after
        pairs.append((first + last).decode())
    return pairs


def choice_length_limit(w: Writer) -> None:
    w.family("choice-length-limit")

    def ended(text: str, character: str, count: int) -> str:
        """``text`` with its last ``count`` code points put to ``character``, of as many code points."""
        return text[: len(text) - count] + character * count

    for fmt, unit, small in [("duration", "S", "PT5S"), ("period", "M", "P5M")]:

        def span(n: int, unit: str = unit, small: str = small) -> str:
            """A span of ``n`` characters, all ASCII, its digits led by zeros."""
            head, digit = small[:-2], small[-2]
            return head + "0" * (n - len(head) - 2) + digit + unit

        def add(group: str, text: str, options: dict | None = None, fmt: str = fmt) -> None:
            w.read(f"{fmt}.{group}", fmt, text, options)

        for n in (MAX_LENGTH, MAX_LENGTH + 1):
            add("default", span(n))
            add("default", "-" + span(n - 1))
            for character in WIDE:
                add("default", ended(span(n), character, 15))
            # Not of the format as well, and refused for its length first.
            for text in [
                "P" * n,
                "P" + "9" * (n - 2) + span(3)[-1],
                span(n - 1) + "X",
                "P" + "0" * (n - 1),
            ]:
                add("malformed", text)
            w.read(f"{fmt}.octets", fmt, "", octets=span(n - 1).encode() + b"\xff")
        if fmt == "duration":
            # A fraction of ten digits or more, which is refused for that within the limit.
            for n in (MAX_LENGTH, MAX_LENGTH + 1):
                add("malformed", "PT0." + "0" * (n - 5) + "S")
        for n in (UPPER, UPPER + 1):
            add("upper-bound", span(n), {"max_length": UPPER})
            for character in WIDE[:3]:
                add("upper-bound", ended(span(n), character, 100), {"max_length": UPPER})
        for n in (UPPER - 1, UPPER):
            add("upper-bound", span(n), {"min_length": UPPER, "max_length": UPPER})
        for n in (12, 13, 14):
            add("set", span(n), {"min_length": 13, "max_length": 13})
            for character in WIDE:
                add("set", ended(span(n), character, 3), {"min_length": 13, "max_length": 13})
        for options, n in [({"min_length": 13}, 12), ({"min_length": 13}, 13), ({"max_length": 13}, 13),
                           ({"min_length": 13}, MAX_LENGTH + 1), ({"max_length": 13}, 14),
                           ({"max_length": MAX_LENGTH + 1}, MAX_LENGTH + 1),
                           ({"min_length": MAX_LENGTH}, MAX_LENGTH)]:  # fmt: skip
            add("set", span(n), options)
        for options, text in [({"max_length": 3}, "P1" + ("D" if fmt == "duration" else "Y")),
                              ({"max_length": 2}, "P1" + ("D" if fmt == "duration" else "Y")),
                              ({"min_length": 1}, ""), ({"min_length": 0}, ""), ({"max_length": 1}, "P")]:  # fmt: skip
            add("shortest", text, options)
        # The length is judged first, then the format, then the options of the value.
        others = {"max": small, "multiple_of": small}
        for text in [span(7), span(8), span(8)[:-2] + "6" + unit, span(8)[:-2] + "X" + unit,
                     "-" + span(8)[:-2] + "6" + unit]:  # fmt: skip
            add("first", text, {"min_length": 8, "max_length": 8, **others})
        for options in [{"min_length": -1}, {"max_length": -1}, {"max_length": 0},
                        {"min_length": 0, "max_length": 0}, {"max_length": UPPER + 1},
                        {"min_length": 4, "max_length": 3}, {"min_length": MAX_LENGTH + 1},
                        {"min_length": UPPER + 1, "max_length": UPPER + 1}]:  # fmt: skip
            w.refuse_options(f"{fmt}.refused", fmt, options)

        def octets(text: bytes, options: dict | None = None, fmt: str = fmt) -> None:
            w.read(f"{fmt}.octets", fmt, "", options, octets=text)

        # Octets that are no UTF-8, each of them one, whether or not it begins a character.
        e_acute = "\u00e9".encode()
        for n in (MAX_LENGTH, MAX_LENGTH + 1):
            octets(span(n - 1).encode() + b"\xbf")
            octets(b"\xbf" * n)
            octets(b"\xff" * n)
            octets(b"\xbf" + e_acute * 16 + b"0" * (n - 17))
            octets(span(n - 2).encode() + b"\xf0\x9f\x98\x80\xbf")
        text = span(8).encode()
        for least, most in [(8, 8), (9, 9), (10, 10), (9, 10)]:
            octets(text + b"\xbf", {"min_length": least, "max_length": most})
        for least in (3, 4):
            octets(b"\xbf" * 3, {"min_length": least})
            octets(e_acute + b"\xbf\xbf", {"min_length": least})
        # Each character that an octet begins is one code point, whatever its octets.
        every = "P" + "".join(lead_pairs())
        for n in (len(every), len(every) - 1):
            add("lead", every, {"max_length": n})
        # A character cut short is one, and the octets of an encoded surrogate three, at the limit
        # and one past it.
        for n in (MAX_LENGTH, MAX_LENGTH + 1):
            octets(span(n - 4).encode() + b"\xe2\x82" + b"\xed\xa0\x80")


if __name__ == "__main__":
    lc.main_write(HERE, families)
