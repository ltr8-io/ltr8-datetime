"""The cases of ``epoch-seconds``, ltr8-io/ltr8-datetime#58: a count of seconds from
1970-01-01T00:00:00Z, leap seconds not counted, read from ``["-"] 1*DIGIT`` and written back.
``write_cases.py`` calls ``cases``; ``check.py`` calls ``choices`` and ``FORMAT``'s spec.

Every answer is derived twice, by two means that share no code. ``scan`` reads the code points (or
octets) one at a time by the rules ``../cases/README.md`` states, adds each digit to the count,
builds the canonical text as it goes, and judges the bounds one after another in the README's
order; it gives the reason and the index. ``standard`` reads by a regular expression of the
grammar, Python's ``int`` for the count and ``str`` for its text, the longest prefix that some text
of the format continues for the index, an interval of ``fractions.Fraction`` for the bounds, and
``datetime`` for the date-time of a count. A case is written only where the two agree; anywhere
else the writer stops.

``coverage`` then stops the writer unless every class of case below is held, and ``choices``
recomputes every case under each reading that awaits a ruling, so that each row of the README's
table of choices names exactly the cases whose answer that reading decides.
"""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Callable
from dataclasses import dataclass
from fractions import Fraction

import ltr8cases as lc

FORMAT = "epoch-seconds"
CAPABILITY = "epoch_seconds"  # the hub's own: a case whose format is epoch-seconds
ZEROS = "allow_leading_zeros"
BOUNDS = ("min", "exclusive_min", "max", "exclusive_max")
LENGTHS = ("min_length", "max_length")
FRACTION = "FRACTION"  # the writer's reason: a value with a fraction of a second
WIDEST = 999_999_999_999_999  # the widest a bound may reach, either side of zero
LEAST = -62_167_219_200  # 0000-01-01T00:00:00Z, the least count where min is not set
MOST = 253_402_300_799  # 9999-12-31T23:59:59Z, the greatest where max is not set
MAX_LENGTH = 64  # where max_length is not set
UPPER = 512  # the greatest max_length
DAY = 86_400
CYCLE = 146_097 * DAY  # 400 Gregorian years


class Refused(Exception):
    def __init__(self, reason: str, index: int):
        super().__init__(reason, index)
        self.reason = reason
        self.index = index


@dataclass(frozen=True)
class Readings:
    """The readings of the points that await a ruling, each ``False`` as the suite reads it.

    - ``text_as_read``: the text answer is the text read, leading zeros and ``-0`` kept, and not
      the count's canonical text.
    - ``default_until_named``: the default ``min`` holds until ``min`` itself is set, and the
      default ``max`` until ``max`` is, so that an exclusive bound narrows within the default range
      and never widens it.
    - ``defaults_unjudged``: a parser's bounds are compared when it is made with each other alone,
      and not with the other side's default, so that a ``min`` past the default ``max`` makes a
      parser that refuses every text.
    - ``length``: when a length is judged: ``first``, before the syntax, as a duration's, which
      is settled and no choice; or ``after_syntax``, before the bounds; or ``last``. The other two
      serve ``coverage`` alone, to find the cases where two faults meet.
    """

    text_as_read: bool = False
    default_until_named: bool = False
    defaults_unjudged: bool = False
    length: str = "first"


RULED = Readings()


# The scan: one code point or octet at a time.


def scan(units: list[int], zeros: bool) -> tuple[int, str]:
    """The count and its canonical text, or ``Refused``: ``DIGIT`` at the first unit that no text
    of the format holds there, or at the end where the text ends before a digit."""
    to = len(units)
    i = 1 if to and units[0] == 0x2D else 0
    first = i
    count = 0
    digits: list[str] = []
    while i < to and 0x30 <= units[i] <= 0x39:
        if i > first and units[first] == 0x30 and not zeros:
            raise Refused("DIGIT", i)
        count = count * 10 + units[i] - 0x30
        if digits or units[i] != 0x30:
            digits.append(chr(units[i]))
        i += 1
    if i == first or i < to:
        raise Refused("DIGIT", i)
    negative = first == 1 and count != 0
    return (-count if negative else count), ("-" if negative else "") + ("".join(digits) or "0")


def lower_of(options: dict, readings: Readings) -> tuple[str, int, bool] | None:
    """The lower bound a count is held to: its option's name, its figure, whether exclusive."""
    for name in ("min", "exclusive_min"):
        if name in options:
            return name, options[name], name == "exclusive_min"
    return None


def upper_of(options: dict, readings: Readings) -> tuple[str, int, bool] | None:
    for name in ("max", "exclusive_max"):
        if name in options:
            return name, options[name], name == "exclusive_max"
    return None


def defaults(options: dict, readings: Readings) -> tuple[bool, bool]:
    """Whether the default min and the default max hold."""
    if readings.default_until_named:
        return "min" not in options, "max" not in options
    return (
        "min" not in options and "exclusive_min" not in options,
        "max" not in options and "exclusive_max" not in options,
    )


def judged(count: int, options: dict, readings: Readings) -> str | None:
    """The first bound the count breaks, in the README's order."""
    low, high = defaults(options, readings)
    if ("min" in options and count < options["min"]) or (low and count < LEAST):
        return "min"
    if "exclusive_min" in options and count <= options["exclusive_min"]:
        return "exclusive_min"
    if ("max" in options and count > options["max"]) or (high and count > MOST):
        return "max"
    if "exclusive_max" in options and count >= options["exclusive_max"]:
        return "exclusive_max"
    return None


