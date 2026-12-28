"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, the
rows of its table of choices that ``epoch_seconds.CHOICES`` names against the cases each choice
decides, the README's list of the spellings out of bounds against the cases, and that the suite and
the disputed cases are as ``write_cases.py`` writes them. Each format is given a ``write``, the
checker's own means of a write, to which the shared code holds every ``value`` case both ways. The
two checks of the README that the shared code does not make are this hub's: the rows of The
choices, and the list of the spellings out of bounds. Exits 1 on any fault, naming each: the hub's
first, then the shared check's.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import epoch_seconds as es  # noqa: E402
import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

ANY = lc.an_int(-lc.LARGEST)
BOUNDS = {name: lc.a_string() for name in ("min", "exclusive_min", "max", "exclusive_max")}
FRACTION = {"fraction_digits": ANY}
STEP = {"multiple_of": lc.a_string()}
LENGTHS = dict.fromkeys(write_cases.LENGTHS, ANY)
# A value written may be wider than a read gives (a year of any sign, a duration past 2^63 - 1
# nanoseconds), and the writer refuses what its form cannot write; so a value's shape admits both.
DATE = {"year": ANY, "month": lc.an_int(1, 12), "day": lc.an_int(1, 31)}
CLOCK = {"hour": lc.an_int(0, 23), "minute": lc.an_int(0, 59), "second": lc.an_int(0, 59),
         "nanosecond": lc.an_int(0, 999_999_999)}  # fmt: skip
TIME = CLOCK | {"offset_minutes": lc.an_int(-1439, 1439), "unknown_offset": lc.a_bool}
# The reading of Z: an option of a time and a date-time, which the writer takes too, and which no
# value breaks, so it is no constraint.
Z_READING = {"z_reading": lc.a_string(r"rfc9557|rfc3339")}
DURATION = {"nanoseconds": lc.a_string(r"0|-?[1-9][0-9]*")}
DATE_TIME_REASONS = dict.fromkeys((
    "DIGIT", "SEPARATOR", "OFFSET", "END", "TRAILING", "FRACTION_LENGTH", "MONTH", "DAY", "HOUR",
    "MINUTE", "SECOND", "LEAP_SECOND", "OFFSET_HOUR", "OFFSET_MINUTE"), True)  # fmt: skip
SPAN_REASONS = dict.fromkeys((
    "DIGIT", "DESIGNATOR", "COMPONENT", "ORDER", "END", "TRAILING", "EMPTY", "FRACTION_LENGTH",
    "MAGNITUDE", "MONTHS_RANGE"), True)  # fmt: skip


def reader(name: str, options: dict, reasons: dict, writes: tuple, value: dict) -> lc.Format:
    """A format that reads a text and writes a value; ``writes`` are its writer's reasons, those
    of a value the form cannot spell or the library cannot hold. ``z_reading`` is the one option of
    the README's list of the writer's options, the one a writer took at version 2. Its ``write``
    is the checker's own means of a write (``hub_write``)."""
    return lc.Format(name, writes=True, octets=True, written=True, options=options,
                     defaults=frozenset({"max_length"} & options.keys()),
                     reasons=reasons, write_reasons=frozenset(writes),
                     constraints=frozenset(options) - Z_READING.keys(),
                     value=lc.an_object(value), options_refused=True,
                     plain_write_options=frozenset(Z_READING.keys() & options.keys()),
                     write=write_of(name))  # fmt: skip


