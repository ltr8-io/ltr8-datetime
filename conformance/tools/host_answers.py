"""Counts what Python's ``datetime`` answers for the suite's texts, for docs/surface.md.

usage: host_answers.py [--cases DIR]

The texts are those of the cases of each format that hold ``input`` and state no option, each text
counted once. That leaves out the cases of ``octets``, of a lone surrogate, which hold ``input`` as
an array of code points, and of ``value``. The Go port's ``host_test.go`` asks the Go's ``time`` of
the same texts. Every figure of the table "What the host answers" is one of these counts, and is
printed here for the Python that runs this script.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
FORMATS = ("date", "time", "date-time", "duration", "period")
READERS = {
    "date": dt.date.fromisoformat,
    "time": dt.time.fromisoformat,
    "date-time": dt.datetime.fromisoformat,
}
FRACTION = re.compile(r"\.([0-9]+)")


def texts(cases: list[dict], form: str) -> tuple[list[dict], list[dict]]:
    """The cases of a format that hold a text and state no option, one a text: read, and refused."""
    seen: set[str] = set()
    accepted: list[dict] = []
    refused: list[dict] = []
    for case in cases:
        text = case.get("input")
        if case["format"] != form or case.get("options") or not isinstance(text, str):
            continue
        if text in seen:
            continue
        seen.add(text)
        (accepted if "accepted" in case else refused).append(case)
    return accepted, refused


def reads(reader, text: str) -> bool:
    try:
        reader(text)
    except ValueError:
        return False
    return True


def drops(text: str) -> bool:
    """Whether a text has a digit other than 0 past the sixth of its fraction."""
    match = FRACTION.search(text)
    return match is not None and match.group(1)[6:].strip("0") != ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--cases", type=Path, default=HERE.parent / "cases")
    args = parser.parse_args()
    cases = [
        case
        for path in sorted(args.cases.glob("*.json"))
        for case in json.loads(path.read_text(encoding="utf-8"))["cases"]
    ]
    print(f"Python {sys.version.split()[0]}")
    for form in FORMATS:
        accepted, refused = texts(cases, form)
        print(f"{form}: {len(accepted)} read, {len(refused)} refused")
        reader = READERS.get(form)
        if reader is None:
            continue
        takes = [c["input"] for c in refused if reads(reader, c["input"])]
        refuses = [c["input"] for c in accepted if not reads(reader, c["input"])]
        dropped = [c["input"] for c in accepted if reads(reader, c["input"]) and drops(c["input"])]
        print(f"  the host takes {len(takes)} of those refused: {', '.join(map(repr, takes))}")
        print(f"  it refuses {len(refuses)} of those read: {', '.join(map(repr, refuses))}")
        print(f"  it drops a digit past the sixth of a fraction of {len(dropped)}")
        if form == "date-time":
            held = [c for c in accepted if reads(reader, c["input"])]
            differs = [c for c in held if reader(c["input"]).isoformat() != c["written"]]
            print(f"  isoformat() differs from the text written for {len(differs)} of {len(held)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