def builds(options: dict, readings: Readings = RULED) -> bool:
    least = options.get("min_length", 0)
    if least < 0 or not max(least, 1) <= options.get("max_length", MAX_LENGTH) <= UPPER:
        return False
    if ("min" in options and "exclusive_min" in options) or (
        "max" in options and "exclusive_max" in options
    ):
        return False
    for name in BOUNDS:
        if name not in options:
            continue
        # A bound past the widest by its own figure makes no parser, an exclusive one among them.
        if abs(options[name]) > WIDEST:
            return False
    low, high = defaults(options, readings)
    lowers = [lower_of(options, readings)]
    uppers = [upper_of(options, readings)]
    if not readings.defaults_unjudged:
        lowers.append(("min", LEAST, False) if low else None)
        uppers.append(("max", MOST, False) if high else None)
    for lo in filter(None, lowers):
        for hi in filter(None, uppers):
            if lo[1] > hi[1] or (lo[1] == hi[1] and (lo[2] or hi[2])):
                return False
    return True


def length_of(case: dict) -> int:
    """The code points of the text, each maximal subpart of ill-formed UTF-8 one."""
    if "octets" in case:
        return utf8_code_points(bytes.fromhex(case["octets"]))
    return len(lc.code_points(case["input"])) if "input" in case else -1


def utf8_code_points(octets: bytes) -> int:
    """Counted by the Unicode Standard's Table 3-7, a maximal subpart of an ill-formed sequence
    counting one, as the U+FFFD a decoder puts in its place."""
    count, i = 0, 0
    while i < len(octets):
        lead = octets[i]
        i += 1
        count += 1
        if lead < 0xC2 or lead > 0xF4:
            continue
        need = 1 + (lead >= 0xE0) + (lead >= 0xF0)
        low = {0xE0: 0xA0, 0xF0: 0x90}.get(lead, 0x80)
        high = {0xED: 0x9F, 0xF4: 0x8F}.get(lead, 0xBF)
        for k in range(need):
            if i < len(octets) and (low if k == 0 else 0x80) <= octets[i] <= (
                high if k == 0 else 0xBF
            ):
                i += 1
            else:
                break
    return count


def length_broken(case: dict, options: dict) -> str | None:
    n = length_of(case)
    if n < options.get("min_length", 0):
        return "min_length"
    return "max_length" if n > options.get("max_length", MAX_LENGTH) else None


def answer(case: dict, readings: Readings = RULED) -> tuple:
    """A case's answer by the scan, under ``readings``: what a reader is held to."""
    options = case.get("options", {})
    if not builds(options, readings):
        return ("options",)
    if "value" in case:
        v = case["value"]
        return ("refused", FRACTION) if v["nanosecond"] else ("written", str(v["seconds"]))
    if "input" not in case and "octets" not in case:
        return ("built",)
    units = (
        list(bytes.fromhex(case["octets"])) if "octets" in case else lc.code_points(case["input"])
    )
    length = length_broken(case, options)
    if length and readings.length == "first":
        return ("constraint", length)
    try:
        count, text = scan(units, options.get(ZEROS, False))
    except Refused as r:
        return ("reason", r.reason, r.index)
    if length and readings.length == "after_syntax":
        return ("constraint", length)
    broken = judged(count, options, readings)
    if broken:
        return ("constraint", broken)
    if length:
        return ("constraint", length)
    if readings.text_as_read:
        text = lc.as_text(case["input"])
    return ("accepted", count, text)


# The standard's means: a regular expression, Python's int, an interval, datetime.

GRAMMAR = {False: re.compile(r"-?(?:0|[1-9][0-9]*)"), True: re.compile(r"-?[0-9]+")}
PREFIX = {False: re.compile(r"-?(?:0|[1-9][0-9]*)?"), True: re.compile(r"-?[0-9]*")}


def standard(text: str, zeros: bool) -> tuple[int, str] | tuple[str, int]:
    """``(count, text)`` where the grammar holds the text, else ``("DIGIT", index)``: the index is
    the length of the longest prefix that a text of the format begins with."""
    if GRAMMAR[zeros].fullmatch(text):
        count = int(text)
        return count, str(count)
    index = max(k for k in range(len(text) + 1) if PREFIX[zeros].fullmatch(text[:k]))
    return "DIGIT", index


def interval(options: dict) -> tuple[Fraction, Fraction, str, str]:
    """The bounds as a closed interval of fractions, an exclusive one moved half a second in, with
    the name of each side's option."""
    half = Fraction(1, 2)
    lo, lo_name = Fraction(LEAST), "min"
    hi, hi_name = Fraction(MOST), "max"
    if "min" in options:
        lo = Fraction(options["min"])
    elif "exclusive_min" in options:
        lo, lo_name = options["exclusive_min"] + half, "exclusive_min"
    if "max" in options:
        hi = Fraction(options["max"])
    elif "exclusive_max" in options:
        hi, hi_name = options["exclusive_max"] - half, "exclusive_max"
    return lo, hi, lo_name, hi_name


def standard_builds(options: dict) -> bool:
    if options.get("min_length", 0) < 0:
        return False
    if not 1 <= options.get("max_length", MAX_LENGTH) <= UPPER:
        return False
    if options.get("min_length", 0) > options.get("max_length", MAX_LENGTH):
        return False
    if len({"min", "exclusive_min"} & options.keys()) == 2:
        return False
    if len({"max", "exclusive_max"} & options.keys()) == 2:
        return False
    if any(options[n] < -WIDEST or options[n] > WIDEST for n in BOUNDS if n in options):
        return False
    lo, hi, _, _ = interval(options)
    return lo <= hi


def standard_judged(count: int, options: dict) -> str | None:
    lo, hi, lo_name, hi_name = interval(options)
    if count < lo:
        return lo_name
    return hi_name if count > hi else None