# epoch-seconds, of ltr8-io/ltr8-datetime#58: a bound is a count of seconds, an integer, and the
# lengths are a duration's. An accepted value is the count, its text and, where the case asks the
# conversion, its date-time; a value to be written is the count and a fraction of a second.
EPOCH_OPTIONS = {es.ZEROS: lc.a_bool} | dict.fromkeys((*es.LENGTHS, *es.BOUNDS, es.DIGITS), ANY)
EPOCH_READ = lc.an_object(
    {"seconds": lc.an_int(-es.WIDEST, es.WIDEST), "text": lc.a_string(r"0|-?[1-9][0-9]*"),
     "date_time": lc.a_string(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")},
    optional=frozenset({"date_time"}),
)  # fmt: skip
EPOCH_WRITE = lc.an_object({"nanosecond": lc.an_int(0, 999_999_999), "seconds": ANY})


def epoch_value(v) -> str | None:
    """A value read, or a value to be written: whichever its keys say it is."""
    return EPOCH_WRITE(v) if isinstance(v, dict) and "nanosecond" in v else EPOCH_READ(v)


def marks(case: dict) -> list[str]:
    """The hub's own capabilities: a case of epoch-seconds, which a port without the format lacks,
    and one whose options hold max_digits, which a port without that option lacks."""
    if case.get("format") != es.FORMAT:
        return []
    return [es.CAPABILITY] + ([es.DIGITS] if es.DIGITS in case.get("options", {}) else [])


def choice_faults(readme: Path) -> list[str]:
    """Each row of the README's table of choices that ``epoch_seconds.CHOICES`` names, against the
    ids the writer finds resting on that choice."""
    rows: dict[str, list[str]] = {}
    within = False
    for line in readme.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            within = line == lc.CHOICES
        if within and line.startswith("| ") and not set(line) <= set("|- "):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            rows[cells[0]] = re.findall(r"`([^`]+)`", cells[-1])
    found = es.choices([c for f in write_cases.families()[0] for c in f.cases])
    faults = []
    for name, ids in found.items():
        if name not in rows:
            faults.append(f"README.md: no row of the choice {name!r}")
        elif rows[name] != ids:
            wrong = sorted(set(rows[name]) ^ set(ids))[:10]
            faults.append(
                f"README.md: the choice {name[:40]!r} names {wrong} wrongly, or misorders"
            )
    return faults


def cases_of(cases_dir: Path) -> list[dict]:
    """Every case of the suite's files that parse; a file that is no JSON of a family is the shared
    check's to report."""
    out = []
    for path in lc.family_files(cases_dir) if cases_dir.is_dir() else []:
        try:
            cases = json.loads(path.read_text(encoding="utf-8"))["cases"]
        except (ValueError, KeyError, TypeError):
            continue
        out += [c for c in cases if isinstance(c, dict)] if isinstance(cases, list) else []
    return out


# The hub's own means of a write, each format's ``write``, which the shared checker holds every
# ``value`` case to, both ways. It is written from this README apart from the writer, which is the
# first means: a value's text from its fields, a bound's place on the time line from a regular
# expression, a count of civil days and ``fractions``, and the order of a write: a writer's reason
# first, then the lengths, a count's digits, and each other option in the table's order.
NANO = 10**9
SECONDS_LEAST, SECONDS_MOST = -62_167_219_200, 253_402_300_799
DATE_TEXT = re.compile(r"(-?[0-9]{4,})-([0-9]{2})-([0-9]{2})")
CLOCK_TEXT = re.compile(
    r"([0-9]{2}):([0-9]{2}):([0-9]{2})(?:\.([0-9]{1,9}))?([Zz]|[+-][0-9]{2}:[0-9]{2})"
)
DURATION_TEXT = re.compile(
    r"(-)?P(?:([0-9]+)W)?(?:([0-9]+)D)?(?:T(?:([0-9]+)H)?(?:([0-9]+)M)?(?:([0-9]+)(?:\.([0-9]+))?S)?)?"
)
PERIOD_TEXT = re.compile(r"(-)?P(?:([0-9]+)Y)?(?:([0-9]+)M)?")
# Options a parser is not made with, as a bound no text of the format: no write of them is asked,
# and no answer of a write states it, so a ``value`` case that holds them is reported.
NO_PARSER = ("constraint", "options", None)


def fraction_text(nanos: int) -> str:
    return "" if nanos == 0 else "." + f"{nanos:09d}".rstrip("0")


def offset_text(minutes: int, unknown: bool, z_reading: str) -> str:
    if minutes == 0:
        if z_reading == "rfc3339":
            return "-00:00" if unknown else "Z"
        return "Z" if unknown else "+00:00"
    sign = "+" if minutes > 0 else "-"
    return f"{sign}{abs(minutes) // 60:02d}:{abs(minutes) % 60:02d}"


def date_text(v: dict) -> str:
    return f"{v['year']:04d}-{v['month']:02d}-{v['day']:02d}"


def time_text(v: dict, z_reading: str) -> str:
    clock = f"{v['hour']:02d}:{v['minute']:02d}:{v['second']:02d}"
    offset = offset_text(v["offset_minutes"], v["unknown_offset"], z_reading)
    return clock + fraction_text(v["nanosecond"]) + offset


def duration_text(nanos: int) -> str:
    if nanos == 0:
        return "PT0S"
    whole, part = divmod(abs(nanos), NANO)
    hours, minutes, seconds = whole // 3600, whole % 3600 // 60, whole % 60
    text = "PT" + (f"{hours}H" if hours else "") + (f"{minutes}M" if minutes else "")
    if seconds or part:
        text += f"{seconds}{fraction_text(part)}S"
    return ("-" if nanos < 0 else "") + text


def period_text(months: int) -> str:
    if months == 0:
        return "P0M"
    years, rest = divmod(abs(months), 12)
    text = "P" + (f"{years}Y" if years else "") + (f"{rest}M" if rest else "")
    return ("-" if months < 0 else "") + text


def day_number(year: int, month: int, day: int) -> int:
    """Days from 1970-01-01 in the proleptic Gregorian calendar, of any year, by eras of 400
    years, which are 146,097 days."""
    year -= month <= 2
    era = year // 400
    of_era = year - era * 400
    of_year = (153 * (month + (-3 if month > 2 else 9)) + 2) // 5 + day - 1
    return era * 146_097 + of_era * 365 + of_era // 4 - of_era // 100 + of_year - 719_468


def clock_place(hour, minute, second, nanos, offset_minutes) -> Fraction:
    whole = hour * 3600 + minute * 60 + second - offset_minutes * 60
    return Fraction(whole) + Fraction(nanos, NANO)


def offset_of(text: str) -> int:
    if text in ("Z", "z"):
        return 0
    return (1 if text[0] == "+" else -1) * (int(text[1:3]) * 60 + int(text[4:6]))


def value_place(fmt: str, v: dict) -> Fraction | tuple:
    """A value's place in the order its format's bounds compare in: a time by its time of day at
    UTC modulo a day, a date-time by its instant, a span by its signed length."""
    if fmt == "date":
        return (v["year"], v["month"], v["day"])
    if fmt == "duration":
        return Fraction(int(v["nanoseconds"]), NANO)
    if fmt == "period":
        return Fraction(v["months"])
    clock = clock_place(v["hour"], v["minute"], v["second"], v["nanosecond"], v["offset_minutes"])
    if fmt == "time":
        return clock % 86400
    return day_number(v["year"], v["month"], v["day"]) * 86400 + clock


def bound_place(fmt: str, text) -> Fraction | tuple | None:
    """A bound's place, of its text; None where it is no text of the format."""
    if not isinstance(text, str):
        return None
    if fmt == "date":
        m = DATE_TEXT.fullmatch(text)
        return tuple(int(part) for part in m.groups()) if m else None
    if fmt == "duration":
        m = DURATION_TEXT.fullmatch(text)
        if not m or text.endswith(("P", "T")):
            return None
        w, d, h, mi, s = (int(g or 0) for g in m.groups()[1:6])
        whole = Fraction(w * 604800 + d * 86400 + h * 3600 + mi * 60 + s)
        span = whole + (Fraction(int(m[7]), 10 ** len(m[7])) if m[7] else 0)
        return -span if m[1] else span
    if fmt == "period":
        m = PERIOD_TEXT.fullmatch(text)
        if not m or text.endswith("P"):
            return None
        months = int(m[2] or 0) * 12 + int(m[3] or 0)
        return Fraction(-months if m[1] else months)
    day = None
    if fmt == "date-time":
        day, text = bound_place("date", text[:10]), text[11:]
        if day is None:
            return None
    m = CLOCK_TEXT.fullmatch(text)
    if not m:
        return None
    nanos = int((m[4] or "0").ljust(9, "0"))
    clock = clock_place(int(m[1]), int(m[2]), int(m[3]), nanos, offset_of(m[5]))
    return clock % 86400 if day is None else day_number(*day) * 86400 + clock


BREAKS = [
    ("min", lambda at, b: at < b),
    ("exclusive_min", lambda at, b: at <= b),
    ("max", lambda at, b: at > b),
    ("exclusive_max", lambda at, b: at >= b),
]


def length_broken(text: str, options: dict) -> str | None:
    """The length the text breaks, of its code points."""
    count = len(lc.code_points(text))
    if count < options.get("min_length", 0):
        return "min_length"
    return "max_length" if count > options.get("max_length", 64) else None


def writer_reason(fmt: str, v: dict) -> str | None:
    """The writer's reason of a value the form cannot spell or the library cannot hold."""
    if fmt in ("date", "date-time") and not 0 <= v["year"] <= 9999:
        return "YEAR"
    if fmt == "duration" and abs(int(v["nanoseconds"])) > 2**63 - 1:
        return "MAGNITUDE"
    if fmt == "period" and not -(2**31) <= v["months"] <= 2**31 - 1:
        return "MONTHS_RANGE"
    if fmt == es.FORMAT and v["nanosecond"]:
        return es.FRACTION
    return None


def text_of(fmt: str, v: dict, z_reading: str) -> str:
    if fmt == "date":
        return date_text(v)
    if fmt == "time":
        return time_text(v, z_reading)
    if fmt == "date-time":
        return date_text(v) + "T" + time_text(v, z_reading)
    if fmt == "duration":
        return duration_text(int(v["nanoseconds"]))
    if fmt == "period":
        return period_text(v["months"])
    return str(v["seconds"])


def hub_write(fmt: str, v: dict, options: dict) -> tuple:
    """What the format made with ``options`` writes for ``v``, by the checker's own means:
    ``("written", text)``, ``("reason", name)`` or ``("constraint", name, count)``. It returns for
    every value of the format's shape: a writer's reason first; then a length of the text it would
    write, with its code points; then a count's digits; then each other option in the table's
    order. A count's side with no bound set has the default (The choices)."""
    if not builds(fmt, options):
        return NO_PARSER
    reason = writer_reason(fmt, v)
    if reason:
        return ("reason", reason)
    text = text_of(fmt, v, options.get("z_reading", "rfc9557"))
    if fmt in ("duration", "period", es.FORMAT):
        length = length_broken(text, options)
        if length:
            return ("constraint", length, len(lc.code_points(text)))
    if fmt == es.FORMAT:
        if len(text.lstrip("-")) > options.get(es.DIGITS, len(text)):
            return ("reason", "DIGIT")
        sides = dict(options)
        if "min" not in sides and "exclusive_min" not in sides:
            sides["min"] = SECONDS_LEAST
        if "max" not in sides and "exclusive_max" not in sides:
            sides["max"] = SECONDS_MOST
        for name, breaks in BREAKS:
            if isinstance(sides.get(name), int) and breaks(v["seconds"], sides[name]):
                return ("constraint", name, None)
        return ("written", text)
    nanos = int(v["nanoseconds"]) % NANO if fmt == "duration" else v.get("nanosecond", 0)
    digits = options.get("fraction_digits")
    if isinstance(digits, int) and 0 <= digits <= 9 and nanos % 10 ** (9 - digits):
        return ("constraint", "fraction_digits", None)
    at = value_place(fmt, v)
    for name, breaks in BREAKS:
        if name in options:
            bound = bound_place(fmt, options[name])
            if bound is None:
                return NO_PARSER
            if breaks(at, bound):
                return ("constraint", name, None)
    if "multiple_of" in options:
        step = bound_place(fmt, options["multiple_of"])
        if not step:
            return NO_PARSER
        if abs(at) % step:
            return ("constraint", "multiple_of", None)
    return ("written", text)


def builds(fmt: str, options: dict) -> bool:
    """Whether a parser is made with ``options`` (The options): each in its range, one bound a side,
    and bounds that leave a value, a count's held to the other side's default."""
    if {"min", "exclusive_min"} <= options.keys() or {"max", "exclusive_max"} <= options.keys():
        return False
    least, most = options.get("min_length", 0), options.get("max_length", 64)
    if fmt in ("duration", "period", es.FORMAT) and not (
        least >= 0 and max(least, 1) <= most <= 512
    ):
        return False
    if not 0 <= options.get("fraction_digits", 0) <= 9 or not 1 <= options.get(es.DIGITS, 1) <= 512:
        return False
    sides = [
        options.get("min", options.get("exclusive_min")),
        options.get("max", options.get("exclusive_max")),
    ]
    if fmt == es.FORMAT:
        if any(isinstance(b, int) and abs(b) > es.WIDEST for b in sides):
            return False
        sides = [
            SECONDS_LEAST if sides[0] is None else sides[0],
            SECONDS_MOST if sides[1] is None else sides[1],
        ]
    else:
        sides = [None if b is None else bound_place(fmt, b) for b in sides]
    if None in sides:
        return True
    exclusive = "exclusive_min" in options or "exclusive_max" in options
    return sides[0] < sides[1] or (sides[0] == sides[1] and not exclusive)


def write_of(fmt: str):
    """The ``write`` given to the shared checker for ``fmt``."""
    return lambda value, options: hub_write(fmt, value, options)


SPELLING = "the contract's spelling out of bounds:"


def spelling_faults(cases_dir: Path) -> list[str]:
    """The README's list of the accepted cases whose ``written`` breaks a length of their own,
    against the cases, both ways: an id listed that is no such case, and such a case not listed."""
    readme = cases_dir / "README.md"
    if not readme.is_file():
        return []
    prose = " ".join(readme.read_text(encoding="utf-8").split())
    if SPELLING not in prose:
        return [f"README.md: no list after {SPELLING!r}"]
    listed, full = [], ""
    for named in re.findall(r"`([^`]+)`", prose.split(SPELLING, 1)[1].split(". A reader", 1)[0]):
        # A short id takes the family and format of the full id before it.
        full = ".".join(full.split(".")[:2]) + named if named.startswith(".") else named
        listed.append(full)
    found = []
    for case in cases_of(cases_dir):
        written = case.get("written")
        if "value" in case or not isinstance(written, str):
            continue
        spans = ("duration", "period", es.FORMAT)
        if case.get("format") in spans and length_broken(written, case.get("options") or {}):
            found.append(case.get("id"))
    faults = [f"README.md: {i} is listed as a spelling out of bounds, and is none" for i in listed
              if i not in found]  # fmt: skip
    faults += [f"README.md: {i}, a spelling out of bounds, is not listed" for i in found
               if i not in listed]  # fmt: skip
    words = {14: "Fourteen"}.get(len(found), f"{len(found):,}")
    if f"{words} accepted cases state a `written`" not in prose:
        faults.append(f"README.md: the list of the spellings out of bounds is not of {words}")
    return faults


EPOCH = lc.Format(es.FORMAT, writes=True, octets=True, written=True, options=EPOCH_OPTIONS,
                  defaults=frozenset({"max_length", "min", "max"}),
                  reasons={"DIGIT": True}, write_reasons=frozenset({es.FRACTION}),
                  constraints=frozenset((*es.LENGTHS, *es.BOUNDS)), value=epoch_value,
                  options_refused=True, digit_bounds={es.DIGITS: "DIGIT"},
                  write=write_of(es.FORMAT))  # fmt: skip


SPEC = lc.Spec(
    {
        f.name: f
        for f in [
            reader("date", BOUNDS, DATE_TIME_REASONS, ("YEAR",), DATE),
            reader("time", BOUNDS | FRACTION | Z_READING, DATE_TIME_REASONS, (), TIME),
            reader(
                "date-time",
                BOUNDS | FRACTION | Z_READING,
                DATE_TIME_REASONS,
                ("YEAR",),
                DATE | TIME,
            ),
            # MAGNITUDE and MONTHS_RANGE are a read's reasons, of a text past the library's
            # range, and a writer's, of a value past it, which no read gives: the same fault.
            reader(
                "duration",
                LENGTHS | BOUNDS | FRACTION | STEP,
                SPAN_REASONS,
                ("MAGNITUDE",),
                DURATION,
            ),
            reader(
                "period", LENGTHS | BOUNDS | STEP, SPAN_REASONS, ("MONTHS_RANGE",), {"months": ANY}
            ),
            EPOCH,
        ]
    },
    marks=marks,
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    faults = spelling_faults(cases)
    if not args.cases:
        faults += choice_faults(cases / "README.md")
    for fault in faults:
        print(fault)
    # The shared check runs whatever the hub's found, so that each fault of either is named.
    # Given the hub's faults, its last line counts them with its own.
    try:
        lc.main_check(SPEC, cases, None if args.cases else write_cases.families, faults)
    except SystemExit as e:
        status = e.code
    else:
        status = 0
    sys.exit(1 if faults or status else 0)


if __name__ == "__main__":
    main()
