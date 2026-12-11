"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, and
that the suite and the disputed cases are as ``write_cases.py`` writes them. Exits 1 on any fault,
naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import ltr8cases as lc  # noqa: E402
import write_cases  # noqa: E402

ANY = lc.an_int(-lc.LARGEST)
BOUNDS = {name: lc.a_string() for name in ("min", "exclusive_min", "max", "exclusive_max")}
FRACTION = {"fraction_digits": ANY}
STEP = {"multiple_of": lc.a_string()}
DATE = {"year": lc.an_int(0, 9999), "month": lc.an_int(1, 12), "day": lc.an_int(1, 31)}
CLOCK = {"hour": lc.an_int(0, 23), "minute": lc.an_int(0, 59), "second": lc.an_int(0, 59),
         "nano": lc.an_int(0, 999_999_999)}  # fmt: skip
TIME = CLOCK | {"offset_seconds": lc.an_int(-86340, 86340), "unknown_offset": lc.a_bool}
HOST_DATE = {"year": ANY, "month": lc.an_int(1, 12), "day": lc.an_int(1, 31)}
HOST_TIME = CLOCK | {"offset_seconds": lc.an_int(-64800, 64800)}
DURATION = {"seconds": ANY, "nano": lc.an_int(0, 999_999_999)}
DATE_TIME_REASONS = {reason: True for reason in (
    "DIGIT", "SEPARATOR", "OFFSET", "END", "TRAILING", "FRACTION_LENGTH", "MONTH", "DAY", "HOUR", "MINUTE",
    "SECOND", "LEAP_SECOND", "OFFSET_HOUR", "OFFSET_MINUTE")}  # fmt: skip
SPAN_REASONS = {reason: True for reason in (
    "DIGIT", "DESIGNATOR", "COMPONENT", "ORDER", "END", "TRAILING", "EMPTY", "FRACTION_LENGTH", "MAGNITUDE",
    "MONTHS_RANGE")}  # fmt: skip


def reader(name: str, options: dict, reasons: dict, value: dict) -> lc.Format:
    return lc.Format(name, octets=True, written=True, options=options, reasons=reasons,
                     constraints=frozenset(options), value=lc.an_object(value), options_refused=True)  # fmt: skip


def writer(name: str, reasons: tuple[str, ...], value: dict) -> lc.Format:
    return lc.Format(name, reads=False, writes=True, reasons=dict.fromkeys(reasons, False),
                     value=lc.an_object(value))  # fmt: skip


SPEC = lc.Spec(
    {
        f.name: f
        for f in [
            reader("date", BOUNDS, DATE_TIME_REASONS, DATE),
            reader("time", BOUNDS | FRACTION, DATE_TIME_REASONS, TIME),
            reader("date-time", BOUNDS | FRACTION, DATE_TIME_REASONS, DATE | TIME),
            reader("duration", BOUNDS | FRACTION | STEP, SPAN_REASONS, DURATION),
            reader("period", BOUNDS | STEP, SPAN_REASONS, {"months": lc.an_int(-(2**31), 2**31 - 1)}),
            writer("date-text", ("YEAR",), HOST_DATE),
            writer("time-text", ("OFFSET_SECONDS",), HOST_TIME),
            writer("date-time-text", ("YEAR", "OFFSET_SECONDS"), HOST_DATE | HOST_TIME),
            writer("duration-text", ("MAGNITUDE",), DURATION),
            writer("period-text", ("DAYS", "MONTHS_RANGE"), {"years": ANY, "months": ANY, "days": ANY}),
        ]
    }
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    cases = args.cases or HERE.parent / "cases"
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
