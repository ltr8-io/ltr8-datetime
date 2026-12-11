# The conformance suite

This directory is the conformance suite of ltr8-datetime: cases of texts, octets, values and
answers, in JSON, that every port must answer as stated. Each port has one test, its reader, that
reads every file here and checks every case against the library. This README is everything a
reader's author needs. Its first sections are the contract every ltr8 hub's suite shares, held
byte for byte with ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats,
options, values, reasons and families.

A port reads the suite at a hub commit it pins. Until the library moves to its ports, the TSON
implementations, which build it first, read this directory from a sibling checkout.

<!-- common: begin -->
## Discovery

The suite is every regular file in this directory whose name ends in `.json`, matched
case-sensitively, and nothing in its subdirectories. There is no manifest and no order: a reader
lists the directory, reads each such file, and runs every case in it. A file of another name, this
README among them, is no part of the suite. Each of these is a fault: an entry whose name ends in
`.json` that is not a regular file, a directory or a symbolic link among them; a suite of no file;
a suite whose files hold no case.

## A file

A file is ASCII alone: every byte is a printable ASCII character (0x20 to 0x7E) or a line feed
(0x0A), and there is no byte order mark. It is strict JSON (RFC 8259): no object holds a key
twice, no number is `NaN` or `Infinity`, and nothing follows the object but its final line feed.
`null` appears nowhere.

A file is one JSON object with exactly these keys:

- `family`: a string equal to the file's name without `.json`.
- `about`: a string, one sentence ending in `.`, saying what the family aims at.
- `cases`: an array of cases, possibly empty.

The layout of a file is fixed, so that a port's test may read a file, write it back as text of its
own, and compare the two. A file is these lines, each ended by a line feed:

- `{"family": F, "about": A, "cases": [`, where `F` and `A` are the two strings;
- each case, one a line, each line but the last ended by `,` before its line feed;
- `]}`.

Within a line, `, ` separates the members of an object or an array, `: ` follows a key, and there
is no other space outside a string. The keys of a case, and of a refusal, are in the order this
README lists them; the keys of every other object, `options` and each object within a value, are
in ascending order of their names, compared as ASCII. A number is an integer, written in decimal
digits with `-` before a negative one, no leading zero, no fraction and no exponent, and its
magnitude is at most 9007199254740991 (2^53 - 1): a quantity that can be larger is a string, in the
form the hub's README states. In a string, `"` and `\` are written `\"` and `\\`; backspace, form
feed, line feed, carriage return and tab `\b`, `\f`, `\n`, `\r` and `\t`; every other character
below U+0020 or above U+007E `\uXXXX`, in four lower-case hexadecimal digits, a supplementary
character as the two escapes of its UTF-16 surrogate pair; every other character, `/` among them,
as itself. This is what Python's `json.dumps` writes with `ensure_ascii=True` and its default
separators. A reader's JSON parser decodes every escape alike, and judging a case needs none of
this layout.

## A case

A case is a JSON object with these keys, in this order:

- `id`: a string `FAMILY.NAME`, where `FAMILY` is its file's family and `NAME` matches
  `[a-z0-9-]+(\.[a-z0-9-]+)*`. An id is unique in the whole suite and never reused for another
  case. A reader reports a failure by it.
- `format`: a string, the question asked: one of the formats this README's table lists. A format
  reads a text to a value, writes a value as text, or both.
- `options`: absent, or an object of the options the question is asked under, each named and
  valued as this README's table of options says for the format. Absent, the question is asked of
  the port's parser with no option set; an option the object does not name is unset.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly when this README says the format writes;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, one of the format's reasons in this README, and `index`, an integer of
    zero or more. With `input` or `octets`, the port refuses the text with its syntax refusal, of
    that reason, at that index, and `index` is absent exactly where this README says the reason
    names no position. With `value`, the port's writer refuses the value with its refusal of that
    reason, and `index` is absent: a value has no position.
  - `constraint`, a string, the name of the option the value read breaks, as `options` names it,
    or of a rule this README lists for the format: one its parser holds every value to, which no
    option sets. The text is of the format, and the port refuses its value with its constraint
    refusal, naming that option or rule.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that asks only
  whether a text is of it reads no value, and its `accepted` is `true`.
