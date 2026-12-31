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
    -2^63, a `time.Duration` holds, and the port's own test asks that a write refuses it.
  - `MONTHS_RANGE`: a `Period` is a signed 32-bit count of months, which is the range.

  It declares no `YEAR`: a `Date` and a `time.Time` hold a year outside 0000 to 9999, and the port
  asks the 11 cases of one. Nor `FRACTION`: a count's `Append` takes a `time.Time`, which holds a
  fraction, and refuses one. Its reads refuse a text past either range, for `MAGNITUDE` and
  `MONTHS_RANGE`. It asks 6,897 of the 6,932 cases and skips 35: 27 of `lone_surrogates`, 5 of
  `MAGNITUDE` and 3 of `MONTHS_RANGE`.

- **Rust** declares five.
  - `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one. It reads octets.
  - `YEAR`: a `Date` is made by a read or by `Date::new`, whose year is a `u16` and is refused past
    9999, so none holds a year that the form cannot write.
  - `MAGNITUDE`: a `Duration` is a signed 64-bit count of nanoseconds, and its making refuses -2^63,
    the one count past the range.
  - `MONTHS_RANGE`: a `Period` is a signed 32-bit count of months, which is the range.
  - `FRACTION`: a count of seconds to be written is an `i64`, which holds no fraction.

  It asks 6,869 of the 6,932 cases and skips 63: 27 of `lone_surrogates`, 11 of `YEAR`, 5 of
  `MAGNITUDE`, 3 of `MONTHS_RANGE` and 17 of `FRACTION`. Of those it asks, 10 state a length,
  `fraction_digits` or `max_digits` below 0, which no `u64` of its options holds; its reader holds
  each as options that make no format (An option below zero).

- **Python** declares none. It reads octets, as `bytes`, a `bytearray` or a `memoryview`, and a
  lone surrogate, which a `str` holds. Its `Date`, `Duration` and `Period` hold no value the form
  cannot write, but its write of fields, `write_value` and a span's `write_int`, takes a year
  outside 0000 to 9999, a duration past 2^63 - 1 nanoseconds and a period past 32 bits of months,
  and refuses each for `YEAR`, `MAGNITUDE` or `MONTHS_RANGE`. Its `EpochInstant` holds a fraction of
  a second, which a write refuses for `FRACTION`. It asks the 6,932 cases and skips none.

A write of a value in the Rust refuses nothing for `YEAR`, `MAGNITUDE` or `MONTHS_RANGE`, therefore.
Its write of parts, `write_parts`, refuses parts that make no value as `Unwritable`, with the
`RangeError` of the first part that is wrong, and its reader leaves the cases of those three
skipped. The two limits `Limit::Magnitude` and `Limit::MonthsRange` refuse a text past the range, as
limits and not as reasons. The Python's `MAGNITUDE` and `MONTHS_RANGE` are limits of its read and
reasons of its write of fields, as the Java's are.

Each list above is of the port's `main`, not released, which pins this repository's `0f21483`, at
version 3 of the case format. The Java and the TypeScript declare none there: each asks the 6,932
cases and skips none.

The format `epoch-seconds`, of ltr8-datetime#58, is on the `main` of every port, not released, with
its option `max_digits`, so no port declares `epoch_seconds` or `max_digits`. The Java's `main`
declares no `FRACTION`, since an `Instant` holds a fraction, nor does the TypeScript's, whose
`EpochInstant` holds nanoseconds, the Python's, whose `EpochInstant` holds a fraction, or the Go's,
whose `time.Time` does. The Rust's declares `FRACTION`, since the count it writes is an `i64`. A
port that reads the suite at a commit holding its cases, and has not the format, declares that it
lacks `epoch_seconds`, the hub's own capability, and skips the 1,481 cases it marks at version 3:
those of that format, and none of another, so nothing changes for the five formats it has. A port
that has the format and not its option `max_digits` declares that it lacks `max_digits`, the hub's
own too, and skips the 368 cases whose options hold it. A port that has the format declares
`FRACTION` where its value to be written holds no fraction of a second.

Version 3 marks three capabilities more. A port whose write takes no options declares
`write_options`, and skips the `value` cases that hold an option other than `z_reading`. A port
whose write's refusal carries no reason or constraint as data declares `write_reasons`, and one
whose refusal for a length carries no count declares `count`; these two skip no case. No port's
`main` declares any of the three: each format writes under every option, a write's refusal is
handed its reason or its constraint, and each refusal for a length carries its count. At version 3
the counts above are these: `YEAR` marks 11 cases, `MAGNITUDE` 5, `MONTHS_RANGE` 3, `FRACTION` 17,
`epoch_seconds` 1,481 and `max_digits` 368 (the README, The capabilities). A port that moves its
pin states its declarations here.

## Ones that change an answer

### An offset past ±18:00

The Java port's `OffsetTime` and `OffsetDateTime` hold an offset to `±18:00` alone, where RFC 3339
writes one to `±23:59`. It reads a time or a date-time with an offset past `±18:00` as the same
instant at UTC: `10:00:00+19:00` is `15:00Z`. The fields as written are still what its value
functions receive and what it writes from fields, so every case's `accepted` and `written` hold;
the value its `parse` answers is the one that differs, and on its `main`, not released, the value
its `readOffsetTime` and `readOffsetDateTime` answer. The rule is in
[`conformance/cases/README.md`](../conformance/cases/README.md), The formats, *An offset past
`±18:00`*, and allows this and nothing wider.

## Ones that change no answer

### The types of a count of seconds

On the `main` of every port, not released. Each answer of a count of seconds is the host's type
where it has one (`docs/surface.md`, A count of seconds): the count is a `long`, a `number`, an
`int`, an `int64` and an `i64`, and the text a `String`, a `string`, a `str`, a `string` and a
`&str`. A TypeScript `number` holds every count a format admits, since the widest,
±999,999,999,999,999, is below 2^53. The instant is the Java's `Instant`, the TypeScript's
`EpochInstant`, the Python's `EpochInstant`, the Go's `time.Time` in `UnknownOffset()`, and none in
the Rust. The TypeScript's and the Python's are their own, since a `Date` and a `Temporal.Instant`
hold ±8.64 × 10^12 seconds and a `datetime` begins at year 1, after the default range begins. Each
holds every count a format admits. The cases state the count and the text, and hold an instant by
its seconds, so the types change no answer.

### The refusals of a count of seconds

On the `main` of every port, not released. The five refuse the same counts for the same reasons,
and their refusals are of other types. The Java's count has refusals of its own: a count with a
fraction of a second, which a write of an `Instant` cannot spell, is an `EpochSecondsTextException`
of reason `FRACTION`, and a count refused by an option is an `EpochSecondsConstraintException`,
whose `count()` is -1 on a constraint that is no length. The TypeScript's has its own too, an
`EpochSecondsTextError` and an `EpochSecondsConstraintError`. The Python's count has the library's
errors of a date. `FRACTION` is a reason of `DateTimeTextReason`, raised as a `DateTimeTextError`,
beside `YEAR`. A count refused by an option is a `DateTimeConstraintError`, whose `count` is `None`
on a constraint that is no length. The Go's are the library's one `*TextError`, of
`TextReasonFraction`, and `*ConstraintError`. The Rust's are the variants of `DateTimeParserError`:
`Length`, which holds the count and the bound, and `Bound`, which holds the bound as
`DateTimeBound::EpochSeconds`; it writes an `i64`, and has no refusal for a fraction. In every port
the bound of `MIN`, `EXCLUSIVE_MIN`, `MAX` or `EXCLUSIVE_MAX` is the count of seconds of the option
broken, or, where no bound of its side is set, the default's, -62167219200 or 253402300799
(`docs/surface.md`, A refusal), and the bound of `MIN_LENGTH` or `MAX_LENGTH` is the length's. The
reason, the constraint, the bound and the count are the same; the type differs, and no case states
it.

### A date-time of a count of seconds

On the `main` of every port, not released. The Java's `EpochSeconds.dateTime(long)` answers the
JDK's `OffsetDateTime` at `ZoneOffset.UTC` of a count outside the years 0000 to 9999 as well, whose
write a format refuses for `YEAR` (`docs/surface.md`, The three answers, and the conversion). The
TypeScript's `epochSecondsDateTime(seconds)` answers an `OffsetDateTime` of the unknown offset of
such a count as well, of a year a date-time format's write refuses for `YEAR`. The Go's read of a
count answers a `time.Time` in `UnknownOffset()`, which holds such a year. The Python's
`OffsetDateTime.from_epoch_seconds` answers the library's `OffsetDateTime` at the unknown offset,
and raises a `ValueError` for a count outside the years 0000 to 9999, since that type holds no
other year; the Rust's `OffsetDateTime::from_epoch_seconds` answers `RangeError::Year` for one. A
format admits such a count only where its bounds are set past them. No case asks a date-time of a
count outside the default range, so none of these changes an answer.

### An offset with seconds

The Java port's writer refuses a time or a date-time whose offset is whole minutes and some seconds
(`OFFSET_SECONDS`), which its `ZoneOffset` can hold and RFC 3339's form cannot write. A port whose
offset is minutes, as RFC 3339's is, has no such value. A port whose value holds one refuses it for
that reason too, and a port whose value holds an offset of 24 hours or more refuses that for
`OFFSET_RANGE`. The Go is such a port: a `time.Time` holds either, and a `DateTimeFormat`'s write
refuses it with `OFFSET_SECONDS` or `OFFSET_RANGE`. No case states either: a value of the suite
holds its offset in whole minutes, to `±18:00`, so neither is a row of the README's The writer's
reasons.

### A period with days

The Java port's period is the JDK's `Period`, which holds years, months and days. Its writer
refuses one with days for `DAYS`, since a period of this library is a number of months alone and
its form has no day. Every other port's period is a count of months, which holds no day, and has no
such value. No case states it: a period of the suite is its `months` alone, so `DAYS` is no row of
the README's The writer's reasons.

### What a text is, and an index

The Java and the TypeScript read a text, whose index counts UTF-16 units, and octets, whose index
counts octets. The Go reads a `string` and a `[]byte`, and the Rust has one read of a text and of
octets; each counts bytes. The Python's `main`, not released, reads a `str`, whose index counts code
points, a lone surrogate one, and octets, as `bytes`, a `bytearray` or a `memoryview`, whose index
counts octets; its 1.0.0 reads a `str` alone. Every text read is ASCII, and the first character
beyond it is refused where it stands, so the index is one number in all of them. The Java, the
TypeScript and the Go take a part of a larger text as `from` and `to`, and the Python as `pos` and
`endpos`, as `re` does: an index counts from the start of the whole text. The Rust takes a slice,
whose start an index counts from, and so may the Go.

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
and `Period`, and the `EpochInstant` of its `main`, have one that agrees with `==`. The Java has the
JDK's types, whose `compareTo` is the JDK's own order and not the contract's: the bounds of its
1.0.0's parsers keep the contract's, and so do a format's on its `main`, not released.

### The mark of the unknown offset

This entry describes each port as it follows ltr8-datetime#24.

The reading of `Z` is an option, `z_reading`, whose default is RFC 9557's: `Z`, `z` and `-00:00`
are the unknown offset and `+00:00` a known 0 (`docs/surface.md`, An offset of zero). The family
chooses the interpretation and every port follows it. Each host chooses whether its type can hold
all of it, and a port that keeps its host's type loses what the type cannot hold.

The TypeScript's, the Python's and the Rust's values hold the mark, and write by it. The Python's
`to_time()` and `to_datetime()` answer UTC for a known 0 and for the unknown offset alike, and the
mark is lost.

The Go's `OffsetTime` holds it. Its date-time holds it as the location `UnknownOffset()`, which a
`DateTimeFormat` writes `Z` under the default and `-00:00` under `rfc3339`. Under the default `Z` is
read as `UnknownOffset()` and not as `time.UTC`, and `+00:00` is read as `time.UTC`. A
caller who tests `t.Location() == time.UTC` after a read of `Z` finds it false, and a `time.Time`
in `time.UTC` that a caller made names an offset, is a known 0, and is written `+00:00`. A
`time.Time` loses the location by `UTC`, `Local` and `In`, and by a trip through JSON,
`MarshalBinary` or `gob`: `UTC()` of an unknown offset is a known 0, written `+00:00`.

The Java's values are the JDK's, which hold no mark. A JDK `OffsetDateTime` or `OffsetTime` at
offset 0 is one value for `Z`, `z`, `+00:00` and `-00:00`, so its writer cannot tell a known 0 from
the unknown offset. In its 1.0.0, `Times.text` and `DateTimes.text` are the plain writers, and
write under `rfc9557`, as every port's plain `str`, `Display` and `String()` do. They take the
caller's choice of the two as a required argument, with no default, and write the text of that
choice (`docs/surface.md`, An offset of zero). A caller who needs the mark gives the parser a value
function, which is told it exactly (`unknownOffset` is true where the reading makes the offset
unknown), and writes the fields it holds with `writeText`, which takes the mark and the reading
under which to write.

On the Java's `main`, not released, those writers are removed, and a format holds what they did. A
`TimeFormat` and a `DateTimeFormat` write such a value at the `ZeroOffset` a write is given,
`write(sink, value, zeroOffset)`, or else at the format's own, `zeroOffset()`, which the builder's
`zeroOffset(ZeroOffset)` sets and which is `UNKNOWN` unless set, each spelt under the format's
`ZReading`. That is a default, where the rule of `docs/surface.md`, An offset of zero, has none: the
difference is the hub's to settle, and changes no answer of the suite, since its reader gives each
case's choice. A caller who needs the mark gives a format's `readValue` a value function, which is
told it as the parser's was, and writes the fields with the format's `write(sink, …fields)` or
`write(destination, offset, …fields)`, which take the mark and write under the format's
`ZReading`.

In both, a `Z` read and written back is as the caller or the format chose, and the mark the text
held is not kept by the value. The instant, every order and every bound are unchanged. The suite's
reader writes the fields, and on the Java's `main` writes the JDK value at the case's
`unknown_offset` as its `ZeroOffset`, so each case holds. The Java has no type of its own for it.

### A write of a type with no offset

A host type of a time or a date-time that holds no offset holds less than the value (the README,
A host type that holds less than the value). The Java's formats write two: `TimeFormat` a
`LocalTime`, a time of day at UTC, and `DateTimeFormat` an `Instant`. Each is written at an offset
of zero, as the unknown offset by default and as a known 0 where the format's zero offset is
`KNOWN`, each spelt as its reading of `Z` spells it. The offset of the value the text was read from,
and whether a zero was known, are lost. A caller who keeps them writes an `OffsetTime` or an
`OffsetDateTime`, with a `ZeroOffset` where a zero is to be told. A port's reader asks such a write
only of the values it holds exactly, so the types change no answer. The other ports' values
hold the offset.

### An option below zero

On the Rust's `main`, not released, `fraction_digits`, `max_digits`, `min_length` and `max_length`
are each a `u64`, so a number below zero cannot be written there. The Java, the TypeScript, the Go
and the Python refuse one when a format is made: the Java in its builder's `build()`, and the Python
with a `ValueError`, and a `bool` with a `TypeError`. The ten cases that state one are run in the
Rust and not skipped: its reader holds each as options that make no format
([`conformance/cases/README.md`](../conformance/cases/README.md), The options).

### Options that make no format

On the `main` of every port, not released, the Java, the TypeScript and the Python raise where
options make no format, and the Rust answers a `BuildError`. The Java raises an
`IllegalArgumentException` from a format's `build()`, the TypeScript a `RangeError` from the
function that makes the format, and the Python a `ValueError`, or a `TypeError`, from a format's
constructor. The Go's `NewDateFormat` and its like answer an `error` and, beside it, a nil format.
The reasons are alike, and no case states what a caller does beside the refusal.

### What a refusal holds

A refusal holds nothing of the text, in every ltr8 library (the contract's Judging a case). In
every port a refusal by an option has no value, and its message quotes nothing. A refusal has
`reason` and `index`, or `constraint`, and its message holds the index and the names of the reason
and the option, and no more. The reason, the index and the option are the same. On the `main` of
every port, not released, a format has no `violation`: a caller reads the text with no option on
the value, and asks a format with the options whether a write of it would succeed, `isWritable`,
`is_writable`, `Writable` or `is_writable`, and a write of it is refused for the constraint. In the
Java the write names the constraint to the format's `WriteRefusal`, in the TypeScript to its
`writeRefusal`, in the Go to its `WriteRefusal`, whose default answers a `*ConstraintError`, and in
the Python to its `write_refusal`, whose default raises the `DateTimeConstraintError` or
`SpanConstraintError` of it. The Rust's write answers an `Err` of `Bound`, `Length` or
`FractionDigits`.

In every port the refusal of a text's form alone has an index, and each of its reasons names a
position, so no port has an index of no position: the Go's `Index` is an `int` of 0 or more. A
refusal by an option and one of a value written hold none.

### The figure of `MONTHS_RANGE` below the range

The README's list of limits gives `MONTHS_RANGE` both ends of its range, -2^31 to 2^31 - 1, and
`MAGNITUDE` the one bound 2^63 - 1, of a duration's magnitude either side of zero (The limits). On
the `main` of every port, not released, the limit of a period read past the range above zero
carries 2^31 - 1, and of one past it below zero -2^31: the Java's `Integer.MIN_VALUE`, the
TypeScript's `-(2n ** 31n)`, the Python's `-(2**31)`, the Go's `-1 << 31` and the Rust's
`i32::MIN`. The limit of a duration read past the range carries 2^63 - 1 of either sign: the Java's
`Long.MAX_VALUE`, the TypeScript's `9_223_372_036_854_775_807n`, the Python's `2**63 - 1`, the Go's
`math.MaxInt64` and the Rust's `i64::MAX`. A case states the limit's name and index and no figure.
Each port's adapter of the suite states the figures of a period to its reader. The Java's states
both ends of any text. The TypeScript's and the Rust's state an end by the text's sign, 2^31 - 1 of
a positive text and -2^31 of a negative one, and the Rust's reader takes the end of a row of two
ends from its adapter alone. The Python's and the Go's state -2^31 of a negative text, and their
readers take a positive text's end from the README. So the cases of a period past the range,
`choice-span-range.period.2`, `.4` and `.9` among them, pass in every port. Of a duration, the
Java's and the TypeScript's adapters state 2^63 - 1, and the Python's, the Go's and the Rust's
none, so that their readers hold the refusal to the README's one figure.

### Entry points that a port is without

No answer of the suite needs one.

- A read that answers nothing where it refuses: on the `main` of every port, not released, a format
  has one, `tryRead…` in the Java, `tryRead` and its like in the TypeScript, `TryParse` and its like
  in the Go, and `try_read` and its like in the Python and the Rust. The Python's still raises a
  `TypeError` for a text that is neither a `str` nor octets.
- A text given as octets: the Java and the TypeScript read one, and the Go and the Rust read the
  bytes of the one read. The Python's 1.0.0 has none, and its `main`, not released, reads `bytes`, a
  `bytearray` or a `memoryview`.
- Why and where a text is refused, as data and without raising: the Go's `error` and the Rust's
  `Err` are data. On the `main` of the Java, the TypeScript, the Go and the Python, not released, a
  format's read refusal, `ReadRefusal`, `readRefusal`, `DateReadRefusal` and its like, or
  `read_refusal`, is handed the reason and the index and answers the error the read raises, so a
  read raises, and its quiet reads and its check answer without raising. The Rust has no refusal of
  the caller's.
- A value as text to an encoder and from a decoder: the Go alone has it, as `MarshalText` and
  `UnmarshalText` of a `Date`, an `OffsetTime` and a `Period`.
- The order of two times: the Java has none.
- The fields read without a value made of them: on the `main` of every port, not released, a
  format's `readValue`, `read_value`, or in the Go `ParseDateValue` and its like. A text written
  into a caller's array at an offset: the Java alone has it. The Go appends to a caller's slice, and
  the Rust writes to a caller's `String` or `Vec<u8>`.
- An instant of a date-time: the Java's `DateTimeFormat`, on its `main`, has `readInstant` and a
  write of an `Instant`. The Python's `DateTimeFormat`, on its `main`, has neither, and reads the
  library's `OffsetDateTime`, whose `epoch_nanoseconds()` is the instant. No case states an instant
  of a date-time.
- Every reason that options make no format, as data: the TypeScript alone has it, as
  `dateOptionViolations(options)` and its like.

### Two formats that are equal

Each port says when two formats are equal, and none of the suite's answers asks it. What follows is
of the `main` of each port, not released. A Go format is a pointer, and `==` of two format values
does not compile, so each is equal to itself alone. The Rust's are equal where the options in force
are the same, each bound as the value given, so a bound of `10:00:00Z` and one of `11:00:00+01:00`
make two formats; a `max_length` of 64 and none make one, and a `fraction_digits` of 9 and none make
two. The Python's are equal where their options are once resolved: a `max_length` of 64, a
`min_length` of 0, a `fraction_digits` of 9, and a `multiple_of` of one nanosecond or of one month
are each folded to unset, since each admits what none does. A bound is held as written, as in the
Rust, so a bound of `10:00:00Z` and one of `11:00:00+01:00` make two formats, and so do a `min` of a
value and an `exclusive_min` of the one before it, and their refusals are equal as well. Equal
formats answer every text alike, and have the same `hash`, `repr` and pickle. An
`EpochSecondsFormat` holds the bounds in force, so a `min` or a `max` at the default range's figure
makes the format of none. Its `max_digits` is held as given: one of 512 makes a format unequal to
`STANDARD`, which answers every text alike, since no text the length admits holds more than 512
digits. The Java's formats have no `equals`, and the TypeScript's are objects, which `===` compares
by identity: each is equal to itself alone.
