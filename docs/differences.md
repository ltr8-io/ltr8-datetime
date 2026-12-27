# Where the ports differ on purpose

A difference between two ports is a defect in one of them unless it is listed here. An entry says
what differs, why, and whether it changes an answer: one that does has a rule in the conformance
suite, named in the entry, so that the suite expects it and nothing else.

## Capability declarations

A port declares each capability of the suite that it lacks, and its reader skips exactly the cases
those mark ([`conformance/cases/README.md`](../conformance/cases/README.md), The capabilities).

- **Java** declares none. It reads octets and a lone surrogate, and its values hold every value the
  writer refuses: a `LocalDate` holds a year of any sign, a `Duration` more than 2^63 - 1
  nanoseconds, and a `Period` more than 32 bits of months, as years and months.
- **TypeScript** declares none. It reads octets, given as a `Uint8Array`, and a lone surrogate, and
  its values hold a year of any sign, a duration as a `bigint` of nanoseconds, and a period's months
  as a number past 32 bits.
- **Go** declares three.
  - `lone_surrogates`: its text is a `string` of bytes, which holds none. It reads octets.
  - `MAGNITUDE`: a `time.Duration` is a signed 64-bit count of nanoseconds. Three of the four values
    the capability marks are past what one holds: 2^63, and 10^21 either side of zero. The fourth,
    -2^63, a `time.Duration` holds, and the port's own test asks that `DurationText` refuses it.
  - `MONTHS_RANGE`: a `Period` is a signed 32-bit count of months, which is the range.

  It declares no `YEAR`: a `Date` and a `time.Time` hold a year outside 0000 to 9999, and the port
  asks the eight cases of one. Its reads refuse a text past either range, for `MAGNITUDE` and
  `MONTHS_RANGE`.