def date_time(count: int) -> str:
    """The count's date-time at UTC, by days from the civil calendar (H. Hinnant's algorithm)."""
    days, second = divmod(count, DAY)
    z = days + 719_468
    era = z // 146_097
    doe = z - era * 146_097
    yoe = (doe - doe // 1460 + doe // 36_524 - doe // 146_096) // 365
    doy = doe - (365 * yoe + yoe // 4 - yoe // 100)
    mp = (5 * doy + 2) // 153
    day = doy - (153 * mp + 2) // 5 + 1
    month = mp + 3 if mp < 10 else mp - 9
    year = yoe + era * 400 + (month <= 2)
    h, rest = divmod(second, 3600)
    return f"{year:04d}-{month:02d}-{day:02d}T{h:02d}:{rest // 60:02d}:{rest % 60:02d}Z"


def standard_date_time(count: int) -> str:
    """The same by ``datetime``, which holds years 1 to 9999: year 0000 is read 400 years on,
    a whole cycle of the Gregorian calendar, and 400 taken from the year."""
    shift = 400 if count < -62_135_596_800 else 0
    epoch = dt.datetime(1970, 1, 1, tzinfo=dt.UTC)
    t = epoch + dt.timedelta(seconds=count + (CYCLE if shift else 0))
    return f"{t.year - shift:04d}" + t.strftime("-%m-%dT%H:%M:%SZ")


def digits_of(n: int) -> str:
    """A count's text by repeated division, the writer's second means."""
    if n == 0:
        return "0"
    out, m = [], abs(n)
    while m:
        m, d = divmod(m, 10)
        out.append(chr(0x30 + d))
    return ("-" if n < 0 else "") + "".join(reversed(out))


# Writing the cases


def read(
    w,
    group: str,
    text: str = "",
    options: dict | None = None,
    octets: bytes | None = None,
    convert: bool = False,
) -> dict:
    """A case reading ``text`` (or ``octets``) under ``options``, answered by both means."""
    options = options or {}
    assert builds(options), options
    assert standard_builds(options), options
    case: dict = {"format": FORMAT}
    if options:
        case["options"] = options
    if octets is not None:
        case["octets"] = octets.hex()
    else:
        case["input"] = lc.text(text)
    got = answer(case)
    zeros = options.get(ZEROS, False)
    # The standard's means: the length, then the grammar, then the interval.
    if octets is not None:
        counted = len(octets.decode("utf-8", "replace"))
        units = octets.decode("latin-1")
    else:
        counted = len(text.encode("utf-16-le", "surrogatepass")) // 2 - sum(
            1 for c in text if ord(c) > 0xFFFF
        )
        units = text
    if counted < options.get("min_length", 0):
        expected: tuple = ("constraint", "min_length")
    elif counted > options.get("max_length", MAX_LENGTH):
        expected = ("constraint", "max_length")
    else:
        read_ = standard(units, zeros)
        if read_[0] == "DIGIT":
            expected = ("reason", "DIGIT", read_[1])
        elif standard_judged(read_[0], options):
            expected = ("constraint", standard_judged(read_[0], options))
        else:
            expected = ("accepted", *read_)
    if got != expected:
        raise SystemExit(
            f"{FORMAT} {text!r} {options}: the scan answers {got}, the standard {expected}"
        )
    if got[0] == "constraint":
        case["refused"] = {"constraint": got[1]}
    elif got[0] == "reason":
        case["refused"] = {"reason": got[1], "index": got[2]}
    else:
        accepted = {"seconds": got[1], "text": got[2]}
        if convert:
            stated = date_time(got[1])
            if not LEAST <= got[1] <= MOST or stated != standard_date_time(got[1]):
                raise SystemExit(f"{FORMAT} {text!r}: the date-time {stated}")
            accepted["date_time"] = stated
        if digits_of(got[1]) != got[2]:
            raise SystemExit(
                f"{FORMAT} {text!r}: written {got[2]}, by division {digits_of(got[1])}"
            )
        case["accepted"] = accepted
        case["written"] = got[2]
    return w.add(w.current, group, case)


def value(w, group: str, seconds: int, nanosecond: int = 0) -> dict:
    case: dict = {"format": FORMAT, "value": {"nanosecond": nanosecond, "seconds": seconds}}
    got = answer(case)
    if got[0] == "written":
        assert got[1] == digits_of(seconds), seconds
        case["written"] = got[1]
    else:
        case["refused"] = {"reason": FRACTION}
    return w.add(w.current, group, case)


def refuse_options(w, group: str, options: dict) -> dict:
    assert not builds(options), options
    assert not standard_builds(options), options
    return w.add(
        w.current, group, {"format": FORMAT, "options": options, "refused": {"options": True}}
    )


def edits(text: str, replacements: list[str], continuations: list[str]) -> list[str]:
    """``text`` with each character in turn put to each replacement, cut at each length, and with
    each continuation after it."""
    out = []
    for i, c in enumerate(text):
        out += [text[:i] + r + text[i + 1 :] for r in replacements if r != c]
    out += [text[:n] for n in range(len(text))]
    out += [text + c for c in continuations]
    return out


# Characters put in a count's place: a letter, the signs, a point, an exponent, a space, digits of
# ASCII, an Arabic-Indic and a fullwidth digit, a mathematical digit and an emoji beyond U+FFFF.
REPLACEMENTS = [
    "x",
    "-",
    "+",
    ".",
    "e",
    " ",
    "0",
    "5",
    "\u0661",
    "\uff11",
    "\U0001d7cf",
    "\U0001f600",
]
CONTINUATIONS = ["0", "5", ".", " ", "x", "Z", "\n", "-", "\U0001f600"]

# The issue's cases, each with the answer the issue gives it; the writer stops if one differs.
ISSUE = [
    ("0", None, ("accepted", 0, "0")),
    ("-0", None, ("accepted", 0, "0")),
    ("1659578233", None, ("accepted", 1659578233, "1659578233")),
    ("-1659578233", None, ("accepted", -1659578233, "-1659578233")),
    ("253402300799", None, ("accepted", 253402300799, "253402300799")),
    ("253402300800", None, ("constraint", "max")),
    ("-62167219200", None, ("accepted", -62167219200, "-62167219200")),
    ("-62167219201", None, ("constraint", "min")),
    ("007", None, ("reason", "DIGIT", 1)),
    ("007", {ZEROS: True}, ("accepted", 7, "7")),
    ("+1", None, ("reason", "DIGIT", 0)),
    ("1.5", None, ("reason", "DIGIT", 1)),
    ("", None, ("reason", "DIGIT", 0)),
    ("-", None, ("reason", "DIGIT", 1)),
    ("-x", None, ("reason", "DIGIT", 1)),
    ("999999999999999", {"min": -WIDEST, "max": WIDEST}, ("accepted", WIDEST, "999999999999999")),
    (
        "-999999999999999",
        {"min": -WIDEST, "max": WIDEST},
        ("accepted", -WIDEST, "-999999999999999"),
    ),
]

WIDE = {"min": -WIDEST, "max": WIDEST}
# Counts past 64 bits and at their edges, and one that 2^64 wraps to a count of the range.
OVERFLOW = [
    str(n)
    for n in (
        2**31 - 1,
        2**31,
        2**32,
        2**53 - 1,
        2**53,
        2**63 - 1,
        2**63,
        2**64 - 1,
        2**64,
        2**64 + 5,
        2**64 + 1659578233,
        10**19,
        10**20 - 1,
        10**20,
        10**30,
        10**40 + 7,
    )
]
OVERFLOW += ["-" + t for t in OVERFLOW] + [str(-(2**31)), str(-(2**31) - 1), str(-(2**63) + 1)]


def cases(w) -> None:
    """Every family of epoch-seconds, and its octets in the ``octets`` family."""
    w.family(
        "epoch-seconds-grammar",
        "Counts of seconds from the epoch with each character put to another, cut and continued,"
        " and texts that a host's reading of a number takes, read with no option; and the cases"
        " ltr8-io/ltr8-datetime#58 names, with the answers it gives them.",
    )
    for text, options, expected in ISSUE:
        case = read(w, "issue", text, options)
        if answer(case) != expected:
            raise SystemExit(f"{FORMAT} {text!r}: {answer(case)}, where the issue gives {expected}")
    seen: set[str] = set()
    for base in ["1659578233", "-1659578233", "0", "-0"]:
        for text in edits(base, REPLACEMENTS, CONTINUATIONS):
            if text not in seen:
                seen.add(text)
                read(w, "edit", text)
    for text in [
        "+-1",
        "-+1",
        "--1",
        "- 1",
        "1-",
        "1_000",
        "1e5",
        "1E5",
        "0x10",
        "0b1",
        "0o7",
        "1.0",
        "1.",
        ".5",
        "1,5",
        "\u22121",
        "\t1",
        "1\t",
        "\n1",
        "1\r\n",
        "1\u0000",
        "\ufeff1",
        "\u00a01",
        "1\u00a0",
        "Infinity",
        "-Infinity",
        "NaN",
        "@1659578233",
        "1659578233Z",
        "1L",
        "1n",
        "\u0661\u0662",
        "\uff11\uff12",
        "\u00b2",
        "\u0967",
        "1659578233.000",
        "1659578233.5",
        "1.6e9",
        "\ud800",
        "1\udc00",
        "-\ud800",
        "\U0001d7cf\U0001d7ce",
        "-\U0001f600",
    ]:
        read(w, "host", text)

    w.family(
        "epoch-seconds-leading-zeros",
        "Texts of a count led by zeros and not, some of them no count, read with"
        " allow_leading_zeros unset, true and false; each count read is written with no leading"
        " zero.",
    )
    texts = [
        "0",
        "-0",
        "00",
        "-00",
        "007",
        "-007",
        "000",
        "01",
        "-01",
        "0000000000",
        "0" * 20 + "1659578233",
        "-" + "0" * 20 + "1659578233",
        "-01659578233",
        "0x",
        "-0x",
        "00x",
        "0.5",
        "00.5",
        "-0.5",
        "0 ",
        "00 ",
        "0-",
        "000-1",
        "-",
        "0" * 9 + "x",
    ]
    for text in texts:
        for options in (None, {ZEROS: True}, {ZEROS: False}):
            read(w, "zeros", text, options)

    w.family(
        "epoch-seconds-range",
        "Counts at the edges of the default range and past them, at the widest figure of a bound"
        " and past it, past 64 bits with and without leading zeros and at the widest bounds, and"
        " counts with their date-time of the unknown offset, among them either side of three leap"
        " seconds, which are not counted.",
    )
    for n in [
        0,
        1,
        -1,
        LEAST,
        LEAST - 1,
        LEAST + 1,
        MOST,
        MOST + 1,
        MOST - 1,
        WIDEST,
        -WIDEST,
        WIDEST + 1,
        -WIDEST - 1,
        -62135596800,
        253402214400,
    ]:
        read(w, "default", str(n))
    for text in OVERFLOW:
        read(w, "overflow", text)
        read(w, "overflow-widest", text, WIDE)
    for text in OVERFLOW[:12:3] + OVERFLOW[16:28:3]:
        zeroed = text.replace("-", "-000") if text.startswith("-") else "000" + text
        read(w, "overflow-zeros", zeroed, {ZEROS: True})
        read(w, "overflow-zeros", zeroed, {ZEROS: True} | WIDE)
    # Either side of the leap seconds of 1972-06-30, 1998-12-31 and 2016-12-31: each day is 86,400.
    for n in [78796799, 78796800, 915148799, 915148800, 1483228799, 1483228800]:
        read(w, "leap-second", str(n), convert=True)
    for n in [
        0,
        -1,
        1,
        LEAST,
        MOST,
        LEAST + 59 * DAY,
        LEAST + 366 * DAY - 1,
        -62135596800,
        253402214400,
        951782400,
        951868800,
        -2203891200,
        2**31 - 1,
        2**31,
        -(2**31),
        1659578233,
        1798416000,
        -1659578233,
    ]:
        read(w, "conversion", str(n), convert=True)
    read(w, "conversion", "-0", convert=True)
    read(w, "conversion", "000" + str(MOST), {ZEROS: True}, convert=True)

    w.family(
        "epoch-seconds-options",
        "Each bound of a count at its figure and either side, alone and together, at the widest"
        " and past it, beside allow_leading_zeros and after a text refused for its form, and"
        " bounds that admit nothing.",
    )
    singles = [
        {"min": 0},
        {"exclusive_min": 0},
        {"max": 1659578233},
        {"exclusive_max": 1659578233},
        {"min": -1659578233},
        {"exclusive_max": -1},
        {"max": MOST},
        {"min": LEAST},
        {"exclusive_min": LEAST},
        {"exclusive_max": MOST},
        {"exclusive_min": LEAST - 1},
        {"exclusive_max": MOST + 1},
    ]
    for options in singles:
        b = next(iter(options.values()))
        for n in (b - 1, b, b + 1):
            read(w, "single", str(n), options)
        read(w, "single", f"{b}x", options)
    pairs = [
        {"min": 0, "max": 1659578233},
        {"exclusive_min": -1, "exclusive_max": 1},
        {"min": 5, "max": 5},
        {"min": 5, "exclusive_max": 6},
        {"exclusive_min": 4, "max": 5},
        {"exclusive_min": 5, "exclusive_max": 6},
    ]
    for options in pairs:
        lo = options.get("min", options.get("exclusive_min"))
        hi = options.get("max", options.get("exclusive_max"))
        for n in sorted({lo - 1, lo, lo + 1, hi - 1, hi, hi + 1}):
            read(w, "pair", str(n), options)
    wide = [
        {"min": -WIDEST},
        {"max": WIDEST},
        {"exclusive_min": -WIDEST},
        {"exclusive_max": WIDEST},
        WIDE,
        {"exclusive_min": -WIDEST, "exclusive_max": WIDEST},
        {"max": 300000000000},
        {"exclusive_max": 300000000000},
        {"min": -100000000000},
        {"exclusive_min": -100000000000},
        {"exclusive_max": 100},
        {"exclusive_min": -100},
    ]
    for options in wide:
        for n in [
            -WIDEST - 1,
            -WIDEST,
            -WIDEST + 1,
            -100000000001,
            -100000000000,
            LEAST - 1,
            LEAST,
            -101,
            -100,
            100,
            101,
            MOST,
            MOST + 1,
            300000000000,
            300000000001,
            WIDEST - 1,
            WIDEST,
            WIDEST + 1,
        ]:
            read(w, "wide", str(n), options)
        read(w, "wide", "9" * 20, options)
        read(w, "wide", "-" + "9" * 20, options)
    # A bound set alone at the other side's default, which admits that count alone.
    for options in [{"min": MOST}, {"max": LEAST}, {"min": MOST, "max": MOST}]:
        for n in (LEAST, MOST - 1, MOST, MOST + 1):
            read(w, "at-default", str(n), options)
    for text, options in [
        ("007", {ZEROS: True, "min": 7}),
        ("007", {ZEROS: True, "exclusive_min": 7}),
        ("-007", {ZEROS: True, "max": -7}),
        ("0" * 30 + "1", {ZEROS: True, "max": 1}),
        ("0" * 30 + "1", {ZEROS: True, "exclusive_max": 1}),
        ("007", {ZEROS: False, "min": 7}),
        ("-00", {ZEROS: True, "exclusive_min": 0}),
        ("-00", {ZEROS: True, "min": 0}),
        ("1x", {"max": 0}),
        ("-", {"min": 0}),
        ("", {"max": 0}),
    ]:
        read(w, "beside", text, options)
    refused = [
        {"min": 0, "exclusive_min": 0},
        {"max": 0, "exclusive_max": 0},
        {"min": 6, "max": 5},
        {"exclusive_min": 5, "max": 5},
        {"min": 5, "exclusive_max": 5},
        {"exclusive_min": 5, "exclusive_max": 5},
        {"min": WIDEST + 1},
        {"exclusive_min": -WIDEST - 1},
        {"max": WIDEST + 1},
        {"exclusive_max": WIDEST + 1},
        {"min": -WIDEST - 1},
        {"exclusive_max": -WIDEST - 1},
        {"max": -WIDEST - 1},
        {"exclusive_min": WIDEST + 1},
        {"min": -WIDEST - 1, "max": WIDEST + 1},
        {"min": 300000000000},
        {"exclusive_min": MOST},
        {"max": -100000000000},
        {"exclusive_max": LEAST},
        {"min": 1, "max": 0, ZEROS: True},
    ]
    for options in refused:
        refuse_options(w, "refused", options)

    w.family(
        "epoch-seconds-length",
        "Texts of a count at the length limit and past it, by default, set lower and higher, at its"
        " upper bound, and at and below a least length, led by zeros and not, in ASCII, beyond it"
        " and as octets, a length judged before the form and the bounds; and lengths that admit"
        " nothing.",
    )
    z = {ZEROS: True}
    for n in (MAX_LENGTH, MAX_LENGTH + 1):
        read(w, "default", "0" * (n - 1) + "7", z)
        read(w, "default", "-" + "0" * (n - 2) + "7", z)
        read(w, "default", "0" * (n - 1) + "7")
        read(w, "default", "1" * n)
        read(w, "default", "x" * n)
        read(w, "default", "\U0001f600" * n)
        read(w, "default", "\u00e9" * n)
        read(w, "default", "\u20ac" * n)
        read(w, "default", "\ud800" * n)
        read(w, "default", "1" * 32 + "\U0001f600" * (n - 32))
        read(w, "default", "-" + "9" * (n - 2) + "x")
        read(w, "default", "", None, octets=b"1" * (n - 1) + b"\xff")
        read(w, "default", "", None, octets=b"\xbf" * n)
    for n in (UPPER, UPPER + 1):
        read(w, "upper", "0" * (n - 1) + "7", z | {"max_length": UPPER})
        read(w, "upper", "1" * n, {"max_length": UPPER})
        read(w, "upper", "0" * n, {"max_length": UPPER})
        read(w, "upper", "\U0001f600" * n, {"max_length": UPPER})
    for n in (UPPER - 1, UPPER):
        read(w, "upper", "0" * (n - 1) + "7", z | {"min_length": UPPER, "max_length": UPPER})
    for n in (MAX_LENGTH - 1, MAX_LENGTH):
        read(w, "least", "0" * (n - 1) + "7", z | {"min_length": MAX_LENGTH})
    for options, texts in [
        ({"max_length": 13}, ["0" * 12 + "7", "0" * 13 + "7", "1659578233"]),
        ({"max_length": 1}, ["7", "-7", "", "x"]),
        ({"min_length": 3}, ["7", "07", "007", "1x", "-7", "\U0001f600\U0001f600"]),
        ({"min_length": 0}, [""]),
        ({"min_length": 1}, ["", "7"]),
        ({"max_length": MAX_LENGTH + 1}, ["0" * MAX_LENGTH + "7"]),
    ]:
        for text in texts:
            read(w, "set", text, z | options)
            read(w, "set", text, options)
    # The length before the form and before the bounds, and the form before the bounds.
    for text, options in [
        ("9" * 65, None),
        ("9" * 20 + "x", None),
        ("-" + "9" * 20 + "x", None),
        ("7", {"min_length": 2, "min": 50}),
        ("07", z | {"min_length": 2, "min": 50}),
        ("0x", {"min_length": 3}),
        ("99", {"max_length": 1, "max": 5}),
        ("1x", {"max_length": 1}),
        ("99x", {"max": 5}),
        ("0099", {"max": 5}),
        ("0099", z | {"max": 5}),
        ("0" * 70 + "9", z | {"max": 5}),
    ]:
        read(w, "first", text, options)
    for options in [
        {"min_length": -1},
        {"max_length": -1},
        {"max_length": 0},
        {"min_length": 0, "max_length": 0},
        {"max_length": UPPER + 1},
        {"min_length": 4, "max_length": 3},
        {"min_length": MAX_LENGTH + 1},
        {"min_length": UPPER + 1, "max_length": UPPER + 1},
    ]:
        refuse_options(w, "refused", options)

    w.family(
        "epoch-seconds-writing",
        "Counts of seconds written as text, with no leading zero and a sign before a negative"
        " one alone; and values with a fraction of a second, which the writer refuses.",
    )
    for n in [
        0,
        1,
        -1,
        7,
        1659578233,
        -1659578233,
        LEAST,
        MOST,
        LEAST - 1,
        MOST + 1,
        WIDEST,
        -WIDEST,
        WIDEST + 1,
        -WIDEST - 1,
        2**31,
        -(2**31) - 1,
        lc.LARGEST,
        -lc.LARGEST,
    ]:
        value(w, "written", n)
    for n in [0, -1, 1659578233, MOST, -lc.LARGEST]:
        for nano in (1, 500000000, 999999999):
            value(w, "fraction", n, nano)

    w.family("octets")
    for octets, options in [
        (b"\xff", None),
        (b"\x80", None),
        (b"1\xff", None),
        (b"-\x80", None),
        (b"12\xc3", None),
        (b"\xed\xa0\x80", None),
        (b"0\xbf", None),
        (b"00\xbf", z),
        (b"1659578233\xbf", None),
        (b"\xbf1659578233", None),
        (b"-\xe2\x82", None),
        (b"\xf0\x9f\x98", None),
        (b"7\xbf", {"max": 5}),
    ]:
        read(w, "epoch-seconds", "", options, octets=octets)


# What the cases must hold: each class a predicate over the cases of the format.


def is_epoch(case: dict) -> bool:
    return case.get("format") == FORMAT


def opts(case: dict) -> dict:
    return case.get("options", {})


def at(case: dict) -> str | None:
    """The character a case is refused at, or ``""`` at the end, or None."""
    refused = case.get("refused", {})
    if "index" not in refused or "input" not in case:
        return None
    units = lc.code_points(case["input"])
    return chr(units[refused["index"]]) if refused["index"] < len(units) else ""


def plain(case: dict) -> bool:
    return "options" not in case


def refused_at(predicate: Callable[[str], bool], where: Callable[[int], bool]) -> Callable:
    def holds(case: dict) -> bool:
        c = at(case)
        return plain(case) and c is not None and predicate(c) and where(case["refused"]["index"])

    return holds


def constraint_is(name: str) -> Callable:
    return lambda case: case.get("refused", {}).get("constraint") == name


def accepted_as(text: str, options: dict | None) -> Callable:
    return lambda case: lc.as_text(case.get("input", "")) == text and opts(case) == (options or {})


def classes() -> list[tuple[str, Callable[[dict], bool]]]:
    out: list[tuple[str, Callable[[dict], bool]]] = []
    for text, options, expected in ISSUE:
        out.append(
            (
                f"the issue's {text!r} {options}",
                lambda c, t=text, o=options, e=expected: accepted_as(t, o)(c) and answer(c) == e,
            )
        )
    for i in range(12):
        out.append(
            (
                f"DIGIT at {i} with no option",
                lambda c, i=i: plain(c) and c.get("refused", {}).get("index") == i,
            )
        )
    faults = {
        "the end": lambda c: c == "",
        "a sign": lambda c: c in "+-" and c != "",
        "a point": lambda c: c == ".",
        "an exponent": lambda c: c in "eE" and c != "",
        "a space": lambda c: c in " \t\u00a0" and c != "",
        "a line's end": lambda c: c in "\n\r" and c != "",
        "a letter": lambda c: c.isascii() and c.isalpha() and c not in "eE",
        "a digit of another script": lambda c: c.isdigit() and not c.isascii() and ord(c) <= 0xFFFF,
        "a digit beyond U+FFFF": lambda c: c.isdigit() and ord(c) > 0xFFFF,
        "a character beyond U+FFFF": lambda c: ord(c[:1] or "0") > 0xFFFF and not c.isdigit(),
        "a lone surrogate": lambda c: c != "" and lc.is_surrogate(ord(c)),
        "a leading zero's next digit": lambda c: c.isascii() and c.isdigit(),
        "a control character": lambda c: c in "\u0000\ufeff" and c != "",
    }
    for name, predicate in faults.items():
        # A digit at 0 is never refused: a leading zero's next digit is at 1 or later.
        if name != "a leading zero's next digit":
            out.append((f"refused at {name}, first", refused_at(predicate, lambda i: i == 0)))
        out.append((f"refused at {name}, later", refused_at(predicate, lambda i: i > 0)))
    for text in ["0", "-0", "00", "-00", "007", "-007"]:
        for options in (None, {ZEROS: True}, {ZEROS: False}):
            out.append((f"{text!r} under {options}", accepted_as(text, options)))
    for n, verdict in [
        (LEAST, "accepted"),
        (LEAST - 1, "min"),
        (MOST, "accepted"),
        (MOST + 1, "max"),
    ]:
        out.append(
            (
                f"the default edge {n}",
                lambda c, n=n, v=verdict: (
                    accepted_as(str(n), None)(c) and (answer(c)[0] == v or answer(c)[1:] == (v,))
                ),
            )
        )
    for n, verdict in [
        (WIDEST, "accepted"),
        (-WIDEST, "accepted"),
        (WIDEST + 1, "max"),
        (-WIDEST - 1, "min"),
    ]:
        out.append(
            (
                f"{n} at the widest bounds",
                lambda c, n=n, v=verdict: (
                    accepted_as(str(n), WIDE)(c) and (answer(c)[0] == v or answer(c)[1:] == (v,))
                ),
            )
        )
    for name in BOUNDS:
        sign = 1 if "max" in name else -1
        out.append(
            (
                f"{name} past the widest makes no parser",
                lambda c, n=name, s=sign: (
                    "input" not in c and "value" not in c and opts(c) == {n: s * (WIDEST + 1)}
                ),
            )
        )
        out.append(
            (
                f"{name} alone, and a text refused for its form after its figure",
                lambda c, n=name: (
                    len(opts(c)) == 1
                    and n in opts(c)
                    and "input" in c
                    and lc.as_text(c["input"]) == f"{opts(c)[n]}x"
                ),
            )
        )
        out.append((f"{name} broken", constraint_is(name)))
        out.append(
            (
                f"{name} at the widest, accepted",
                lambda c, n=name, s=sign: (
                    opts(c) == {n: s * WIDEST}
                    and "accepted" in c
                    and abs(c["accepted"]["seconds"]) > MOST
                ),
            )
        )
    out += [
        (
            "a lower and an upper bound together, between them",
            lambda c: {"min", "max"} <= opts(c).keys() and "accepted" in c,
        ),
        (
            "bounds that admit nothing, refused",
            lambda c: "input" not in c and "value" not in c and opts(c).keys() & set(BOUNDS),
        ),
        (
            "bounds that build and admit no count",
            lambda c: opts(c) == {"exclusive_min": 5, "exclusive_max": 6},
        ),
        ("min_length broken", constraint_is("min_length")),
        (
            "max_length broken by default",
            lambda c: constraint_is("max_length")(c) and "max_length" not in opts(c),
        ),
        ("max_length 64 met", lambda c: length_of(c) == MAX_LENGTH and "accepted" in c),
        ("max_length 512 met", lambda c: length_of(c) == UPPER and "accepted" in c),
        (
            "max_length 512 passed",
            lambda c: length_of(c) == UPPER + 1 and constraint_is("max_length")(c),
        ),
        ("max_length 513 makes no parser", lambda c: opts(c) == {"max_length": UPPER + 1}),
        (
            "min_length 512 met and missed",
            lambda c: opts(c).get("min_length") == UPPER and constraint_is("min_length")(c),
        ),
        (
            "leading zeros making the length",
            lambda c: opts(c).get(ZEROS) and constraint_is("max_length")(c),
        ),
        (
            "a length of code points beyond U+FFFF met",
            lambda c: (
                "input" in c
                and any(ord(ch) > 0xFFFF for ch in lc.as_text(c["input"]))
                and length_of(c) == MAX_LENGTH
                and "reason" in c.get("refused", {})
            ),
        ),
        (
            "a length of lone surrogates passed",
            lambda c: isinstance(c.get("input"), list) and constraint_is("max_length")(c),
        ),
        ("octets counted for a length", lambda c: "octets" in c and constraint_is("max_length")(c)),
        (
            "a length before the form",
            lambda c: (
                constraint_is("max_length")(c) and answer(c, Readings(length="last"))[0] == "reason"
            ),
        ),
        (
            "a length before a bound",
            lambda c: (
                c.get("refused", {}).get("constraint") in LENGTHS
                and answer(c, Readings(length="last"))[1] in BOUNDS
            ),
        ),
        (
            "the form before a bound",
            lambda c: (
                "reason" in c.get("refused", {})
                and any(ch.isdigit() for ch in lc.as_text(c.get("input", ""))[:20])
                and len(lc.as_text(c.get("input", ""))) > 20
            ),
        ),
        (
            "past 64 bits, refused for max",
            lambda c: (
                plain(c)
                and len(lc.as_text(c.get("input", "")).lstrip("-0")) >= 20
                and constraint_is("max")(c)
            ),
        ),
        (
            "past 64 bits, refused for min",
            lambda c: (
                plain(c)
                and len(lc.as_text(c.get("input", "")).lstrip("-0")) >= 20
                and constraint_is("min")(c)
            ),
        ),
        (
            "past 64 bits with leading zeros",
            lambda c: (
                lc.as_text(c.get("input", "")).lstrip("-").startswith("000")
                and len(lc.as_text(c.get("input", "")).lstrip("-0")) >= 20
                and "constraint" in c.get("refused", {})
            ),
        ),
        (
            "a count 2^64 wraps into the range",
            lambda c: plain(c) and lc.as_text(c.get("input", "")) == str(2**64 + 1659578233),
        ),
        (
            "a count 2^64 wraps into the range, at the widest bounds",
            lambda c: opts(c) == WIDE and lc.as_text(c.get("input", "")) == str(2**64 + 1659578233),
        ),
        ("the widest with no option, past the default range", accepted_as(str(WIDEST), None)),
        ("the default range's edges, one inside", accepted_as(str(LEAST + 1), None)),
        (
            "min_length 64 met and missed",
            lambda c: opts(c).get("min_length") == MAX_LENGTH and constraint_is("min_length")(c),
        ),
        (
            "max_length set lower, passed by one",
            lambda c: opts(c).get("max_length") == 13 and length_of(c) == 14,
        ),
        (
            "a length and a bound set, the length broken first",
            lambda c: (
                c.get("refused", {}).get("constraint") in LENGTHS
                and opts(c).keys() & set(BOUNDS)
                and answer(c, Readings(length="last"))[1] in BOUNDS
            ),
        ),
        (
            "a length and a bound set, the length met and the bound broken",
            lambda c: (
                opts(c).keys() & set(LENGTHS) and c.get("refused", {}).get("constraint") in BOUNDS
            ),
        ),
        (
            "a bound at the other side's default, which admits that count alone",
            lambda c: opts(c) == {"min": MOST} and "accepted" in c,
        ),
        (
            "a count led by zeros at an exclusive bound",
            lambda c: (
                opts(c).get(ZEROS)
                and c.get("refused", {}).get("constraint", "").startswith("exclusive")
            ),
        ),
        (
            "a bound set, and a text that ends where a digit is wanted",
            lambda c: opts(c).keys() & set(BOUNDS) and at(c) == "" and "options" in c,
        ),
        (
            "the second before a leap second",
            lambda c: c.get("accepted", {}).get("date_time") == "2016-12-31T23:59:59Z",
        ),
        (
            "the second after it",
            lambda c: c.get("accepted", {}).get("date_time") == "2017-01-01T00:00:00Z",
        ),
        (
            "a date-time of year 0000",
            lambda c: c.get("accepted", {}).get("date_time", "").startswith("0000-"),
        ),
        ("a value written", lambda c: "value" in c and "written" in c),
        (
            "a negative value written",
            lambda c: "value" in c and c.get("written", "").startswith("-"),
        ),
        (
            "a count of 64 characters, accepted by the default lengths",
            lambda c: (
                length_of(c) == MAX_LENGTH
                and "accepted" in c
                and not {"min_length", "max_length"} & opts(c).keys()
            ),
        ),
        (
            "a negative count of 64 characters, accepted by the default lengths",
            lambda c: (
                length_of(c) == MAX_LENGTH
                and c.get("accepted", {}).get("seconds", 0) < 0
                and not {"min_length", "max_length"} & opts(c).keys()
            ),
        ),
        (
            "a value with a fraction, refused",
            lambda c: "value" in c and c["value"]["seconds"] >= 0 and "refused" in c,
        ),
        (
            "a negative value with a fraction, refused",
            lambda c: "value" in c and c["value"]["seconds"] < 0 and "refused" in c,
        ),
        ("octets refused at 0", lambda c: "octets" in c and c.get("refused", {}).get("index") == 0),
        (
            "octets refused later",
            lambda c: "octets" in c and c.get("refused", {}).get("index", 0) > 0,
        ),
        (
            "octets under an option",
            lambda c: "octets" in c and "options" in c and "reason" in c.get("refused", {}),
        ),
        ("allow_leading_zeros false", lambda c: opts(c).get(ZEROS) is False),
    ]
    return out


def stated(case: dict) -> tuple:
    """What a case states, in the shape ``answer`` gives."""
    refused = case.get("refused", {})
    if refused == {"options": True}:
        return ("options",)
    if "value" in case:
        return ("refused", refused["reason"]) if refused else ("written", case["written"])
    if "constraint" in refused:
        return ("constraint", refused["constraint"])
    if "reason" in refused:
        return ("reason", refused["reason"], refused["index"])
    if case["accepted"]["text"] != case["written"]:
        return ("written differs",)
    return ("accepted", case["accepted"]["seconds"], case["accepted"]["text"])


def coverage(all_cases: list[dict]) -> None:
    """Stops the writer where a class of case is missing."""
    mine = [c for c in all_cases if is_epoch(c)]
    for c in mine:
        if stated(c) != answer(c):
            raise SystemExit(f"{c['id']}: states {stated(c)}, where the scan answers {answer(c)}")
    for name, holds in classes():
        if not any(holds(c) for c in mine):
            raise SystemExit(f"{FORMAT}: no case of the class {name}")
    for name, ids in choices(all_cases).items():
        if not ids:
            raise SystemExit(f"{FORMAT}: no case rests on the choice {name!r}")


# The choices awaiting a ruling: each row's first cell, and the reading that would move its cases.

CHOICES = [
    (
        "The text answer of a count is its canonical text, the text the writer writes,"
        " and not the text as read",
        Readings(text_as_read=True),
    ),
    (
        "A bound a caller sets, `min` or `exclusive_min`, `max` or `exclusive_max`,"
        " replaces the default of its side",
        Readings(default_until_named=True),
    ),
    (
        "A bound a caller sets is held to the other side's default when the parser is made,"
        " as `min_length` is to the default `max_length`",
        Readings(defaults_unjudged=True),
    ),
    (
        "A count in the years 0000 to 9999 converts to a date-time of the unknown offset",
        None,
    ),
]


def choices(all_cases: list[dict]) -> dict[str, list[str]]:
    """Each choice's first cell, and the ids of the cases whose answer rests on it."""
    mine = [c for c in all_cases if is_epoch(c)]
    for c in mine:
        if answer(c) == ("options",) and c.get("refused") != {"options": True}:
            raise SystemExit(f"{c['id']}: not as the scan answers it")
    out: dict[str, list[str]] = {}
    for name, readings in CHOICES:
        if readings is not None:
            ids = [c["id"] for c in mine if answer(c, readings) != answer(c)]
        else:
            ids = [c["id"] for c in mine if "date_time" in c.get("accepted", {})]
        out[name] = ids
    return out