- `written`: a text value, the text the format writes for the value: the value read, for a case
  with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points, written in one of two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault, and so is a string that holds a lone surrogate. A port whose string type cannot hold a
lone surrogate skips each case whose input or written text is an array, and reports how many it
skipped. No other case may be skipped.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees.

## Judging a case

A reader builds the port's parser for the format with the case's options, or takes the one with no
option set, and asks the question through every entry point the port gives the format: the read
that refuses by raising, each read that answers without raising (an optional, a boolean), and a
read of a range of a larger text where the port has one, the index then counted from the start of
the larger text. It holds each to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states
  none. Every other entry point refuses. A port that gives the format no raising read, only a
  boolean or an optional, is held to the verdict alone: the reason, which this README then names
  itself, and the index are checked only where this README says how the port answers them.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming
  the case's option or rule. Every other entry point refuses.
- **Refused, the options.** Building the parser with the case's options is refused.
- **Accepted.** Every entry point accepts, and the value read equals `accepted` as this README says
  for the format. Where the case holds `written`, the port's writer for the format, given the value
  read, writes exactly that text.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it:
  the text is exactly `written`, or the writer refuses with the reason `refused` names.

Raising anything else, a refusal of another type or reason, or any abnormal end, fails the case.
A case passes when all of this holds. Where this README allows a port another answer, a rule that
names the port's entry in the hub's `docs/differences.md` and allows that and nothing wider, a
reader holds the port to the rule.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Every other family's answers are the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped by the rule for lone surrogates, each fault with its file, and, for each case that failed,
its id and what differed: the expected and the actual verdict, reason, index, constraint, value or
text, and the entry point that answered so. It passes only when no case failed and the suite held
no fault.
<!-- common: end -->

## The formats

Five formats, each of which reads a text and writes a value.

| Format | Reads | Standard | `accepted` holds |
|---|---|---|---|
| `date` | `YYYY-MM-DD` | RFC 3339 section 5.6 `full-date` | `year`, `month`, `day` |
| `time` | `HH:MM:SS`, a fraction, an offset | section 5.6 `full-time` | `hour`, `minute`, `second`, `nano`, `offset_seconds`, `unknown_offset` |
| `date-time` | a date, `T` or `t`, a time | section 5.6 `date-time` | the fields of both |
| `duration` | `-`?`P`, a week alone, or a day and a time part | XML Schema 1.1 Part 2 section 3.4.27 `dayTimeDuration`, RFC 3339 Appendix A `dur-week` | `seconds`, `nano` |
| `period` | `-`?`P`, years and months | XML Schema 1.1 Part 2 section 3.4.26 `yearMonthDuration` | `months` |

A case reading a text holds `input` or `octets`, and every accepted case holds `written`.