- **Rust** declares four.
  - `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one. It reads octets.
  - `YEAR`: a `Date` is made by a read or by `Date::new`, whose year is a `u16` and is refused past
    9999, so none holds a year that the form cannot write.
  - `MAGNITUDE`: a `Duration` is a signed 64-bit count of nanoseconds, and its making refuses -2^63,
    the one count past the range.
  - `MONTHS_RANGE`: a `Period` is a signed 32-bit count of months, which is the range.

- **Python** declares four.
  - `octets`: its text is a `str`, and a `bytes` is a `TypeError`. It reads a lone surrogate, which
    a `str` holds.
  - `YEAR`: a `Date` is made by a read or by `Date(year, month, day)`, which refuses a year past
    9999 or below 0 with a `ValueError`, so none holds a year that the form cannot write.
  - `MAGNITUDE`: a `Duration` holds up to 2^63 - 1 nanoseconds either side of zero, and its making
    refuses -2^63, the one count past the range.
  - `MONTHS_RANGE`: a `Period` is a signed 32-bit count of months, which is the range.

  The three of the writer skip the cases that state a value past the range, to be written, and the
  cases that read a text past it are asked. The port skips 502 cases of the suite at its pin: 488 of
  `octets`, 8 of `YEAR`, 4 of `MAGNITUDE` and 2 of `MONTHS_RANGE`.

The writers of the Rust and of the Python refuse nothing, therefore. The last two of each are
limits of its read: the Rust's `Limit::Magnitude` and `Limit::MonthsRange`, and the Python's
`MAGNITUDE` and `MONTHS_RANGE`, refuse a text past the range, as limits and not as reasons.

Each list above is of the port at the commit of the suite it pins. The format `epoch-seconds`, of
ltr8-datetime#58, is on the Java's `main`, not released, and in no other port. The Java's `main`
pins this repository's `a3c5548`, which holds the format's cases, has the format and its option
`max_digits`, and declares neither `epoch_seconds` nor `max_digits`, nor `FRACTION`, since an
`Instant` holds a fraction. A port that reads the suite at a commit holding its cases, and has not
the format, declares that it lacks `epoch_seconds`, the hub's own capability, and skips the 1,451
cases it marks: those of that format, and none of another, so nothing changes for the five formats
it has. A port that has the format and not its option `max_digits` declares that it lacks
`max_digits`, the hub's own too, and skips the 360 cases whose options hold it. A port that has the
format declares `FRACTION` where its value to be written holds no fraction of a second: the Python
and the Rust, as proposed (`docs/surface.md`, A count of seconds).

Every pin above holds the suite at version 2 of the case format, and no port's reader reads
version 3 yet. Version 3 marks three capabilities more. A port whose write takes no options
declares `write_options`, and skips the `value` cases that hold an option other than `z_reading`. A
port whose write's refusal carries no reason or constraint as data declares `write_reasons`, and
one whose refusal for a length carries no count declares `count`; these two skip no case. At
version 3 the counts above are these: `YEAR` marks 11 cases, `MAGNITUDE` 5, `MONTHS_RANGE` 3,
`FRACTION` 17, `epoch_seconds` 1,481 and `max_digits` 368 (the README, The capabilities). A port
that moves its pin to version 3 states its declarations here.

## Ones that change an answer

### An offset past ±18:00

The Java port's `OffsetTime` and `OffsetDateTime` hold an offset to `±18:00` alone, where RFC 3339
writes one to `±23:59`. It reads a time or a date-time with an offset past `±18:00` as the same
instant at UTC: `10:00:00+19:00` is `15:00Z`. The fields as written are still what its value
functions receive and what it writes from fields, so every case's `accepted` and `written` hold;
the value its `parse` answers is the one that differs. The rule is in
[`conformance/cases/README.md`](../conformance/cases/README.md), The formats, *An offset past
`±18:00`*, and allows this and nothing wider.

### The Java's plain writes of a count

A write of no option writes as the format of no option: a count past the default range,
-62,167,219,200 to 253,402,300,799, is refused for `min` or `max`, as
`epoch-seconds-writing.written.9` to `.14`, `.17` and `.18` state (the README, A count of seconds).
The Java's `main` at `683fc18`, not released, does not follow it yet for its plain functions:
`EpochSeconds.text(long)`, `EpochSeconds.text(Instant)` and `EpochSeconds.writeText` write every
`long`, where `EpochSecondsFormat`'s writes of no option refuse those counts. It changes the answer
of those eight cases through those three functions, and of no other case. No rule of the suite
expects it, and no capability skips it: it is listed here until the Java's plain writes follow the
format of no option, which the Java's writer does next.

## Ones that change no answer

### The types of a count of seconds

Proposed, awaiting the owner, and on no port's `main`, but the Java's, which are on its `main`, not
released. Each answer of a count of seconds is the host's type where it has one (`docs/surface.md`,
A count of seconds): the count is a `long`, a `number`, an `int`, an `int64` and an `i64`, and the
text a `String`, a `string`, a `str`, a `string`, and in the Rust a `Display` of 16 bytes on the
stack, since the crate allocates nothing. A TypeScript `number` holds every count a parser admits,
since the widest, ±999,999,999,999,999, is below 2^53. The instant is the Java's `Instant`, the
TypeScript's `EpochInstant`, the Python's `EpochInstant`, the Go's `time.Time` in `UnknownOffset()`,
and none in the Rust. The TypeScript's and the Python's are their own, since a `Date` and a
`Temporal.Instant` hold ±8.64 × 10^12 seconds and a `datetime` begins at year 1, after the default
range begins. Each holds every count a parser admits. The cases state the count and the text, and
hold an instant by its seconds, so the types change no answer.

### An offset with seconds

The Java port's writer refuses a time or a date-time whose offset is whole minutes and some seconds
(`OFFSET_SECONDS`), which its `ZoneOffset` can hold and RFC 3339's form cannot write. A port whose
offset is minutes, as RFC 3339's is, has no such value. A port whose value holds one refuses it for
that reason too, and a port whose value holds an offset of 24 hours or more refuses that for
`OFFSET_RANGE`. The Go is such a port: a `time.Time` holds either, and `DateTimeText` refuses it
with `OFFSET_SECONDS` or `OFFSET_RANGE`. No case states either: a value of the suite holds its
offset in whole minutes, to `±18:00`, so neither is a row of the README's The writer's reasons.

### A period with days

The Java port's period is the JDK's `Period`, which holds years, months and days. Its writer
refuses one with days for `DAYS`, since a period of this library is a number of months alone and
its form has no day. Every other port's period is a count of months, which holds no day, and has no
such value. No case states it: a period of the suite is its `months` alone, so `DAYS` is no row of
the README's The writer's reasons.

### What a text is, and an index

The Java and the TypeScript read a text, whose index counts UTF-16 units, and octets, whose index
counts octets. The Go and the Rust have one read of a text and of octets, and count bytes. The
Python reads a `str` and no octets, and counts code points, where a lone surrogate is one. Every
text read is ASCII, and the first character beyond it is refused where it stands, so the index is
one number in all of them. The Java takes a part of a larger text as `from` and `to`, and the Python
as `pos` and `endpos`, as `re` does: an index counts from the start of the whole text. The Go and
the Rust take a slice, whose start an index counts from. The TypeScript has no read of a part.

### The order of a time and of a date-time

`==` compares the fields, the offset among them, and the order compares a time of day at UTC or an
instant. Two that are level need not be equal: `10:00:00Z` and `11:00:00+01:00` are so, and `Z` and
`+00:00` under the default reading of `Z` (`Z` and `-00:00` under `rfc3339`). In the Rust a type
that is `Ord` promises that level is equal, so `OffsetTime` and `OffsetDateTime` are not `Ord`, and
`cmp_utc` and `cmp_instant` are the orders. The Go's `OffsetTime.Compare` is the order of a time,
and a date-time is a `time.Time`, whose `Compare` and `Equal` are of the instant and whose `==`
compares the pointer of its location as well. The TypeScript has `compareTimes` and
`compareDateTimes`, and so has the Python as `compare_times` and `compare_date_times`: its
`OffsetTime` and `OffsetDateTime` have no `<`, which is a `TypeError`, and its `Date`, `Duration`
and `Period` have one that agrees with `==`. The Java has the JDK's types, whose `compareTo` is the
JDK's own order and not the contract's: the bounds of a parser keep the contract's.

### The mark of the unknown offset

This entry describes each port as it follows ltr8-datetime#24.

The reading of `Z` is an option, `z_reading`, whose default is RFC 9557's: `Z`, `z` and `-00:00`
are the unknown offset and `+00:00` a known 0 (`docs/surface.md`, An offset of zero). The family
chooses the interpretation and every port follows it. Each host chooses whether its type can hold
all of it, and a port that keeps its host's type loses what the type cannot hold.

The TypeScript's, the Python's and the Rust's values hold the mark, and write by it. The Python's
`to_time()` and `to_datetime()` answer UTC for a known 0 and for the unknown offset alike, and the
mark is lost.

The Go's `OffsetTime` holds it. Its date-time holds it as the location `UnknownOffset()`, which
`DateTimeText` writes `Z` under the default and `-00:00` under `rfc3339`. Under the default `Z` is
read as `UnknownOffset()` and not as `time.UTC`, and `+00:00` is read as `time.UTC`. A
caller who tests `t.Location() == time.UTC` after a read of `Z` finds it false, and a `time.Time`
in `time.UTC` that a caller made names an offset, is a known 0, and is written `+00:00`. A
`time.Time` loses the location by `UTC`, `Local` and `In`, and by a trip through JSON,
`MarshalBinary` or `gob`: `UTC()` of an unknown offset is a known 0, written `+00:00`.

The Java's values are the JDK's, which hold no mark. A JDK `OffsetDateTime` or `OffsetTime` at
offset 0 is one value for `Z`, `z`, `+00:00` and `-00:00`, so its writer cannot tell a known 0 from
the unknown offset, and the library decides neither. `Times.text` and `DateTimes.text` are the plain
writers, and write under `rfc9557`, as every port's plain `str`, `Display` and `String()` do. They
take the caller's choice of the two as a required argument, with no default, and write the text of
that choice (`docs/surface.md`, An offset of zero). A `Z` read by `parse` and written back by `text`
is therefore as the caller chose, and the mark the text held is not kept by the value. The instant,
every order and every bound are unchanged. A caller who needs the mark gives the parser a value
function, which is told it exactly (`unknownOffset` is true where the reading makes the offset
unknown), and writes the fields it holds with `writeText`, which takes the mark and the reading
under which to write. The suite's reader does so, so each case holds. The Java has no type of its
own for it.

### A write of a type with no offset

A host type of a time or a date-time that holds no offset holds less than the value (the README,
A host type that holds less than the value). The Java's formats write two: `TimeFormat` a
`LocalTime`, a time of day at UTC, and `DateTimeFormat` an `Instant`. Each is written at an offset
of zero, as the unknown offset by default and as a known 0 where the format's zero offset is
`KNOWN`, each spelt as its reading of `Z` spells it. The offset of the value the text was read from,
and whether a zero was known, are lost. A caller who keeps them writes an `OffsetTime` or an
`OffsetDateTime`, with a `ZeroOffset` where a zero is to be told. A port's reader asks such a write
only of the values at an offset of zero, so the types change no answer. The other ports' values
hold the offset.

### An option below zero

`fraction_digits` is a `u8` in the Rust, and `min_length` and `max_length` are each a `usize`, so a
number below zero cannot be written there. The Java, the TypeScript, the Go and the Python refuse
one when a parser is made: the Python with a `ValueError`, and a `bool` with a `TypeError`. The
seven cases that state one are run in the Rust and not skipped
([`conformance/cases/README.md`](../conformance/cases/README.md), The options).

### Options that make no parser

The Java, the TypeScript and the Python raise where options make no parser, and the Rust answers a
`BuildError`. The Go answers an `error` and, beside it, the zero parser, which is the parser of no
option, so a caller that sets the `error` aside reads with no option and no bound. The zero parser
is also what `NewDateParser(DateOptions{})` answers. The reasons are alike, and no case states what
a caller does with the parser beside the error.

### What a refusal holds

A refusal holds nothing of the text, in every ltr8 library (the contract's Judging a case). In
every port a refusal by an option has no value, its message quotes nothing, and a caller reads the
text with no option on the value and asks `parser.violation(value)`, `parser.Violation(value)` or
`parser.violation(&value)`. A refusal has `reason` and `index`, or `constraint`, and its message
holds the index and the names of the reason and the option, and no more. The reason, the index and
the option are the same.

In every port the refusal of a text's form alone has an index, and each of its reasons names a
position, so no port has an index of no position: the Go's `Index` is an `int` of 0 or more. A
refusal by an option and one of a value written hold none.

### Entry points that a port is without

No answer of the suite needs one.

- A read that answers nothing where it refuses: the Java, the TypeScript and the Python have one
  (`try_parse`, which still raises a `TypeError` for a text that is no `str`). The Go answers an
  `error`, and the Rust a `Result`.
- A text given as octets: the Java and the TypeScript read one, and the Go and the Rust read the
  bytes of the one read. The Python has none.
- Why and where a text is refused, as data and without raising: the Java and the TypeScript have it.
  The Python raises, and has `is_valid` and `try_parse` beside it.
- A value as text to an encoder and from a decoder: the Go alone has it, as `MarshalText` and
  `UnmarshalText` of a `Date`, an `OffsetTime` and a `Period`.
- The order of two times: the Java has none.
- The fields read without a value made of them, and a text written into a caller's array: the Java
  alone has them.
- Every reason that options make no parser, as data: the TypeScript alone has it.

### Two parsers that are equal

Each port says when two parsers are equal, and none of the suite's answers asks it. The Go's are
`==` where their options are once resolved: an option at its default is held as unset, and a bound
by its place in the order, so a bound of one instant in two offsets makes one parser. The Rust's are
equal where they were made of the same options, each bound as the value given, so a bound of
`10:00:00Z` and one of `11:00:00+01:00` make two parsers, and so do a `max_length` of 64 and none.
The Python's are equal where their options are once resolved, as the Go's: a `max_length` of 64, a
`min_length` of 0, a `fraction_digits` of 9, and a `multiple_of` of one nanosecond or of one month
are each folded to unset, since each admits what none does. A bound is held as written, as in the
Rust, so a bound of `10:00:00Z` and one of `11:00:00+01:00` make two parsers, and so do a `min` of a
value and an `exclusive_min` of the one before it. Equal parsers answer every text alike, and have
the same `hash`, `repr` and pickle. The Java's parsers have no `equals`, and the TypeScript's are
objects, which `===` compares by identity: each is equal to itself alone.
