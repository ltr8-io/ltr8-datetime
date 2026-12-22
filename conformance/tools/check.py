"""Checks the suite without any port: every file and case against the contract in
``../cases/README.md`` and the formats below, the README's table of families against the files, the
rows of its table of choices that ``epoch_seconds.CHOICES`` names against the cases each choice
decides, and that the suite and the disputed cases are as ``write_cases.py`` writes them. Exits 1 on
any fault, naming each.

usage: check.py [--cases DIR]

Given ``--cases``, it checks that directory and not the hub's, and skips the comparison with the
writer: it is how a copy with planted faults is checked.
"""

from __future__ import annotations

import argparse
import re
import sys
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
    """A format that reads a text and writes a value; ``writes`` are the reasons a writer alone
    gives. A format with ``z_reading`` has a writer that takes options."""
    return lc.Format(name, writes=True, octets=True, written=True, options=options,
                     defaults=frozenset({"max_length"} & options.keys()),
                     reasons=reasons | dict.fromkeys(writes, False),
                     constraints=frozenset(options) - Z_READING.keys(),
                     value=lc.an_object(value), options_refused=True,
                     writer_options="z_reading" in options)  # fmt: skip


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


EPOCH = lc.Format(es.FORMAT, writes=True, octets=True, written=True, options=EPOCH_OPTIONS,
                  defaults=frozenset({"max_length", "min", "max"}),
                  reasons={"DIGIT": True, es.FRACTION: False},
                  constraints=frozenset((*es.LENGTHS, *es.BOUNDS)), value=epoch_value,
                  options_refused=True)  # fmt: skip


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
            reader("duration", LENGTHS | BOUNDS | FRACTION | STEP, SPAN_REASONS, (), DURATION),
            reader("period", LENGTHS | BOUNDS | STEP, SPAN_REASONS, (), {"months": ANY}),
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
    if not args.cases:
        faults = choice_faults(cases / "README.md")
        for fault in faults:
            print(fault)
        if faults:
            sys.exit(1)
    lc.main_check(SPEC, cases, None if args.cases else write_cases.families)


if __name__ == "__main__":
    main()