- **A value read** is the fields the library's value function receives, each an integer but
  `unknown_offset`, a boolean. `nano` is the fraction in nanoseconds, its digits padded to nine.
  `offset_seconds` is the offset as written, east positive, to `±23:59`: `Z`, `z` and `+00:00` are
  `0`, and `-00:00`, RFC 3339 section 4.3's unknown local offset, is `0` with `unknown_offset` true,
  which is false for every other offset. A port whose own value cannot hold an offset past
  `±18:00` (Java's `ZoneOffset`) reads it as the same instant at UTC; the fields are still as
  written. A duration is a signed count of seconds and a `nano` from 0 to 999999999 added to it, as
  a floor division gives them: `-PT1.5S` is `seconds` -2 and `nano` 500000000. A period is a signed
  count of months, a year twelve.
- **A text** is ASCII digits and the format's letters and separators: a character beyond ASCII,
  a full-width digit among them, is refused where it stands. `T`, `t`, `Z` and `z` are read in
  either case, as RFC 3339 section 5.6's note allows; a duration's and a period's letters are upper
  case only.
- **Octets** are read where a text's UTF-8 is. `octets` cases are octets that are no UTF-8, refused
  at the first octet out of place, the index counting octets; an octet beyond ASCII is out of place
  wherever it stands.
- **`written`** is what the library writes from the fields read: the date and time fields in two
  digits, the year in four, a fraction in the fewest digits that state it and none for zero, `Z`
  for a known zero offset and `-00:00` for the unknown one; a duration in hours, minutes and
  seconds, hours carrying every day and week (`P3W` is `PT504H`), zero components left out, zero
  `PT0S`; a period in years and months, years carrying every twelve months, zero `P0M`. No standard
  fixes one text of a value; this is the library's, and the `choice-writing` family states it.

A case holding a `value` asks the format's writer to write it: the reader makes its host's value
from the fields and writes it as text. A value has the fields of a value read, and may hold what
no read gives, where a host's value is wider than the form: a date's `year` of any sign, a time's
`offset_seconds` with seconds, a duration past 2^63 - 1 nanoseconds, a period's `months` outside
an `int`. `unknown_offset` is false in every value written, and `offset_seconds` within `±18:00`.
Each answers `written`, or a writer's refusal with a reason and, as for every value, no index:

| Reason | Of | What is wrong |
|---|---|---|
| `YEAR` | `date`, `date-time` | a year outside `0000` to `9999`, which the form cannot write |
| `OFFSET_SECONDS` | `time`, `date-time` | an offset of whole minutes and some seconds, which the form cannot write; judged after `YEAR` |
| `MAGNITUDE` | `duration` | a magnitude past 2^63 - 1 nanoseconds, which no duration read has |
| `MONTHS_RANGE` | `period` | a number of months outside an `int`, which no period read has |

## The reasons a text is refused for

Each names an index, of the code point (of the octet, for `octets`) it was found at.

**A date, a time and a date-time.** The form is judged from the left first: a date is `dddd-dd-dd`,
a time `dd:dd:dd`, then `.` and one or more digits if a `.` follows, then `Z`, `z`, or `+` or `-` and
`dd:dd`; a date-time is a date, `T` or `t`, and a time. Then the fraction's length, then each field
from the left: month, day (the proleptic Gregorian calendar's, year 0000 a leap year), hour,
minute, second, offset hour, offset minute.

| Reason | What is wrong | `index` |
|---|---|---|
| `DIGIT` | no digit where one belongs, a fraction's first digit among them | that character |
| `SEPARATOR` | not the `-`, `:` or `T` the form has there | that character |
| `OFFSET` | after the seconds or the fraction, neither `.`, `Z`, `z`, `+` nor `-` | that character |
| `END` | the text ends where the form goes on | the text's length |
| `TRAILING` | a character after the form is complete | that character |
| `FRACTION_LENGTH` | ten fraction digits or more | the tenth digit |
| `MONTH` | a month outside `01` to `12` | its first digit |
| `DAY` | a day outside `01` to the month's length | its first digit |
| `HOUR` | an hour past `23` | its first digit |
| `MINUTE` | a minute past `59` | its first digit |
| `SECOND` | a second past `60` | its first digit |
| `LEAP_SECOND` | second `60` | its first digit |
| `OFFSET_HOUR` | an offset hour past `23` | its first digit |
| `OFFSET_MINUTE` | an offset minute past `59` | its first digit |

**A duration** is judged from the left for its form, then for its fraction's length, then for its
magnitude: an optional `-`, `P`, then digits and `W` standing alone, or digits and `D`, or neither;
then, if anything follows, `T` and one or more of digits and `H`, `M`, `S` in that order, the
seconds alone with `.` and digits; nothing after `S`. **A period**: an optional `-`, `P`, then
digits and `Y`, digits and `M`, or both in that order, and nothing after `M`.

| Reason | What is wrong | `index` |
|---|---|---|
| `DIGIT` | no digit where one belongs: after `P` with no component, after `T`, after a component of the time part, after `.` | that character |
| `DESIGNATOR` | a character where a designator or the `P` belongs, a lower-case one among them; in a duration, after a day, anything but `T` | that character |
| `COMPONENT` | a component the format does not hold: `Y` or `M` before a duration's `T`; `W`, `D` or `T` in a period | that character |
| `ORDER` | a designator out of order or repeated | that designator |
| `END` | the text ends where the form goes on | the text's length |
| `TRAILING` | a character after `W`, a duration's `S` or a period's `M` | that character |
| `EMPTY` | no component: `P`, `-P`, `PT` | the text's length |
| `FRACTION_LENGTH` | ten fraction digits or more | the tenth digit |
| `MAGNITUDE` | a duration past 2^63 - 1 nanoseconds either side of zero | the first digit of the component that carries the sum past it |
| `MONTHS_RANGE` | a period past `2147483647` months, or `-2147483648` | the first digit of the component that carries the sum past it |

## The options

A parser of each read format takes options, each unset until given. A bound is a text of the
format; the others are integers or texts of the format as the table says. A text refused for its
form is refused for that first, and an accepted value is judged against each option in the
table's order, the first it breaks named as the constraint.

| Option | Of | Admits |
|---|---|---|
| `fraction_digits` | `time`, `date-time`, `duration` | a fraction that is a whole number of 10^-n seconds, n from 0 to 9 |
| `min` | all five | the bound and after |
| `exclusive_min` | all five | after the bound |
| `max` | all five | the bound and before |
| `exclusive_max` | all five | before the bound |
| `multiple_of` | `duration`, `period` | a magnitude that is a whole multiple of it |

Before and after are the time line's order: a time by its time of day at UTC, the offset as written
taken from it, modulo a day; a date-time by its instant; a duration by its signed length; a period by
its signed months. A parser is not built, and the case is `{"options": true}`, where `min` and
`exclusive_min` are both set, or `max` and `exclusive_max`; where the lower bound is after the upper,
or at it where either is exclusive; where `fraction_digits` is outside 0 to 9; where `multiple_of`
is zero or negative. Options are the library's own surface, which no standard speaks of; their
answers are this README's.

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`choice-duration-forms`](choice-duration-forms.json) | 16 | Duration forms where RFC 3339 and XML Schema differ from each other or from the library | the library's `Durations` Javadoc and README |
| [`choice-fraction-length`](choice-fraction-length.json) | 22 | Fractions of ten digits or more, refused | the module README |
| [`choice-leap-second`](choice-leap-second.json) | 11 | Second 60, refused | the module README and the owner's ruling |
| [`choice-span-range`](choice-span-range.json) | 20 | A duration past 2^63 - 1 ns and a period past an `int` of months, refused | the `Durations` and `Periods` Javadoc and README |
| [`choice-writing`](choice-writing.json) | 54 | Values written as text, and the values the form cannot write | the module README's table of `text` |
| [`date-fields`](date-fields.json) | 428 | Every month 00 to 13 and the days about each month's end, leap and common years, centuries, years 0000 to 9999 | RFC 3339 sections 5.6 and 5.7 |
| [`date-grammar`](date-grammar.json) | 122 | Each character of a date put to another, the date cut and continued | section 5.6 |
| [`date-time-grammar`](date-time-grammar.json) | 192 | Each character of a date-time put to another, its separator, its parts | section 5.6 and its note |
| [`duration-grammar`](duration-grammar.json) | 375 | Each character of a duration put to another, cut and continued | XML Schema sections 3.3.6.2 and 3.4.27, RFC 3339 Appendix A |
| [`duration-values`](duration-values.json) | 43 | Durations of each component and their sums, to the magnitude's edge | the same |
| [`first-fault`](first-fault.json) | 35 | Texts with two faults, refused for the one judged first | this README's order |
| [`fractions`](fractions.json) | 108 | Fractions of one to nine digits | section 5.6 |
| [`module-tables`](module-tables.json) | 98 | The refusals the Java module's `ReasonTest` and `SpanReasonTest` state | as each case's format |
| [`octets`](octets.json) | 48 | Octets that are no UTF-8, in each place of each format | this README |
| [`offsets`](offsets.json) | 72 | `Z`, `z`, `-00:00`, and offsets to `±23:59`, past `±18:00` among them | sections 4.3 and 5.6 |
| [`options`](options.json) | 513 | Each option at its bound and either side, together, after a syntax refusal, and refused | this README |
| [`period-grammar`](period-grammar.json) | 158 | Each character of a period put to another, cut and continued | XML Schema section 3.4.26 |
| [`period-values`](period-values.json) | 22 | Periods of years, months and both, to an `int`'s edge | the same |
| [`rfc-examples`](rfc-examples.json) | 9 | RFC 3339 section 5.8's examples the library reads, whole and in parts | section 5.8 |
| [`sampled`](sampled.json) | 399 | Valid texts with one to three characters changed, removed or added, seeded | as each case's format |
| [`time-fields`](time-fields.json) | 99 | Each field of a time and its offset at the edges of its range and past them | section 5.6 |
| [`time-grammar`](time-grammar.json) | 461 | Each character of a time put to another, the time cut and continued | section 5.6 |
| Total | 3,305 | | |

Every verdict and every value read is computed twice: by `../tools/write_cases.py`'s own scan,
written from this README, and by regular expressions written from RFC 3339 section 5.6's ABNF and
Appendix A's `dur-week`, and from XML Schema 1.1 Part 2 section 3.3.6.2's duration expression cut
as sections 3.4.26 and 3.4.27 cut it, with Python's `calendar` for a month's length and `fractions`
for a span's exact value, which share nothing with it. Where the two differ, the case is in the
`choice-` family of that difference, wherever it was drawn, and its answer is the library's; any
other difference stops the writer. The reason and the index are the scan's, by the rules above; no
standard names either.

## The library's choices

Each `choice-` family holds the cases whose answers rest on a choice of the library's, which a
port makes as the document named makes it.

- **`choice-leap-second`**: second `60`, which RFC 3339 sections 5.6 and 5.7 admit, is refused for
  `LEAP_SECOND`, as the module README states and its owner has ruled: `java.time` has no 61st second.
- **`choice-fraction-length`**: a fraction of ten digits or more, which RFC 3339 and XML Schema
  admit, is refused for `FRACTION_LENGTH` whatever its digits, not rounded (the module README).
- **`choice-duration-forms`**: the library's duration (the `Durations` Javadoc) is wider than RFC
  3339's `duration` by the sign, the fraction, an omitted middle component (`PT1H1S`) and a bare `T`
  (`P1DT`), and wider than `dayTimeDuration` by the week and `P1DT`. A week stands alone, as in RFC
  3339. Seconds of `PT.5S` and `PT1.S` are refused, as section 3.3.6.2's expression refuses them,
  though its production `duSecondFrag`, through decimal's `unsignedDecimalPtNumeral`, admits them.
- **`choice-span-range`**: a duration past 2^63 - 1 nanoseconds and a period past an `int` of months
  are refused for `MAGNITUDE` and `MONTHS_RANGE` (the `Durations` and `Periods` Javadoc).
- **`choice-writing`**: the text written of a value, as the module README's table of `text` says,
  and the values it refuses to write.

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules, each stating the suite's answer and, in `dispute`, the other; `write_cases.py`'s
`DISPUTES` table moves a case there. There are none, and so no directory: the Java module answers
every case as stated.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families and the disputed cases
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, this table, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` is ltr8-io-standards' shared code, copied byte for byte; it is changed there and
synced. A new case goes at the end of its group in `write_cases.py`, so that no id moves; a new
family is a new file here, written by the tool, with its row in the table above.
