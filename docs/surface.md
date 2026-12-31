# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port that has it, under the name its row gives, and an empty cell says
the port has no such entry point. A name a port adds or changes is added or changed here in the
same change. Before a port's first version its names are free; after it, a rename is a major
version.

The entry points are those the case format names, so that a port's reader asks each case through
every one its port has. Its writes are among them: a write of a value through each write of the
parser or the format made with a case's options, the write of a text and the check of a write. A
refused write is held to its reason or its constraint, and to the kind of refusal the case format
gives it: a writer's reason with the refusal of the rows A date, time or date-time with no text and
A duration or period with no text, and a length, a bound or a count's digits with the refusal a read
of the same text gives. Each row of a date is asked of a time, a date-time, a duration and a period
alike, under the names of the class or the function of each (`Times`, `DateTimes`, `Durations`,
`Periods`; `parseTime`, `parseDateTime`, `parseDuration`, `parsePeriod`; `OffsetTime::parse` and its
like in Rust; `ParseOffsetTime`, `ParseDateTime`, `ParseDuration`, `ParsePeriod` in Go;
`OffsetTime.parse` and its like in Python, and `TimeFormat` and its like on the Python's `main`, not
released).

The names of the Java, the TypeScript, the Python, the Go and the Rust are those that version 1.0.0
fixes, and every port has released it, but for those of a count of seconds, which no port has
released. The Java's `main`, not released, holds a format of each type in place of its parsers since
ltr8-io/ltr8-datetime-java#25: its names are under A format, and each row below that names a member
of the Java's 1.0.0 says what became of it on its `main`, removed and what replaces it, or kept. The
Python's `main`, not released, holds a format of each type in place of its parsers too, since
ltr8-io/ltr8-datetime-python#13, and its rows say so in the same way. The `main` of the TypeScript,
the Go and the Rust, not released, holds a format of each type in place of its parsers as well.
Their cells in the tables Reading and writing, A parser with options and A refusal give their 1.0.0
names, and on each one's `main` the parsers of those cells, their plain writers and `violation` are
removed: their formats' names are under A format. What goes with the names of the Python, the Go and
the Rust is below, under Beside the names.

## The values

| Question                                    | Java                                                 | TypeScript                                                                                                    | Python | Go | Rust |
| ------------------------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- | --- | --- | --- |
| A calendar date                             | `java.time.LocalDate`, the JDK's                     | `PlainDate`: `{ year, month, day }`                                                                           | `Date`, a class that does not change | `Date`, a struct whose fields are not exported | `Date`, a struct whose fields are private |
| A time of day with its offset               | `java.time.OffsetTime`, the JDK's                    | `OffsetTime`: `{ hour, minute, second, millisecond, microsecond, nanosecond, offsetMinutes, unknownOffset? }` | `OffsetTime`, the same | `OffsetTime`, the same | `OffsetTime`, the same |
| A date-time with its offset                 | `java.time.OffsetDateTime`, the JDK's                | `OffsetDateTime`: the fields of a `PlainDate` and of an `OffsetTime`, flat                                    | `OffsetDateTime`, the same | `time.Time`, the standard library's | `OffsetDateTime`, the same |
| An exact length of time                     | `java.time.Duration`, the JDK's                      | `Duration`: `{ nanoseconds }`, a `bigint`                                                                     | `Duration`, the same | `time.Duration`, the standard library's | `Duration`, the same |
| A number of calendar months                 | `java.time.Period` with no days, the JDK's           | `Period`: `{ months }`                                                                                        | `Period`, the same | `Period`, the same | `Period`, the same |
| The fields of a value as written            | the arguments of a `DateValue`, `TimeValue` and each. On the Java's `main`, not released, kept, and given to a format's `readValue` | the value itself                                                                                              | `date.year`, `time.offset_minutes`, `time.unknown_offset`, `duration.nanoseconds`, `period.months` and their like. On the Python's `main`, not released, kept, and handed by position to a format's `read_value` | `date.Year()`, an `int64`, `t.OffsetMinutes()`, `t.UnknownOffset()`, `period.Months()`, an `int32`, and their like; a `time.Time`'s own, with `UnknownOffset()` as its location for the unknown offset: `Z`, `z` and `-00:00` under `rfc9557`, the default, and `-00:00` alone under `rfc3339` | `date.year()`, `time.offset_minutes()`, `time.unknown_offset()`, `duration.nanoseconds()`, `period.months()` and their like; `date_time.date()` and `date_time.time()` |
| A value made from its fields                | `Times.of(…)`, `Periods.of(months)`, the JDK's `of`. On the Java's `main`, not released, kept, with `DateTimes.of(…)` | an object of the fields                                                                                       | `Date(year, month, day)`, and each | `NewDate(year, month, day)`, `NewOffsetTime(...)`, each with an `error`; `NewPeriod(months)`, which refuses nothing; `time.Date`; `DateOf(t)`, the date of a `time.Time` in its own offset, as `t.Date()` gives it | `Date::new(year, month, day)`, `OffsetTime::new(...)` and `Duration::from_nanoseconds(n)`, each a `Result`; `OffsetDateTime::new(date, time)` and `Period::from_months(n)`, which refuse nothing |
| Fields that make no value                   | the JDK's `DateTimeException` | `RangeError`, from the function given them | `ValueError` | a `*RangeError`, whose `Field`, of the type `Field`, names the field, as `FieldDay` | `RangeError`, an enum that names the field, as `Day` |
| The order of two dates                      | `LocalDate.compareTo`, the JDK's                     | `compareDates(a, b)`                                                                                          | `<` and its like, of a `Date`, a `Duration` and a `Period` | `date.Compare(other)` | `Ord`, of a `Date`, a `Duration` and a `Period` |
| The order of two times, by time of day, UTC |                                                      | `compareTimes(a, b)`                                                                                          | `compare_times(a, b)` | `t.Compare(other)` | `a.cmp_utc(&b)` |
| The order of two date-times, by instant     | `OffsetDateTime.toInstant().compareTo`, the JDK's    | `compareDateTimes(a, b)`                                                                                      | `compare_date_times(a, b)` | `a.Compare(b)`, the host's | `a.cmp_instant(&b)` |
| The instant of a date-time                  | `OffsetDateTime.toInstant()`, the JDK's              | `dateTimeInstant(dateTime)`, an `EpochInstant`                                                                | `date_time.epoch_nanoseconds()`, an `int` | the `time.Time` itself | `date_time.epoch_nanoseconds()`, an `i128` |

## Reading and writing

| Question                                              | Java                                                         | TypeScript                                       | Python | Go | Rust |
| ----------------------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------ | --- | --- | --- |
| A date from its text, raising a refusal               | `Dates.parse(text)`. On the Java's `main`, not released, removed: `DateFormat.STANDARD.readLocalDate(text)`, and `readOffsetTime`, `readOffsetDateTime`, `readDuration` and `readPeriod` of each (A format) | `parseDate(text)`                                | `Date.parse(text)`. On the Python's `main`, not released, removed: `DateFormat.STANDARD.read(text)`, and the `read` of `TimeFormat`, `DateTimeFormat`, `DurationFormat` and `PeriodFormat` (A format) | `ParseDate(text)`, and an `error` | `Date::parse(text)`, a `Result`, and `FromStr` |
| A date from its text, or nothing where it is refused  | `Dates.tryParse(text)` → `Optional`. On the Java's `main`, not released, removed: `DateFormat.STANDARD.tryReadLocalDate(text)`, and the `tryRead…` of each | `tryParseDate(text)` → `undefined`               | `Date.try_parse(text)`, which answers `None`. On the Python's `main`, not released, removed: `DateFormat.STANDARD.try_read(text)`, and of each | | `.ok()` of the `Result`, the language's |
| Whether a text is a date                              | `Dates.isValid(text)`. On the Java's `main`, not released, removed: `DateFormat.STANDARD.isValid(text)`, and of each | `isValidDate(text)`                              | `Date.is_valid(text)`. On the Python's `main`, not released, removed: `DateFormat.STANDARD.is_valid(text)`, and of each | `ValidDate(text)` | `Date::is_valid(text)` |
| A date from its text given as octets                  | `Dates.parse(byte[], from, to)`, `isValid(byte[], from, to)`. On the Java's `main`, not released, removed: the same reads of a format, of `(byte[], from, to)`, its `tryRead…` among them | every read takes `string \| Uint8Array`          | none: a `bytes` is a `TypeError`. On the Python's `main`, not released, every read of a format takes `str \| bytes \| bytearray \| memoryview`, the octets read in place | `ParseDate(string(octets))`: a `string` holds any octets | `parse(octets)`, the same read |
| A date from a range of a larger text                  | `(text, from, to)`, an overload of each read. On the Java's `main`, not released, removed with the reads: the same overload of each read of a format |                                                  | `pos` and `endpos` of every read, as the standard library's `re` takes them; an index counts from the whole text's start. On the Python's `main`, not released, kept, of every read of a format | a slice of the text, whose start an index counts from | a slice of the text, whose start an index counts from, or a slice of its bytes |
| Why and where a text is refused, without raising      | a parser built with `Dates.parser()…reading(DateValue, DateRefusal)`, a `DateParser<T>` whose `parse` answers what the refusal returns; the same of each. On the Java's `main`, not released, `DateParser` and `DateRefusal` are removed, and of each: a format built with a `ReadRefusal`, which is handed the reason and the index and answers the exception the read throws, so a read raises; its `tryRead…` answers empty (A format) | `dateRefusal(text)` → a `DateRefusal`, frozen data, or `undefined` | On the Python's `main`, not released, a format made with a `read_refusal`, whose methods are handed the reason and the index and answer the exception the read raises, so a read raises; its `try_read` answers `None` (A format) | the `error` of every read | the `Err` of every read |
| The text of a date                                    | `Dates.text(date)`. On the Java's `main`, not released, removed: `DateFormat.STANDARD.write(sink, date)`, into a `StringBuilder`, and of each | `dateText(date)`                                 | `str(date)`. On the Python's `main`, not released, kept, and held to no option; `DateFormat.STANDARD.write(date)`, held to the format's options, and of each | `date.Text()` and `DateTimeText(t)`, `DurationText(d)`, each with an `error`; `String()` of an `OffsetTime` and a `Period`; `String()` of a `Date` prints any year, with a sign outside 0000 to 9999 | `Display`, `date.to_string()` |
| The text of a time or a date-time under a reading of `Z` | a `ZReading` argument of `Times.writeText` and `DateTimes.writeText`, the writers from fields; `Times.text` and `DateTimes.text` are the plain writers and write under `rfc9557`. On the Java's `main`, not released, removed: a format's `zReading(ZReading)`, under which its every write spells the offset; `TimeFormat.STANDARD` and `DateTimeFormat.STANDARD` write under `RFC_9557` | `timeText(time, { zReading })` and `dateTimeText(dateTime, { zReading })`, of the type `OffsetTextOptions`; with no option they write `rfc9557` | `time.text(z_reading)` and `date_time.text(z_reading)`, `"rfc9557"` by default; `str()` writes the default. On the Python's `main`, not released, kept, and a format's `z_reading`, under which its every write spells the offset | `DateTimeTextAs(t, z)`, which refuses a `ZReading` of neither value, and `(OffsetTime).TextAs(z)`; `DateTimeText(t)`, `String()` and `MarshalText` write the default | `time.text(z_reading)` and `date_time.text(z_reading)`, a `Written<T>` that is `Display`; the value's `Display` writes the default |
| The meaning of a zero offset of a host value that holds no mark | a required argument of the writer of a JDK value, `Times.text(time, ZeroOffset)` and `DateTimes.text(dateTime, ZeroOffset)`, which write under `rfc9557`, with `KNOWN` and `UNKNOWN`; it moves nothing where the offset is not 0. On the Java's `main`, not released, removed: a format's `write(sink, value, zeroOffset)`, or `write(sink, value)` at the format's `zeroOffset()`, which the builder's `zeroOffset(ZeroOffset)` sets and which is `UNKNOWN` unless set: a default, where An offset of zero has none (`docs/differences.md`, The mark of the unknown offset) | none: the value holds the mark | `from_time(value, *, zero_offset)` and `from_datetime(value, *, zero_offset)`, `"known"` or `"unknown"` (the type `ZeroOffset`), required in every call and of effect where the offset is 0. On the Python's `main`, not released, kept: a format writes the library's values alone, which hold the mark | none: the `time.Time` holds the mark, as its location | none: the value holds the mark |
| The text of a date's fields, into a caller's array    | `Dates.writeText(year, month, day, byte[], offset)`. On the Java's `main`, not released, removed: `DateFormat.STANDARD.write(destination, offset, year, month, day)`, which answers the index after the text, and of each |                                                  | | | |
| A value as text to an encoder, and read from text by a decoder | | | | `MarshalText` and `UnmarshalText` of a `Date`, an `OffsetTime` and a `Period`, which read as the plain reads do, to the default length; a `time.Time` and a `time.Duration` have the host's | |

## A parser with options

| Question                             | Java                                                                 | TypeScript                                                                              | Python | Go | Rust |
| ------------------------------------ | -------------------------------------------------------------------- | --------------------------------------------------------------------------------------- | --- | --- | --- |
| A parser made from options           | `Dates.parser()` → `DateParser.Builder<LocalDate>`, `reading(value, refusal)` → a `DateParser.Builder<T>`, `build()` → `DateParser<T>`; the same of each. On the Java's `main`, not released, removed: `DateFormat.builder()`, the options, `readRefusal(r)`, `writeRefusal(w)`, `build()` → `DateFormat`, and of each (A format) | `dateParser(options)`, `timeParser`, `dateTimeParser`, `durationParser`, `periodParser` | `DateParser(min=..., max=...)`, each by keyword; `OffsetTimeParser`, `OffsetDateTimeParser`, `DurationParser`, `PeriodParser`. On the Python's `main`, not released, removed: `DateFormat(min=..., max=...)`, each by keyword, with `read_refusal=` and `write_refusal=`; `TimeFormat`, `DateTimeFormat`, `DurationFormat`, `PeriodFormat` (A format) | `NewDateParser(DateOptions{Min: ...})`, and an `error`; the same of `OffsetTime`, `DateTime`, `Duration`, `Period` | `DateParser::builder()`, then the setters below and `.build()`, a `Result`; the same of `OffsetTimeParser`, `OffsetDateTimeParser`, `DurationParser`, `PeriodParser` |
| The bounds                           | `min`, `exclusiveMin`, `max`, `exclusiveMax` on each builder. On the Java's `main`, not released, kept, on each format's builder | `min`, `exclusiveMin`, `max`, `exclusiveMax` in each options object                     | `min`, `exclusive_min`, `max`, `exclusive_max`, each a value. On the Python's `main`, not released, kept, on each format, each a property of it | `Min`, `ExclusiveMin`, `Max`, `ExclusiveMax`, each a pointer to a value | `min(value)`, `exclusive_min(value)`, `max(value)`, `exclusive_max(value)` |
| The greatest length of a duration's or a period's text, in code points, 64 unless it is set and 512 at most | `maxLength(int)` on a duration and a period. On the Java's `main`, not released, `maxLength(long)` on `DurationFormat.Builder` and `PeriodFormat.Builder` | `maxLength`, on the same two | `max_length`. On the Python's `main`, not released, kept, on `DurationFormat` and `PeriodFormat` | `MaxLength` | `max_length(n)` |
| The least length of one, in the same code points | `minLength(int)`. On the Java's `main`, not released, `minLength(long)`, on the same two | `minLength` | `min_length`. On the Python's `main`, not released, kept, on the same two | `MinLength` | `min_length(n)` |
| The most fraction digits of a second | `fractionDigits(int)` on a time, date-time and duration. On the Java's `main`, not released, `fractionDigits(long)`, on the same three formats' builders | `fractionDigits`, on the same three                                                     | `fraction_digits`. On the Python's `main`, not released, kept, on `TimeFormat`, `DateTimeFormat` and `DurationFormat` | `FractionDigits` | `fraction_digits(n)` |
| The reading of `Z`, of a time and a date-time: `rfc9557`, the default, or `rfc3339` | `zReading(ZReading)` on the builder of each, read back by the parser's `zReading()`; `ZReading.RFC_9557` and `ZReading.RFC_3339`. On the Java's `main`, not released, kept, on a format's builder, read back by the format's `zReading()` | `zReading: 'rfc9557' \| 'rfc3339'` (the type `ZReading`) in `TimeOptions` and `DateTimeOptions` | `z_reading="rfc9557"` or `"rfc3339"` (the type `ZReading`), keyword-only, of `OffsetTimeParser` and `OffsetDateTimeParser`. On the Python's `main`, not released, of `TimeFormat` and `DateTimeFormat` | `ZReading` in `OffsetTimeOptions` and `DateTimeOptions`, whose zero value is the default, with the constants `ZReadingRFC9557` and `ZReadingRFC3339`; one of neither value is refused by the constructor | `z_reading(ZReading::Rfc9557)` and `ZReading::Rfc3339` on the builder of each, `ZReading` from the crate's root |
| A step every value is a multiple of  | `multipleOf` on a duration and a period. On the Java's `main`, not released, kept, on the two formats' builders | `multipleOf`, on the same two                                                           | `multiple_of`. On the Python's `main`, not released, kept, on the two formats | `MultipleOf` | `multiple_of(value)` |
| Reading under the options            | `parse` → `T`, `tryParse` → `Optional<T>`, `isValid` of the parser, each form above. On the Java's `main`, not released, removed: the format's reads (A format) | `parse`, `tryParse`, `isValid` of the parser                                            | `parse`, `try_parse`, `is_valid`. On the Python's `main`, not released, removed: a format's `read`, `try_read` and `is_valid` (A format) | `Parse`, `Valid` | `parse`, `is_valid` |
| Why and where a text is refused, without raising | a parser built `reading(value, refusal)`, its `parse`. On the Java's `main`, not released, removed: a format's `ReadRefusal` (A format) | `parser.refusal(text)` | On the Python's `main`, not released, a format's `read_refusal` (A format) | the `error` of every read | the `Err` of every read |
| The option a value breaks, if any    | `violation(value)` → `Optional<Constraint>`. On the Java's `main`, not released, removed, and a format has none: `isWritable(value)` says whether a write would succeed, and a refused write names the constraint to the format's `WriteRefusal` | `violation(value)` → the option's name in upper case (`FRACTION_DIGITS`), or `undefined` | `parser.violation(date)`, a string or `None`. On the Python's `main`, not released, removed, and a format has none: `is_writable(value)` says whether a write would succeed, and a refused write names the constraint to the format's `write_refusal` | `parser.Violation(date)`, a `Constraint` and whether there is one | `parser.violation(&value)`, an `Option<Constraint>` |
| The parser with no option            | `DateParser.ANY`, a `DateParser<LocalDate>`, and its like. On the Java's `main`, not released, removed: `DateFormat.STANDARD`, and of each | `dateParser()`, or the top-level functions                                              | `DateParser()`. On the Python's `main`, not released, removed: `DateFormat.STANDARD`, and of each | `DateParser{}`, the zero value, which `NewDateParser` makes of no option | `DateParser::ANY` |
| Options that make no parser: those the suite's README names, under The options | `IllegalArgumentException` from `build()`. On the Java's `main`, not released, the same, from a format's builder | `RangeError` from the factory                                                           | `ValueError`, or `TypeError` for a wrong type. On the Python's `main`, not released, the same, from a format's constructor, and a `TypeError` for a refusal that lacks a method | the `error` of `NewDateParser` | `BuildError` from `build()` |
| Why those options make none          | the message of that exception, the first reason                      | `dateOptionViolations(options)` and its like, every reason: an `OptionViolation`, whose `rule` is an `OptionRule` | the error's message | the error's message | the error's message |

## A format

A format reads and writes one type's text under one set of options. The Java's `main` has one of
each type, not released, in place of its parsers (ltr8-io/ltr8-datetime-java#25): `DateFormat`,
`TimeFormat`, `DateTimeFormat`, `DurationFormat`, `PeriodFormat`, and `EpochSecondsFormat` of a
count of seconds. The Python's `main`, not released, has the same six, in place of its parsers
(ltr8-io/ltr8-datetime-python#13). The `main` of the TypeScript, the Go and the Rust, not released,
has the same six in place of its parsers. Their columns of the table are not written: the
paragraphs after it give their names. Each row of a date is asked of each format alike, under its
own class's names.

| Question | Java's `main`, not released | TypeScript | Python's `main`, not released | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A format made from options | `DateFormat.builder()`, the options of A parser with options, `readRefusal(r)` and `writeRefusal(w)`, then `build()` → `DateFormat`; `DateFormat.STANDARD`, the format of no option; the same of each | | `DateFormat(min=..., max=...)`, the options of A parser with options by keyword, with `read_refusal=r` and `write_refusal=w`; `DateFormat.STANDARD`, the format of no option; the same of each. A format is not subclassed: a subclass is a `TypeError` | | |
| Options that make no format | `IllegalArgumentException` from `build()` | | `ValueError` from the constructor, or `TypeError` for a wrong type or a refusal that lacks a method | | |
| What it was made of | an accessor of each option's name: `min()` and its like, `fractionDigits()` and `multipleOf()`, each empty where unset, but a count's `min()` and `max()` (A count of seconds); `minLength()` and `maxLength()`, a `long`, 0 and 64 unless set; of a duration, a period and a count, `maxLengthCeiling()`, a `long`, 512, the greatest `maxLength` the builder takes, so that a `MAX_LENGTH` refusal whose `bound()` is it cannot be moved by the option; `zReading()` and `zeroOffset()`, `RFC_9557` and `UNKNOWN` unless set | | a property of each option's name: `min` and its like and `multiple_of`, each `None` where unset, but a count's `min` and `max` (A count of seconds); `fraction_digits`, 9 unless set; `min_length` and `max_length`, 0 and 64 unless set; `z_reading`, `"rfc9557"` unless set | | |
| A value from its text | `readLocalDate`, `readOffsetTime`, `readOffsetDateTime`, `readDuration`, `readPeriod`, and of a count `readInstant` and `readLong`; `readString`, the text as given; `readValue` with a `DateValue<T>` and its like, given at the read, which may not answer null: every read through one, `readValue` and `tryReadValue` alike, throws a `NullPointerException` whose message is `the value function answered null`; each of a `CharSequence`, a range of one, or a range of a `byte[]` | | `read`, to the format's own type, a `Date`, an `OffsetTime`, an `OffsetDateTime`, a `Duration` or a `Period`, and of a count its `int`; of a count also `read_epoch_instant`; `read_str`, the text as given; `read_value(text, value)`, which hands a function of the caller's the fields by position, which may not answer `None`: every read through one, `read_value` and `try_read_value` alike, raises a `TypeError`; each of a `str` or octets, `bytes`, a `bytearray` or a `memoryview`, and `pos` and `endpos` | | |
| Another host type read | `TimeFormat.readLocalTime`, the time of day at UTC; `DateTimeFormat.readInstant`, the instant the text names; `DurationFormat.readLong`, its nanoseconds; `PeriodFormat.readInt`, its months | | `DurationFormat.read_int`, its nanoseconds, and `PeriodFormat.read_int`, its months, each an `int`; no read of a time of day or of an instant of a date-time | | |
| The same, or nothing where it is refused | the `tryRead…` beside each read, in the same three forms: an `Optional`, an `OptionalLong` or an `OptionalInt` | | the `try_` beside each read, `try_read`, `try_read_int`, `try_read_str`, `try_read_value` and of a count `try_read_epoch_instant`, each `None` where it refuses | | |
| Whether a text is of the format | `isValid`, of the same three | | `is_valid`, of the same, with `pos` and `endpos` | | |
| The text of a value | `write(StringBuilder, value)`, of the type and of the other host type, and `write(StringBuilder, parts…)`, the parts a value function is handed | | `write(value)` of the format's own type, a `str`; `write_int` of a span's count; `write_epoch_instant` of a count's instant; `write_value(*fields)`, the fields `read_value` hands | | |
| A zero offset of a JDK value | `write(StringBuilder, OffsetTime, ZeroOffset)`, and of an `OffsetDateTime`; given none, at the format's `zeroOffset()`; a `LocalTime` and an `Instant` are written at an offset of zero at the format's (An offset of zero) | | none: a format writes the library's values, which hold the mark | | |
| The text written into a caller's array | `write(destination, offset, parts…)`, which answers the index after the text | | none: each write answers a `str` | | |
| A text written as given, where the read admits it | `write(StringBuilder, String)`, refused as its read is | | `write_str(text)`, of a `str`, refused as its read is | | |
| Whether a write would succeed | `isWritable`, of the value, of the other host type, of the parts and of a `CharSequence` | | `is_writable` of the value, `is_writable_int`, `is_writable_epoch_instant`, `is_writable_value` of the fields and `is_writable_str` of a text | | |
| A refused read, as the caller's exception | `DateFormat.ReadRefusal` and its like, each method handed the text, its range and the format: `syntax(…, reason, index)` and `bound(…, constraint, bound)`; `fractionDigits(…, bound)` of a time, a date-time and a duration; `limit(…, limit, bound, index)` of a time, a date-time, a duration and a period; `length(…, constraint, count, bound)` of a duration, a period and a count; `maxDigits(…, bound, index)` of a count; `throwing()`, the library's own | | `DateFormat.ReadRefusal` and its like, each a `typing.Protocol`, each method handed by position the very text the read was given, `pos`, `endpos` and the format: `syntax(…, reason, index)` and `bound(…, constraint, bound)`; `fraction_digits(…, bound)` of a time, a date-time and a duration; `limit(…, limit, bound, index)` of a time, a date-time, a duration and a period; `length(…, constraint, count, bound)` of a duration, a period and a count; `max_digits(…, bound, index)` of a count; `DEFAULT_READ_REFUSAL`, the library's own | | |
| A refused write, as the caller's exception | `DateFormat.WriteRefusal` and its like: the read's methods, each handed the text the write would have written and never the value, but `length(format, constraint, count, bound)`, handed no text; and `unwritable(format, reason)`, of a value the form cannot spell; `throwing()`, the library's own | | `DateFormat.WriteRefusal` and its like: the read's methods, each handed the text the write would have written, or the caller's own to `write_str`, and never the value, but `length(fmt, constraint, count, bound)`, handed no text; and `unwritable(fmt, reason)`, of fields or an instant the form cannot spell, which `TimeFormat`'s has not; `DEFAULT_WRITE_REFUSAL`, the library's own | | |
| The refusal of a write for a length | `DurationConstraintException`, `PeriodConstraintException` and `EpochSecondsConstraintException`, as a read's: `constraint()`, `count()`, the code points of the text the write would have written, and `bound()` | | `SpanConstraintError` of a span and `DateTimeConstraintError` of a count, as a read's: `constraint`, `count`, the code points of the text the write would have written, and `bound` | | |

A write is refused where the format's read would refuse the text it would write, and for a value
the form cannot spell, a `DateTimeTextException`, a `SpanTextException` or an
`EpochSecondsTextException` through `unwritable`. A refused write leaves its sink and its array as
they were. A format has no `violation`: `isWritable` says whether a write would succeed, and a
refused write names the constraint to the `WriteRefusal`. The refusals are the library's exceptions
of A refusal, and a read's refusal is called by its reads alone: a `tryRead…` and `isValid` call
none. The Python's formats are the same, but that a write answers a `str`, with no sink or array,
and a value the form cannot spell is a `DateTimeTextError` or a `SpanTextError` through
`unwritable`; its `try_` reads and `is_valid` call no refusal.

The TypeScript's `main`, not released, makes a format with `dateFormat(options)`, `timeFormat`,
`dateTimeFormat`, `durationFormat`, `periodFormat` and `epochSecondsFormat`, whose options hold
`readRefusal` and `writeRefusal` beside the options of A parser with options, and a `RangeError`
for options that make none; `STANDARD_DATE_FORMAT` and its like are the formats of no option, and
`dateOptionViolations(options)` and its like give every reason that options make none. A format's
`options` are the options in force. It reads with `read`, `tryRead`, `readValue`, `tryReadValue`,
`readString`, `tryReadString` and `isValid`, each of a `string` or a `Uint8Array` and a `from` and
a `to`. A value function given to `readValue` or `tryReadValue` that answers `null` or `undefined`
makes either throw a `TypeError`. It writes with `write`, `writeParts` and `writeString`, each
answering a `string`, and asks `isWritable`, `isWritableParts` and `isWritableString`.
`DATE_READ_REFUSAL` and
`DATE_WRITE_REFUSAL` and their like are the library's own refusals.

The Go's `main`, not released, makes a format with `NewDateFormat(DateOptions{...})`,
`NewTimeFormat`, `NewDateTimeFormat`, `NewDurationFormat`, `NewPeriodFormat` and
`NewEpochSecondsFormat`, each with an `error` and a nil format for options that make none; the
options hold `ReadRefusal` and `WriteRefusal` beside those of A parser with options.
`StandardDate` and its like are the formats of no option, and each option has an accessor of its
name. A format reads with `Parse`, `TryParse`, `ParseString`, `TryParseString` and `Valid`, each of
a `string`, and with their `Range` forms, of a `string` and a `from` and a `to`, and their `Bytes`
forms, of a `[]byte` and a `from` and a `to`; `ParseDateValue(f, text, value)` and its like hand a
function of the caller's the fields. A span's format reads its count too, `ParseNanoseconds` and
`ParseMonths` and their like, and a count's its `int64`, `ParseSeconds`. It writes by appending to
a caller's `[]byte`, with `Append`, `AppendFields` and `AppendString`, and a span's and a count's
`AppendNanoseconds`, `AppendMonths` and `AppendSeconds`, and asks `Writable` and its like. The zero
format panics.

The Rust's `main`, not released, makes a format with `DateFormat::builder()`, the setters of A
parser with options and `build()`, a `Result` whose `Err` is a `BuildError`; `DateFormat::STANDARD`
and its like are the formats of no option, `const` items, and each option has an accessor of its
name. A format reads with `read`, `try_read`, `read_str`, `try_read_str`, `read_value`,
`try_read_value` and `is_valid`, each of anything that gives its bytes, a `str` or bytes that may be
no UTF-8; a span's format reads its count too, `read_i64` and `read_i32`. It writes to a caller's
`String` or `Vec<u8>`, the `Sink`, with `write`, `write_parts` and `write_str`, and asks
`is_writable`, `is_writable_parts` and `is_writable_str`. A refusal is the `Err` of each, of
`DateTimeParserError` or `SpanParserError`, whose variants are `Syntax`, `Length`, `Bound`,
`FractionDigits`, `Limit` and `Unwritable`; the Rust has no refusal of the caller's.

## A refusal

| Question                                  | Java                                                                   | TypeScript                                                              | Python | Go | Rust |
| ----------------------------------------- | ---------------------------------------------------------------------- | ----------------------------------------------------------------------- | --- | --- | --- |
| A text that is no date, time or date-time | `DateTimeSyntaxException`: `reason()`, `index()`                       | `DateTimeSyntaxError`, a `SyntaxError`: `reason`, `index`               | `DateTimeSyntaxError`: `reason`, `index` | `*SyntaxError` | `DateTimeParserError::Syntax` |
| Its reasons                               | `DateTimeSyntaxException.Reason`, but for `FRACTION_LENGTH`, a limit | the same names, as strings, but for `FRACTION_LENGTH`, a limit | the same names, as strings, whose type is `DateTimeReason`, but for `FRACTION_LENGTH`, a limit | `ReasonDigit` ... `ReasonOffsetMinute`, whose text is the suite's, but for `FRACTION_LENGTH`, a limit | `DateTimeReason`: `Digit` ... `OffsetMinute`, but for `FractionLength`, a limit |
| A text that is no duration or period      | `SpanSyntaxException`: `reason()`, `index()`                           | `SpanSyntaxError`, a `SyntaxError`: `reason`, `index`                   | `SpanSyntaxError`: `reason`, `index` | `*SyntaxError`, the same type | `SpanParserError::Syntax` |
| Its reasons                               | `SpanSyntaxException.Reason`, but for the three limits | the same names, as strings, but for the three limits | the same names, as strings, whose type is `SpanReason`, but for the three limits | `ReasonDigit` ... `ReasonEmpty`, of the one type `Reason`, whose text is the suite's, but for the three limits | `SpanReason`: `Digit` ... `Empty`, but for the three limits |
| A value the options refuse, or a text of a length they refuse | `DateConstraintException`: `constraint()`; and of each; `bound()` of each, a duration's or period's `minLength` or `maxLength`, and -1 for every other constraint. On the Java's `main`, not released, kept, and a refused write of a format raises them too; `bound()` is a `long`, the figure of the option broken where it is a whole number (The option it names), and a duration's, a period's and a count's refusal has `count()` | `DateConstraintError`, a `RangeError`: `constraint`; and of each        | `DateTimeConstraintError`, `SpanConstraintError`: `constraint`. On the Python's `main`, not released, kept, and a refused write of a format raises them too | `*ConstraintError` | `DateTimeParserError::Constraint`, `SpanParserError::Constraint` |
| The option it names                       | the option's name in upper case (`MIN`, `FRACTION_DIGITS`, `MAX_LENGTH`); `bound()`, the figure a length was held to, or -1 for every other constraint. On the Java's `main`, not released, `bound()` is a `long`, the figure of the option broken where it is a whole number: a length's, the `fractionDigits` of `FRACTION_DIGITS`, and a count of seconds' `MIN`, `EXCLUSIVE_MIN`, `MAX` or `EXCLUSIVE_MAX`, the option's or, where no bound of its side is set, the default's, -62167219200 or 253402300799; and -1 for a bound held in the value's own type, a date's, a time's, a date-time's, a duration's or a period's, `MULTIPLE_OF` among them. `count()` of `DurationConstraintException`, `PeriodConstraintException` and `EpochSecondsConstraintException` is the code points of the text a length was held to, of a read or of a write, or -1 for every other constraint | the same names, as strings: a `DateConstraint`, and of each; on a duration's and a period's error alone, `error.bound?`, a `number`: the figure a length was held to, absent for every other constraint | `error.constraint`, the same names, as strings, whose type is `Constraint`; `error.bound`, the figure a length was held to, an `int`, or `None` for every other constraint. On the Python's `main`, not released, `error.bound` is the figure of the option broken where it is a whole number: a length's, the `fraction_digits` of `FRACTION_DIGITS`, and a count of seconds' four bounds, the option's or the default's; and `None` for a bound held as a date, a time, a date-time, a duration or a period, and for `MULTIPLE_OF`. `error.count` too, the code points of the text a length was held to, of a read or of a write, the fourth of `args`, or `None` for every other constraint | `Constraint`, whose text is the field's name: `FractionDigits`; `Bound`, the figure a length was held to, or -1 for every other constraint | `constraint`, a `Constraint`: `FractionDigits`; `bound`, the figure a length was held to, an `Option<usize>`, `None` for every other constraint |
| The value it refused, or none where its length was refused | none: the refusal holds no value. A read with no option on the value gives it, and `parser.violation(value)` the option it breaks. On the Java's `main`, not released, a format has no `violation`: `isWritable(value)` of a format with the options says whether it breaks one, and a write of it names the constraint to the format's `WriteRefusal` | none: the refusal holds no value. A read with no option on the value gives it, and `parser.violation(value)` the option it breaks | none: the refusal holds no value. A read with no option on the value gives it, and `parser.violation(value)` the option it breaks. On the Python's `main`, not released, a format has no `violation`: `is_writable(value)` of a format with the options says whether it breaks one, and a write of it names the constraint to the format's `write_refusal` | none: the refusal holds no value. A read with no option on the value gives it, and `parser.Violation(value)` the option it breaks | none: the refusal holds no value. A read with no option on the value gives it, and `parser.violation(&value)` the option it breaks |
| A text past a limit: which, its figure, and where | `DateTimeLimitException`, `SpanLimitException`, each an `IllegalArgumentException` through its base: `limit()`, an `int` `bound()` of a date-time's and a `long` `bound()` of a span's, and `index()`, the tenth fraction digit of a time or date-time's, and the first digit of the component that passes it of a span's. On the Java's `main`, not released, kept, and the date-time's `bound()` is a `long` too | `DateTimeLimitError` and `SpanLimitError`, each a `RangeError`: `limit`, `bound` and `index?`; `bound` is a `number` of the date-time's and a `bigint` of the span's, since a span's can pass 2^53 - 1; `index` is absent where a limit names no place | `DateTimeLimitError`, `SpanLimitError`: `limit`, whose type is `Limit`; `bound`, an `int`; `index`, as the syntax error's | `*LimitError`, of all five formats: `Limit`, a `Limit`; `Bound`, an `int64`; `Index`, as `*SyntaxError`'s | `DateTimeParserError::Limit`, `SpanParserError::Limit`: `limit`, a `Limit`; `bound`, an `i64`; `index`, as `Syntax`'s |
| The three limits | `FRACTION_LENGTH`, of either, with bound 9; `MAGNITUDE`, of a span, with bound `Long.MAX_VALUE`; `MONTHS_RANGE`, of a period, with bound `Integer.MAX_VALUE` or `Integer.MIN_VALUE` by its sign | `'FRACTION_LENGTH'` of either, with bound 9 (9n of a span); `'MAGNITUDE'` of a span, with bound `2n**63n - 1n`; `'MONTHS_RANGE'` of a period, with bound `2n**31n - 1n` or `-(2n**31n)` by its sign | `FRACTION_LENGTH`, of either, and `MAGNITUDE` and `MONTHS_RANGE`, of a span, as strings | `LimitFractionLength`, `LimitMagnitude`, `LimitMonthsRange`, whose text is the suite's | `Limit`: `FractionLength`, `Magnitude`, `MonthsRange` |
| Every refusal of a parse | `DateTimeParserException` of a date, a time or a date-time, over `DateTimeSyntaxException`, `DateConstraintException`, `TimeConstraintException`, `DateTimeConstraintException` and `DateTimeLimitException`, and on the Java's `main`, not released, of a count of seconds too, over `EpochSecondsConstraintException` beside them; `SpanParserException` of a duration or a period, over `SpanSyntaxException`, `DurationConstraintException`, `PeriodConstraintException` and `SpanLimitException`; each sealed and abstract, an `IllegalArgumentException`, and a `switch` over it needs no default | `DateTimeParserError`, the type `DateTimeSyntaxError \| DateConstraintError \| TimeConstraintError \| DateTimeConstraintError \| DateTimeLimitError`, of a date, a time or a date-time, and `SpanParserError`, the type `SpanSyntaxError \| DurationConstraintError \| PeriodConstraintError \| SpanLimitError`, of a duration or a period; `isDateTimeParserError(e)` and `isSpanParserError(e)` are guards that stand for catching the base: `instanceof` narrows over a union, and a later minor version may add a kind, so a caller keeps a default arm | `DateTimeParserError` of a date, a time or a date-time, and `SpanParserError` of a duration or a period, each a `ValueError`: its syntax, constraint and limit errors, and no other. On the Python's `main`, not released, of a count of seconds too, beside a date's | `ParserError`, an interface that `*SyntaxError`, `*ConstraintError` and `*LimitError` alone implement, the target of `errors.As`; a type switch over it has a `default`, of all five formats | `DateTimeParserError` and `SpanParserError`, each the enum of `Syntax`, `Constraint` and `Limit`, `#[non_exhaustive]`, so a `match` on it has an arm for the rest |
| A refusal answered without raising, as data | the arguments of a `DateRefusal`'s `syntax` and `constraint`, and of each, every method required; of a duration and a period, `length` too, handed the figure as `bound`; a time, a date-time, a duration and a period have `limit(text, from, to, limit, bound, index)` too, with no default, and a date has none; `DateRefusal.of(syntax, constraint)` takes one function for each, `TimeRefusal.of(syntax, constraint, limit)` and `DateTimeRefusal.of` of the same three, `DurationRefusal.of(syntax, length, constraint, limit)` and `PeriodRefusal.of` of the four. On the Java's `main`, not released, `DateRefusal` to `PeriodRefusal` are removed: a format is built with a `ReadRefusal` and a `WriteRefusal`, each of which answers the exception to throw (A format) | `DateTimeSyntaxRefusal` or `SpanSyntaxRefusal`, and `DateConstraintRefusal` and of each; and a limit variant `{ limit, bound, index? }` of each, a `DateTimeLimitRefusal` and a `SpanLimitRefusal`; the constraint refusals have `bound?` | On the Python's `main`, not released, a format is made with a `read_refusal` and a `write_refusal`, each of which answers the exception to raise (A format) | | |
| A date, time or date-time with no text    | `DateTimeTextException`: `reason()`, `YEAR` or `OFFSET_SECONDS`. On the Java's `main`, not released, kept, and a format's write refuses through its `WriteRefusal`'s `unwritable` | `DateTimeTextError`, a `RangeError`: `reason`, `YEAR`                   | none: a `Date` has a text. On the Python's `main`, not released, `DateTimeTextError`, a `ValueError` and no refusal of a text: `reason`, `'YEAR'`, of a write of fields, through a format's `unwritable` | `*TextError`, whose `Reason` is a `TextReason`: `TextReasonYear`, `TextReasonOffsetRange` or `TextReasonOffsetSeconds` | none: a `Date` has a text |
| A duration or period with no text         | `SpanTextException`: `reason()`, `MAGNITUDE`, `DAYS` or `MONTHS_RANGE`. On the Java's `main`, not released, kept, through the same `unwritable` | `SpanTextError`, a `RangeError`: `reason`, `MAGNITUDE` or `MONTHS_RANGE` | none: a `Duration` and a `Period` have a text. On the Python's `main`, not released, `SpanTextError`, a `ValueError`: `reason`, `'MAGNITUDE'` or `'MONTHS_RANGE'`, of a span's `write_int` or `write_value`, through the same `unwritable` | `*TextError` of `TextReasonMagnitude`, of -2^63 alone | none: a `Duration` and a `Period` have a text |
| A count of seconds with no text           | on the Java's `main`, not released, `EpochSecondsTextException`: `reason()`, `FRACTION`, of an `Instant` with a fraction of a second | as proposed, `DateTimeTextError`, `'FRACTION'` | on the Python's `main`, not released, `DateTimeTextError`: `reason`, `'FRACTION'`, of an `EpochInstant` with a fraction of a second | as proposed, `*TextError` of `TextReasonFraction` | none: an `i64` has a text |

The reason and the index are the same in every port. The message and the detail are each port's own,
and the rule is that a refusal holds nothing of the text, in a message, a field or a cause.

Every refusal of a date, a time or a date-time is a `DateTimeParserError`, and of a duration or a
period a `SpanParserError`, each a `ValueError`, in the Python. In the Go the refusal of a text is a
`*SyntaxError` for all five formats, of an option a `*ConstraintError`, and of a limit a
`*LimitError`: each is a type of its own, which `errors.AsType` and `errors.As` find, and each is a
`ParserError`, an interface the three alone implement. In the Rust the three refusals of each are
the members of one enum, `DateTimeParserError` and `SpanParserError`. Each, with `DateTimeReason`,
`SpanReason`, `Constraint`, `Limit` and `RangeError`, is `#[non_exhaustive]`, so a `match` on one
has an arm for the rest. A later version may add a kind of refusal, as it may a reason, so a caller
of the Python, the Go or the Rust keeps a default arm. A limit's figure is the bound in the README's
list of limits on the side the value passed: nine digits, 2^63 - 1 nanoseconds, and 2^31 - 1 or
-2^31 months. A duration or a period refused when it is written, in the two rows above, is no
refusal of a parse, and keeps its type. In each port's 1.0.0, `bound` is the figure of `MIN_LENGTH`
or `MAX_LENGTH` alone, and none for every other constraint, `FRACTION_DIGITS` and the value's bounds
among them.

On the `main` of every port, not released, a constraint refusal's bound is the figure of the option
broken wherever that figure is a whole number, of a read and of a write (ltr8-io-standards
`docs/limits.md`, What a port answers): a length's; the `fraction_digits` of a time, a date-time or
a duration; and a count of seconds' `min`, `exclusive_min`, `max` or `exclusive_max`, the option's
or, where no bound of its side is set, the default's, -62167219200 or 253402300799. A bound held in
the value's own type, of a date, a time, a date-time, a duration or a period, `multiple_of` among
them, has none: -1 in the Java and the Go, absent in the TypeScript and `None` in the Python. Each
hook of a caller's refusal is handed the same figure, and the count stays a length's alone. The
Java has it by ltr8-io/ltr8-datetime-java#29, the TypeScript by ltr8-io/ltr8-datetime-typescript#27,
the Python by ltr8-io/ltr8-datetime-python#20 and the Go, as `ConstraintError.Bound`, by
ltr8-io/ltr8-datetime-go#20. The TypeScript's `TimeConstraintError`, `DateTimeConstraintError` and
`DateConstraintError` take an optional third argument, `bound`, which a date's error never holds.
The Rust's refusal holds each bound in its own type and takes no caller's refusal: `Length` holds
the count and the bound, `FractionDigits { bound }` the `fraction_digits`, and `Bound { constraint,
bound }` the option itself, a `DateTimeBound` or a `SpanBound`, whose `EpochSeconds` is a count of
seconds' `i64`, the default's where no bound of its side is set.

Every library's own refusal for a length carries its count beside its bound: the code points of the
text it was held to, of a read and of a write. The owner's words, to the manager's recommendation
"Carry it: every library's own length refusal should hold the count, alongside the bound it already
holds": "yes.. agree." The Java's `main`, not released, carries it, as `count()` of
`DurationConstraintException`, `PeriodConstraintException` and `EpochSecondsConstraintException`
(ltr8-io/ltr8-datetime-java#26). The Python's `main`, not released, carries it too, as `count` of
`DateTimeConstraintError` and `SpanConstraintError`, the fourth of their `args`
(ltr8-io/ltr8-datetime-python#13). The `main` of the TypeScript, the Go and the Rust, not released,
carries it too, and no port declares `count` (`docs/differences.md`, Capability declarations).

## An offset of zero

**The contract reads `Z` as RFC 9557 does, and takes RFC 3339's reading as an option.** A trailing
`Z` has two meanings in the two texts, so the meaning is a setting of the parser, and the default is
the later text's. [ltr8-datetime#24](https://github.com/ltr8-io/ltr8-datetime/issues/24) records
the decision.

RFC 3339 section 4.3, as first written, gives `-00:00` to a time known in UTC whose local offset is
not known: "This differs semantically from an offset of "Z" or "+00:00", which imply that UTC is the
preferred reference point for the specified time."

[RFC 9557 section 2.2](https://www.rfc-editor.org/rfc/rfc9557#section-2.2) revises that section:
"If the time in UTC is known, but the offset to local time is unknown, this can be represented with
an offset of "Z"." The revised text "differs semantically from an offset of +00:00, which implies
that UTC is the preferred reference point for the specified time." Section 2.3 says that the
semantics of `+00:00` is not updated, that the specification "does not formally deprecate"
`-00:00`, which ISO 8601 does not allow, and that "the local offset Z should now be used in its
place".

| Text | RFC 3339 as first written | As RFC 9557 revises it |
|---|---|---|
| `+00:00` | UTC is preferred | UTC is preferred |
| `Z` | UTC is preferred | the local offset is not known |
| `-00:00` | the local offset is not known | the local offset is not known |

The instant is the same in all six, and so is every order and every answer of a bound.

**The value.** The offset of a time or a date-time is a known number of minutes, 0 included, or the
unknown offset. The fields of a value are as they were: `offset_minutes`, which is 0 for the
unknown offset, and `unknown_offset`.

**The option.** `z_reading` is an option of the parser of a time and of a date-time, with two
values, one for each text.

| Value | `Z`, `z` | `+00:00` | `-00:00` |
|---|---|---|---|
| `rfc9557`, the default | the unknown offset | a known 0 | the unknown offset |
| `rfc3339` | a known 0 | a known 0 | the unknown offset |

`-00:00` is read as the unknown offset under both, and no setting refuses a text.

**The writer.** The writer takes the same option, and the value does not keep it. Under `rfc9557`
the unknown offset is written `Z` and a known 0 `+00:00`. Under `rfc3339` a known 0 is written `Z`
and the unknown offset `-00:00`. A value read and written under one setting gives back the meaning
of its text: `Z` is written `Z` under `rfc9557`, `+00:00` is written `+00:00`, and `-00:00` is
written `Z`, which says what it said; under `rfc3339`, `Z` and `+00:00` are written `Z`, and
`-00:00` is written `-00:00`. A caller who reads under one setting and writes under the other
changes what the text says, and so passes the parser's setting to the writer. A writer that takes no
argument (`str`, `Display`, `String()`) writes under the default. Each type has one writer in each
port, so the option is an argument of it and not a second writer for each reading.

**What follows from the default.** `Z` and `+00:00` are two values, and `==` tells them apart;
`Z` and `-00:00` are one. Under `rfc3339` it is the other way. Almost every date-time in use ends in
`Z`, so under the default almost every value read holds the unknown offset.

**Making a value from a host's value** is one rule for every port that has such a constructor, and
no setting changes it. The family chooses the interpretation, and each host's type holds what it
can.

- A host value that is a bare instant, with no offset or zone, is the unknown offset: a Java
  `Instant`, a JavaScript `Date`, epoch milliseconds.
- A host value that names an offset other than 0 is a known offset. A 0 is known where the host's
  value tells it from the unknown offset, as a Go `time.Time` in `time.UTC` or in another fixed
  zone does against `UnknownOffset()`. Where the host's value cannot, the 0 is the caller's to say,
  below.
- The Go library's location for the unknown offset, `UnknownOffset()`, is the unknown offset.

**A zero offset of a host value that holds no mark** is the caller's to say. Where a port writes,
or converts from, a host value that cannot carry the unknown-offset mark and whose offset is 0, the
caller says whether that 0 is a known 0 or the unknown offset. There is no default: the writer or
the conversion takes the choice as a required argument or setting, and the library decides it
neither way. The JDK's `OffsetDateTime` and `OffsetTime` at offset 0 and a Python `time` or
`datetime` whose offset is 0 are such values: `timezone.utc`, `timezone(timedelta(0))` and a
`ZoneInfo` at 0 among them. Exempt are values that carry the mark (the library's own types in
the TypeScript, the Python and the Rust; the Go's `UnknownOffset()` against `time.UTC`) and values
that name no offset, a bare instant, which stays the unknown offset.

Of the ports, the Python converts from a host's `time` and `datetime` (`from_time`,
`from_datetime`), which hold no mark: a zero offset takes the caller's choice, as above. The Go's
value is the `time.Time` itself, and the Java's are the JDK's. The Java's 1.0.0 has no member that
makes a date-time of an `Instant` or writes one as a date-time: a caller writes one as
`DateTimes.text(instant.atOffset(ZoneOffset.UTC), ZeroOffset.UNKNOWN)`, which gives `Z`, as its
`CHANGELOG.md` says under 1.0.0. Its `main`, not released, reads one by `DateTimeFormat`'s
`readInstant` and writes one by its `write(sink, Instant)`, at UTC at the format's `zeroOffset()`,
so `STANDARD` gives `Z` (A format). Its `EpochSeconds.text(Instant)`, on its `main`, writes an
`Instant` as a count of seconds (A count of seconds). The TypeScript has no conversion from a
`Date`, and the Rust's standard library has no type for one; a conversion added later follows the
rule. The case format states a value by its fields, so no case states this rule.

**The names** are in the tables Reading and writing and A parser with options, and a cell is
changed in the same change as the port.

**The Go's `time.Time`** holds the mark as its location, by its pointer. Under `rfc9557`, `Z`, `z`
and `-00:00` read as `UnknownOffset()`, and `+00:00` as `time.UTC`. Under `rfc3339`, `Z`, `z` and
`+00:00` read as `time.UTC`, and `-00:00` as `UnknownOffset()`. The writer takes the location as the
mark: `UnknownOffset()` is the unknown offset, written `Z` under `rfc9557` and `-00:00` under
`rfc3339`. `time.UTC`, which names UTC, and every other location of offset zero are a known 0,
written `+00:00` under `rfc9557` and `Z` under `rfc3339`, so a caller's `time.Now().UTC()` is
written `+00:00` by default. [`docs/differences.md`](differences.md) lists what a caller sees.

## A count of seconds

The format `epoch-seconds` is a count of seconds from 1970-01-01T00:00:00Z, leap seconds not
counted, as POSIX counts them, read from `["-"] 1*DIGIT` and written back. POSIX leaves a negative
count undefined (XBD section 4.19): "If the year is <1970 or the value is negative, the relationship
is undefined." A negative count, back to year 0000, is read as RFC 9651 section 3.3.7 reads one:
"Dates have a data model that is similar to Integers, representing a (possibly negative) delta in
seconds from 1970-01-01T00:00:00Z, excluding leap seconds." It is
[ltr8-datetime#58](https://github.com/ltr8-io/ltr8-datetime/issues/58)'s, for RFC 9651's Date, whose
library is to read it through this one. The suite holds its cases
([`conformance/cases/README.md`](../conformance/cases/README.md), A count of seconds). Every port
has it on its `main`, not released, with the bound on the digits, and reads the suite at this
repository's `0f21483`, declaring neither `epoch_seconds` nor `max_digits`; the Rust declares
`FRACTION`. The Python's names below are those of its `main`. The Java's names below are those its
`main` had before ltr8-io/ltr8-datetime-java#25, never released, and each cell says what became of
them on its `main`, where `EpochSecondsFormat` reads and writes a count (A format). Its own choices
are stated as its own. The names of the TypeScript, the Go and the Rust below are those proposed
before their formats, and are not their `main`'s: on each one's `main`, `epochSecondsFormat`,
`NewEpochSecondsFormat` or `EpochSecondsFormat` reads and writes a count (A format). A cell is
changed in the same change as its port.

### What is ruled

The owner, 2026-12-22, of the reader: "ltr8-number should have an option for accepting leading
zeros. and datetime should have a epoch seconds reader. So its also a question of providing lenient
options to parsers."

The owner, 2026-12-22, of every option of the family: "I accept the allow_ vs refuse_ naming. I
also agree they become syntax refusals."

The owner, 2026-12-22, of the issue's seven points: "I think the parser needs to be able to return
text,long, and the localised language anser like java.time.Instant. The other proposals look good."

The words are terse. This is the reading of them that the issue's comment of the same day gives,
and the suite is written to it:

- **Point 4 changes.** The parser gives three answers, and not the host's type alone: the text; the
  count of seconds as the host's integer, a `long` in the Java; and the host language's own type for
  an instant, `java.time.Instant` in the Java.
- **Points 1, 2, 3, 5, 6 and 7 stand as proposed.**
  1. The format `epoch-seconds`: a count of seconds from 1970-01-01T00:00:00Z, leap seconds not
     counted. Its text is `["-"] 1*DIGIT`: no `+`, no fraction, no exponent, and no leading zero
     unless the option is set. `-0` is 0. Its digits are read by this library, and not through
     ltr8-number.
  2. Its parser's options, on a builder as the other formats' are: `allow_leading_zeros`, off unless
     set; `min`, `exclusive_min`, `max` and `exclusive_max`, each a count of seconds; `min_length`
     and `max_length`, as a duration's, 64 unless set and 512 at most.
  3. Its range unless set: the years 0000 to 9999, -62,167,219,200 to 253,402,300,799. A bound a
     caller sets may reach ±999,999,999,999,999, and a bound past it makes no parser.
  5. Its refusals: syntax, `DIGIT`, at the place a digit is wanted: the empty text at 0, `-` at 1,
     `-x` at 1, `+1` at 0, `1.5` at 1, and `007` at 1 where `allow_leading_zeros` is off. The
     constraints `MIN`, `EXCLUSIVE_MIN`, `MAX`, `EXCLUSIVE_MAX`, `MIN_LENGTH` and `MAX_LENGTH`, the
     lengths with their figure. No limit.
  6. Its writer: `-` and digits, no leading zero. A value with a fraction of a second is refused, by
     a reason of `DateTimeTextException` and its like, and not cut.
  7. No fraction is read.

The owner, 2026-12-22, of a bound on the digits: "\"ltr8-datetime: a digit bound for the Date.\"
agree.. don't put a dependency on ltr8-number though." The words in the inner quotation marks are
the heading the point was put to the owner under: RFC 9651 allows a Date at most 15 digits (section
4.2.4, counting leading zeros and not the sign), and no option of this format said so, since
`max_length` counts the sign. So, as the issue's comment of the same day reads it:

- This format has a bound on its digits as written, an option unset unless given.
- ltr8-datetime does not depend on ltr8-number for it. The library reads and counts its own digits,
  as point 1 already has it.

Not ruled: the option's name, its range and its refusal. The suite proposes each below, and its
family `epoch-seconds-digits` is written to the proposals
([`conformance/cases/README.md`](../conformance/cases/README.md), A count of seconds, The bound on
the digits). The Java's `maxDigits`, on its `main`, not released, is built to them, and settles
none of them.

### What awaits a ruling

Each of these is the suite's reading where the words do not reach. Each that moves an answer is a
row of the suite's table of choices, which names every case the other reading would answer
otherwise ([`conformance/cases/README.md`](../conformance/cases/README.md), The choices).

Three readings the issue or the library settle, and are no row: the length is judged, then the form,
then the bounds, as the suite orders every format (The options) and the issue reads the lengths "as
a duration's"; a count is read from octets, as every format is, which the contract makes optional;
and a bound past the widest is past it by its own figure, an exclusive one among them, since the
issue says "a bound past it makes no parser".

**The bound on the digits.** These are proposed, each awaiting a ruling:

- **The name: `max_digits`.** A bound keeps the name of what it holds (ltr8-io-standards
  `docs/project-model.md`, Options). ltr8-io/ltr8-number#72 names its bound on the same thing, a
  number's digits before any point, `max_integer_digits`, beside `max_decimal_integer_digits` and
  `max_fraction_digits`, where a number has digits of three kinds. A count has digits of one kind,
  so `max_digits` names all it holds, and `integer` would tell nothing apart. `fraction_digits`, of
  a time, a date-time and a duration, judges the value and not the text, and so is no precedent for
  either. *Against it:* were a count to read a fraction one day (point 7 reads none now, and RFC
  7519's NumericDate may hold one), `max_digits` would read as every digit, the fraction's among
  them, and a caller of both libraries would meet two names for one bound. No case turns on the
  name, which is the key of the cases' options.
- **What is counted.** Every digit written, leading zeros among them, and not the sign, as RFC 9651
  section 4.2.4's step 7.5 counts: "If type is "integer" and input_number contains more than 15
  characters, fail parsing." `0000000000000001` is sixteen. This is the ruling's "as written", the
  point as it was put to the owner, and so it is no row of The choices. 35 cases rest on it, which a
  count of the significant digits alone would answer otherwise, among them
  `epoch-seconds-digits.figure.4` and `.5`, `07` and `-07` under a bound of 1 with
  `allow_leading_zeros`, and `epoch-seconds-digits.rfc9651.45` and `.46`, `0000000000000001` under
  RFC 9651's settings, each refused for `DIGIT` at the second digit or the sixteenth.
- **The refusal.** Syntax, by the family's rule for a bound on a run the grammar reads, at the first
  digit past the bound, with the format's one reason, `DIGIT`, and no new reason, as the owner ruled
  for ltr8-number ("3. agree character." on ltr8-io/ltr8-number#72, of `CHARACTER`): under 15,
  sixteen digits are refused at 15, and sixteen with a sign at 16. *Against it,* and this is the
  strongest reason: point 5 gives `DIGIT` "at the place a digit is wanted", which reads oddly of a
  digit too many, as it reads oddly of a leading zero. The other is a reason of the bound's own,
  which is not proposed.
- **The range.** 1 to 512, the greatest `max_length`, where ltr8-io/ltr8-number#72 has 1 to 1,024,
  eight times its default length; 0, a negative figure and one above 512 make no parser. A bound
  above the `max_length` in force is one no text reaches. It makes a parser, as the suite reads it,
  which the bound never refuses; the other reading makes none, as a `min_length` above `max_length`
  makes none. A bound equal to it makes a parser under either reading. Options that admit no count
  with it, as a `max_digits` of 1 and a `min_length` of 3 do, make a parser that refuses every text,
  as the suite reads every option that admits nothing.
- **Its place among the judgements.** The length, then the form, then the bounds, is settled. The
  bound is of the form, so a text both a length and the bound would refuse is refused for the
  length, `min_length` or `max_length`, and a count both the bound and `max` would refuse is refused
  for `DIGIT`. Where `allow_leading_zeros` is unset, a leading zero is refused at the digit after
  it, never after the bound's place, and where the two meet, `00` under a bound of 1, they are one
  answer, `DIGIT` at 1.
- **RFC 9651's setting.** `allow_leading_zeros`, `max_digits` 15, and the widest bounds, `min`
  -999999999999999 and `max` 999999999999999, which fifteen digits never pass. The default range
  holds the years 1 to 9999 that RFC 9651 section 3.3.7 requires, and refuses the rest, which the
  working group's tests allow. The suite holds both settings over the working group's `date.json`.

| Point | The suite's reading | The other | Cases |
|---|---|---|---:|
| The text answer | the count's canonical text, the one the writer writes: `007` read with `allow_leading_zeros` is `7`, and `-0` is `0` | the text as it was read | 85 |
| The default range beside a bound | a bound set on a side, inclusive or exclusive, replaces that side's default, as the library allows one bound a side | the default `min` holds until `min` is set, and `max` until `max` is | 63 |
| A bound and the other side's default | compared when the parser is made, as `min_length` is with `max_length` "set or by default": a `min` past 253,402,300,799 alone makes no parser | compared with each other alone, so that such a parser refuses every text | 4 |
| The conversion to a date-time | point 4 proposes it, for a count in the years 0000 to 9999, as a date-time of the unknown offset, and the owner's words on point 4 do not speak of it; it stays, as a function | none | 31 |
| The other ports' answers | the tables below | | 0 |
| A bound's type | an integer, a count of seconds, where every other format's bound is a text of it | | 0 |
| The writer's reason | `FRACTION` | | 0 |
| The digit bound's name | `max_digits` | `max_integer_digits`, as [ltr8-number#72](https://github.com/ltr8-io/ltr8-number/issues/72) names a number's | 0 |
| The digit bound's refusal | `DIGIT` at the first digit past it, and of a write past it `DIGIT` with no index | a reason of the bound's own | 109 |
| The digit bound's range | 1 to 512, the greatest `max_length` | 1 to 1,024, as ltr8-number#72's | 3 |
| A digit bound above the length in force | makes a parser, which the bound never refuses | makes no parser, as a `min_length` above `max_length` | 18 |
| The Python's instant | `EpochInstant`, the port's own (The three answers) | | 0 |
| The TypeScript's writer | it reads an `EpochInstant`'s `epochNanoseconds`, a `bigint`, exact for every count: `epochMilliseconds` is a `number`, inexact past 2^53 - 1 milliseconds, and a case writes 9,007,199,254,740,991 seconds | | 0 |
| The Python's writer | on its `main`, not released, `write(seconds)` takes an `int`, and `write_epoch_instant(instant)` an `EpochInstant`, whose fraction it refuses with `DateTimeTextError`, `'FRACTION'` | an `int` alone, which holds no fraction | 0 |
| The Rust's text | `EpochSecondsText`, of 16 bytes, holds the canonical text alone, and so rests on the text answer's row: the text as read, with leading zeros, may run to 512 code points | | 0 |

### The three answers, and the conversion

A bare instant is the unknown offset (An offset of zero), so the conversion of a count to a
date-time answers the unknown offset in every port. A count the conversion is given outside the
years 0000 to 9999 is no case of the suite. The Java's and the Python's columns are their `main`'s,
not released, and the other three were proposed; the Rust's text, on its `main`, is the `&str` of
`read_str`, the text as given, and a write to a caller's `String` or `Vec<u8>`.

| Answer | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| The count | `long` | `number`, which holds every count a parser admits exactly, since ±999,999,999,999,999 is below 2^53 | `int` | `int64` | `i64` |
| The text | `String` | `string` | `str` | `string` | `EpochSecondsText`, `Display` and `as_str()`, of 16 bytes on the stack, since the crate allocates nothing and the longest text written is `-999999999999999` |
| The instant | `java.time.Instant`, which holds -31,557,014,167,219,200 to 31,556,889,864,403,199 seconds | `EpochInstant`, the library's own, as `dateTimeInstant` answers: a `Date` and a `Temporal.Instant` hold ±8.64 × 10^12 seconds, less than the widest bounds, and Node 24 has no `Temporal` | `EpochInstant`, the port's own, as `Duration` is: `@final`, immutable and hashable, a signed count of nanoseconds from the epoch, an `int` of any size, with `epoch_seconds`, toward the past, and `nanosecond`, and `to_datetime` and `from_datetime`, which refuse what a `datetime` cannot hold, as `Duration.to_timedelta` does: a `datetime` begins at year 1, and the default range at 0000 | `time.Time` in `UnknownOffset()`, which holds far more than the range | none: `core` has no type for one, and `std::time::SystemTime` is `std`'s, of a range that is the platform's; the count is the instant |
| A date-time of a count, in the years 0000 to 9999 | `OffsetDateTime` at `ZoneOffset.UTC`, which a caller writes with `ZeroOffset.UNKNOWN`, the default `zeroOffset` of a `DateTimeFormat` on the Java's `main`. Outside those years it answers the JDK's date-time of that year, which a `DateTimeFormat`'s write refuses for `YEAR`, and it throws the JDK's `DateTimeException` only past the years an `OffsetDateTime` holds, which no count a parser admits reaches | `OffsetDateTime` with `unknownOffset` | `OffsetDateTime` of the unknown offset | the `time.Time` itself | `OffsetDateTime` of the unknown offset |

### The names

| Question | Java | TypeScript | Python | Go | Rust |
| --- | --- | --- | --- | --- | --- |
| A count from its text, raising a refusal: the instant, the count, the text | `EpochSeconds.parse(text)` → `Instant`, `parseLong(text)` → `long`, `parseText(text)` → `String`. On the Java's `main`, not released, removed: `EpochSecondsFormat.STANDARD.readInstant(text)` and `readLong(text)`, and, for the text, `EpochSeconds.text` of `readLong(text)`, the canonical text; a format's `readString(text)` answers the text as given | `parseEpochSeconds(text)`, `parseEpochSecondsCount(text)`, `parseEpochSecondsText(text)` | `EpochSecondsFormat.STANDARD.read_epoch_instant(text)` → `EpochInstant`, `read(text)` → `int`, and, for the text, `write` of `read(text)`, the canonical text; a format's `read_str(text)` answers the text as given | `ParseEpochSeconds(text)`, `ParseEpochSecondsCount(text)`, `ParseEpochSecondsText(text)`, each with an `error` | `EpochSeconds::parse(text)` and `EpochSeconds::parse_text(text)`, each a `Result` |
| Or nothing where it is refused, and whether it is one | `tryParse` → `Optional<Instant>`, `tryParseLong` → `OptionalLong`, `tryParseText` → `Optional<String>`, `isValid`. On the Java's `main`, not released, removed: a format's `tryReadInstant`, `tryReadLong` and `tryReadString`, and `isValid` | `tryParseEpochSeconds` and its like, `isValidEpochSeconds` | a format's `try_read_epoch_instant`, `try_read` and `try_read_str`, each `None` where it refuses, and `is_valid` | `ValidEpochSeconds(text)` | `.ok()`, `EpochSeconds::is_valid(text)` |
| Octets and a range | `(byte[], from, to)` of `parse`, `parseLong`, `parseText` and `isValid`; `(text, from, to)` of each read, the `tryParse` forms among them. On the Java's `main`, not released, the same two forms of every read of a format, its `tryRead…` among them | every read takes `string \| Uint8Array` | a `str` or octets, `bytes`, a `bytearray` or a `memoryview`, and `pos` and `endpos`, of every read of a format | a `string` and its slice | a `str` or bytes, and its slice |
| A parser | `EpochSeconds.parser()` → `EpochSecondsParser.Builder<Instant>`, `reading(EpochSecondsValue, EpochSecondsRefusal)` → a `Builder<U>`, `build()` → `EpochSecondsParser<T>`, whose `parse`, `parseLong` and `parseText` and their `tryParse` forms and `isValid` are the reads above; `EpochSecondsParser.ANY`, the parser of no option; `IllegalArgumentException` from `build()` for options that make no parser. On the Java's `main`, not released, removed: `EpochSecondsFormat.builder()`, the options, `readRefusal(r)`, `writeRefusal(w)`, `build()` → `EpochSecondsFormat`; `EpochSecondsFormat.STANDARD`, the format of no option; the same `IllegalArgumentException` from `build()` (A format) | `epochSecondsParser(options)` | `EpochSecondsFormat(...)`, each option by keyword, with `read_refusal=` and `write_refusal=`; `EpochSecondsFormat.STANDARD`, the format of no option; a `ValueError`, or a `TypeError` for a wrong type, for options that make none (A format) | `NewEpochSecondsParser(EpochSecondsOptions{...})`, and an `error` | `EpochSecondsParser::builder()`, `.build()`, a `Result` |
| Its options | `allowLeadingZeros(boolean)`, `min(long)`, `exclusiveMin(long)`, `max(long)`, `exclusiveMax(long)`, `minLength(int)`, `maxLength(int)`. On the Java's `main`, not released, the same of `EpochSecondsFormat.Builder`, but `minLength(long)` and `maxLength(long)` | `allowLeadingZeros`, `min`, `exclusiveMin`, `max`, `exclusiveMax`, `minLength`, `maxLength`, the bounds a `number` | `allow_leading_zeros`, a `bool`, `False` unless set; `min`, `exclusive_min`, `max`, `exclusive_max`, `min_length`, `max_length`, the bounds an `int`; each by keyword | `AllowLeadingZeros`, a `bool`; `Min`, `ExclusiveMin`, `Max`, `ExclusiveMax`, each a `*int64`; `MinLength`, `MaxLength` | `allow_leading_zeros(bool)`, `min(i64)` and its like, `min_length(n)`, `max_length(n)` |
| The bound on the digits, proposed | `maxDigits(int)` on the builder, unset unless given, and `maxDigits()` of the parser, an `OptionalInt`, empty where unset. On the Java's `main`, not released, `maxDigits(long)` on `EpochSecondsFormat.Builder`, and `maxDigits()` of the format, an `OptionalLong`, built to the proposals | `maxDigits`, a `number` | `max_digits`, an `int`, by keyword, 1 to 512, built to the proposals | `MaxDigits`, a `*int`, so that 0 is a figure set and refused | `max_digits(n)`, `n` a `usize`, as `max_length(n)`'s: it cannot be given -1, the one figure below zero the cases state for it, in `epoch-seconds-digits.refused.2`, and the reader passes that case as the contract's section The options says |
| The options as set | `allowLeadingZeros()`, `minLength()`, `maxLength()`, `maxDigits()`; `min()`, `exclusiveMin()`, `max()`, `exclusiveMax()`, each an `OptionalLong`. The Java's own choice: `min()` and `max()` answer the default, -62167219200 and 253402300799, where no bound of their side is set, and are empty where the exclusive bound of their side is, where the other formats' accessors answer empty where unset. On the Java's `main`, not released, the same of a format, whose `minLength()` and `maxLength()` answer a `long` | not proposed | a property of each option's name: `allow_leading_zeros`; `min_length` and `max_length`, 0 and 64 unless set; `max_digits`, `None` where unset; `min`, `exclusive_min`, `max`, `exclusive_max`, where `min` and `max` answer the default, -62167219200 and 253402300799, where no bound of their side is set, and `None` where the exclusive bound of their side is, as the Java's | not proposed | not proposed |
| The option a count breaks | `violation(long)`. On the Java's `main`, not released, removed, and a format has none: `isWritable(long)` says whether a write would succeed, and a refused write names the constraint to the format's `WriteRefusal` | `violation(seconds)` | none: `is_writable(seconds)` says whether a write would succeed, and a refused write names the constraint to the format's `write_refusal` | `Violation(seconds)` | `violation(seconds)` |
| Why and where a count is refused, without raising | a parser built `reading(value, refusal)`, whose `parse` answers what the `EpochSecondsRefusal` returns: its `syntax`, its `length`, handed the figure as `bound`, and its `constraint`, handed the parser and the count, each required, and no `limit`; `EpochSecondsRefusal.of(syntax, length, constraint)` and `throwing()`. The Java's own choices: `parse` alone answers through it, and `parseLong` and `parseText` throw the library's refusals whatever refusal the parser was built with, since that refusal answers a `T`; and a text of more digits than any bound reaches is handed to `constraint` as ±10^16, the nearest count past every bound, of its sign. On the Java's `main`, not released, `EpochSecondsRefusal` and these choices are removed: a format is built with a `ReadRefusal`, of `syntax`, `maxDigits`, `length`, handed the count and the bound, and `bound`, handed the bound broken, and a `WriteRefusal` of the same and `unwritable`; every read of a format calls its `ReadRefusal`, and the `tryRead…` forms and `isValid` call none (A format) | not proposed | a format made with a `read_refusal`, of `syntax`, `max_digits`, handed the bound and the index of the first digit past it, `length`, handed the count and the bound, and `bound`, handed the bound broken, and a `write_refusal` of the same and `unwritable`; every read of a format calls its `read_refusal`, and the `try_` reads and `is_valid` call none (A format) | not proposed | not proposed |
| A text that is no count | `DateTimeSyntaxException`, `DIGIT` | `DateTimeSyntaxError`, `'DIGIT'` | `DateTimeSyntaxError`, `"DIGIT"` | `*SyntaxError`, `ReasonDigit` | `DateTimeParserError::Syntax`, `DateTimeReason::Digit` |
| A count the options refuse | `EpochSecondsConstraintException`, final, under `DateTimeParserException`: `constraint()`, `MIN` ... `MAX_LENGTH`, and `bound()` of a length, -1 for a bound on the count. The Java's own choice: it is a new kind the sealed `DateTimeParserException` permits, and not a sealed base of the count's own, so a caller's `switch` over `DateTimeParserException` with no `default` stops compiling until it has the arm. On the Java's `main`, not released, `bound()` of a bound on the count is its count of seconds, the option's or, where no bound of its side is set, the default's, and it has `count()` too, the code points of the text a length was held to, of a read or of a write, and -1 for a bound on the count; no caller of 1.0.0's parsers compiles against it, since they are removed | `EpochSecondsConstraintError` | `DateTimeConstraintError`: `constraint`; `bound`, of a length its figure and of a bound on the count its count of seconds, the option's or the default's; and `count` of a length, `None` of a bound on the count | `*ConstraintError` | `DateTimeParserError::Constraint` |
| The text of a count | `EpochSeconds.text(long)`, `EpochSeconds.writeText(long, byte[], offset)`, and `EpochSeconds.text(Instant)`, which refuses a fraction with `EpochSecondsTextException`, `FRACTION` (A count of seconds with no text). The rule: a write of no option writes as the format of no option, so a count past the default range, -62,167,219,200 to 253,402,300,799, is refused for `MIN` or `MAX`, as `epoch-seconds-writing.written.9` to `.14`, `.17` and `.18` state. On the Java's `main`, not released, the three are kept and follow it since ltr8-io/ltr8-datetime-java#26, writing as `EpochSecondsFormat.STANDARD` does; a format's `write(sink, long)`, `write(sink, Instant)` and `write(destination, offset, long)` write under its options (A format) | `epochSecondsText(seconds)`, and of an `EpochInstant`, which refuses a fraction with `DateTimeTextError`, `'FRACTION'` | a format's `write(seconds)`, of an `int`, `write_epoch_instant(instant)`, which refuses a fraction with `DateTimeTextError`, `'FRACTION'`, `write_value(seconds)` and `write_str(text)`, each under the format's options; `EpochSecondsFormat.STANDARD` refuses a count past the default range for `MIN` or `MAX` | `EpochSecondsText(seconds)`, of an `int64`, and `EpochSecondsTimeText(t)`, which refuses a fraction with a `*TextError` of `TextReasonFraction` | `EpochSecondsText::from(seconds)`, of an `i64` |
| A date-time of a count | `EpochSeconds.dateTime(long)` → `OffsetDateTime`, which serves as an `EpochSecondsValue`, so a parser may be built `reading` `EpochSeconds::dateTime`. On the Java's `main`, not released, kept, and given to a format's `readValue` | `epochSecondsDateTime(seconds)` | `OffsetDateTime.from_epoch_seconds(seconds)` | `ParseEpochSeconds` answers one | `OffsetDateTime::from_epoch_seconds(seconds)`, a `Result` |

The Rust's `main`, not released, writes an integer alone, which holds no fraction, and so declares
that it lacks the capability `FRACTION`: its `EpochSecondsFormat::write` takes an `i64`. The Java
also writes an instant, on its `main`, not released, and so do the Python, by
`write_epoch_instant`, the TypeScript, of an `EpochInstant`, and the Go, by `Append` of a
`time.Time`, each on its `main`, not released: each holds nanoseconds, and each writer refuses one
with a fraction.

## What the host answers

Python and Rust have types of the library's own throughout. Go has `time.Time` for a date-time and
`time.Duration` for a duration, and types of the library's own for a date, a time with its offset
and a period.

**What the host answers rightly, and what it does not**, is in the table. Rust's standard library
reads and writes none of the five.

The texts asked are those of the suite's cases of each format that hold `input` and state no option,
each text counted once. That leaves out the cases of `octets`, those of a lone surrogate, whose
`input` is an array of code points, and those of `value`.
`python3 conformance/tools/host_answers.py` counts them and asks the Python that runs it. It was run
with Python 3.11.4, 3.11.18 and 3.15.3, and 3.11.18 answers as 3.11.4 does. The Go port's
`host_test.go` asks Go's `time` of the same texts and asserts each figure of the Go's column:
`go test -run 'TestWhatTimeParseReads|TestWhatFormatWrites|TestWhatParseDurationReads'` in that
repository, with Go 1.27.5.

| Question | Python, `datetime` | Go, `time` |
| --- | --- | --- |
| A date read: 259 accepted, 423 refused | `date.fromisoformat` refuses the four of year 0000. It takes four of those refused, which are ISO 8601's: `20260131`, `2026-W05-6`, `2026W056` and `2026-W05` | `time.Parse(time.DateOnly, text)` is right for all |
| A time read: 153 accepted, 654 refused | `time.fromisoformat` takes 57 of those refused in 3.11 and 34 in 3.15. Both take a time cut short or with no offset (`12:34`, `12:00:00`), a leading `T`, ten fraction digits or more, the basic forms (`123456Z`, `1234Z`, `12Z`), a comma for the point, offsets of other shapes (`+05`, `+0530`, `+05:30:15`, ` +05:30`, `12:00:00 Z`), a trailing NUL and a letter in the fraction. 3.11 alone takes an empty fraction, an offset minute of 60, a fractional minute, a colon for the point and a point in the offset; 3.15 alone takes `24:00:00Z`. It refuses the two of `z`, and drops a digit past the sixth of 14 | no type for one |
| A date-time read: 134 accepted, 405 refused | `datetime.fromisoformat` takes 33 of those refused in 3.11 and 32 in 3.15: any character for the `T`, a date alone or a time cut short, ten fraction digits or more, a comma for the point, ISO 8601's basic and week forms, and offsets of other shapes. 3.11 alone takes a fractional minute (`T12:34.56Z`) and an offset minute of 61 (`+00:61`); 3.15 alone takes `T24:00:00Z`. It refuses 25, for year 0000 or a `z`, and drops a digit past the sixth of 32 | `time.Parse(time.RFC3339Nano, text)` takes nine of those refused: ten fraction digits or more, a comma for the point, and an hour of one digit. It refuses five, for a `t` or a `z` |
| `Z`, `+00:00` and `-00:00` read | each as UTC, and no mark of the unknown offset is held | `Z` as `time.UTC`, and `+00:00` and `-00:00` as a zone of no name, and no mark of the unknown offset is held |
| Nine places, and year 0000 | neither is held | both are held, with every offset |
| A date-time written | `isoformat` differs for 78 of the 109 it read: `+00:00` for `Z`, `z` and `-00:00`, and a fraction of six digits or none | `Format(time.RFC3339Nano)` differs for the three of `+00:00` alone, which it writes `Z` |
| A duration read: 84 accepted, 528 refused | `timedelta` holds microseconds, and has no text of this form | `time.Duration` holds each of the durations read, and its text is `1h30m0s`. `time.ParseDuration` reads none of them, and takes one of those refused, `1h30m` |
| A period read: 33 accepted, 276 refused | no type for one | no type for one |

So each port reads every text by itself, and none hands one to its host.

**A type of the library's own** holds the fields as they were written, `10:00:00+19:00` among them,
and does not change. Its making refuses what does not exist: a 30th of February, an hour of 24, an
offset past `±23:59`, and an unknown offset that is not 0.

- `==` compares what was written. `10:00:00Z` and `11:00:00+01:00` are one time of day at UTC and
  two values, and so are `Z` and `+00:00` under the default (`Z` and `-00:00` under `rfc3339`). The
  order is a function of another name, since it answers that such a pair is level. A date, a
  duration and a period have one order, and it agrees with `==`.
- A duration is its count of nanoseconds and a period its count of months, so `PT60M` and `PT1H` are
  equal.
- The instant of a date-time takes more than 64 bits of nanoseconds: years 0000 to 9999 are 3.2 x
  10^20 of them. A comparison in 64 bits is wrong outside the years 1678 to 2262. An instant may be
  of year -1 or of year 10000, as `0000-01-01T00:00:00+01:00` is.

## Beside the names

**The Python.** What follows is of its `main`, not released, which holds formats in place of its
parsers (ltr8-io/ltr8-datetime-python#13). Its 1.0.0's names are those the tables above give.

- It is imported as `ltr8.datetime`, a namespace that other ltr8 libraries share, and has one
  dependency, `ltr8-unicode-units`, which counts a length in code points.
- **The values are the library's own types**, `Date`, `OffsetTime`, `OffsetDateTime`, `Duration`,
  `Period` and `EpochInstant`, and never the host's. The standard library's `datetime` begins at
  year 1, holds no digit past the microsecond and no mark of the unknown offset, and has no duration
  of years and months, so each of its types would refuse a text the format reads. A read answers the
  library's value, and there is no read to `datetime.date`, `datetime.time`, `datetime.datetime` or
  `datetime.timedelta`: a conversion to and from the host's types is beside each value.
- A format's read, quiet read, write and check of its own type are bare, `read`, `try_read`,
  `write` and `is_writable`, and a second type it answers keeps a name for its type, as
  `read_int`, `read_str`, `read_value` and `read_epoch_instant` do.
- A text is a `str`, whose index counts code points, or octets, `bytes`, a `bytearray` or a
  `memoryview` of bytes, read in place, whose index counts octets. It asks every case of octets and
  of a lone surrogate, since a `str` holds one. A `str` subclass is read as the `str` it is: its own
  methods are not run. Octets of a subclass of `bytes` or `bytearray` are read through the built-in
  type's own buffer, and from Python 3.12 the host calls the subclass's `__release_buffer__`, which
  cannot change what was read.
- **An object is told by its own type**, never by the class its `__class__` claims: an object that
  claims to be a `str`, an `int`, a host's `datetime` or a value of the library's, and is none, is a
  `TypeError`.
- A digit is `0` to `9`. `str.isdigit`, `\d` and `int` take digits of other scripts, and `int` takes
  `+1`, ` 1` and `1_0`. `$` matches before a line feed that ends the text, so no pattern of the
  library uses it. Its one pattern is `[0-9]*`, which holds no group, look or possessive run:
  CPython 3.11.0 to 3.11.4 has a fault in `re` for a possessive or atomic group whose body fails
  part-way.
- A `Date` holds the years 0000 to 9999, a `Duration` up to 2^63 - 1 nanoseconds either side of
  zero, and a `Period` 32 bits of months. Their making refuses the rest, with a `ValueError`, so
  every value has a text. A write of fields, `write_value` and a span's `write_int`, takes what no
  value holds, and refuses it for `YEAR`, `MAGNITUDE` or `MONTHS_RANGE`, so the port asks those
  cases. The reads of a text past either range are refused for `MAGNITUDE` and `MONTHS_RANGE`, as
  limits.
- **A value does not change, and no class of the library is subclassed**: a subclass is a
  `TypeError`. A value in a pickle is made again by its checking constructor, so a pickle with a
  field out of range is refused.
- `date.to_date()`, `time.to_time()`, `date_time.to_datetime()` and `duration.to_timedelta()`
  convert to the host's, and each refuses with a `ValueError` a value that it would lose a digit or
  a year of. An unknown offset is answered as UTC, which is the same instant, and the documentation
  says that the mark is lost. The `datetime` of a value of year 1 with an offset ahead of UTC is
  made, and the host's `astimezone(timezone.utc)` of it raises an `OverflowError`: that is the
  host's limit.
- `Date.from_date(value)` and its like convert from the host's, reading each field as the host's own
  class holds it, so a subclass that answers otherwise is not believed. A `timedelta`, and the
  offset a caller's `tzinfo` answers, are read by `timedelta`'s own fields too, never by a
  subclass's arithmetic. They refuse one with no offset, and one whose offset is not whole minutes,
  with a `ValueError`. `from_date` takes no `datetime`, which is a `date` by inheritance: a
  `TypeError`. A zero offset is the unknown offset only where the caller's `zero_offset` is
  `"unknown"`.
- The host's `time` orders by its time at UTC without the modulo: `01:00+02:00` is before `22:30Z`
  there, and after it here. So no order is taken from it.
- The length of a `str` is its code points, `len(text)`, a lone surrogate counting one, and that of
  octets is their code points, each maximal part that is no UTF-8 counted as one. A `str` over the
  limit is refused before it is read, and no copy of it is made. Of octets, a read that raises
  counts the code points of the range, since the refusal holds the count, and the quiet read and the
  check stop past the bound.
- Every read, `try_read` and `is_valid` take `pos` and `endpos`, as `re` does, and an index counts
  from the whole text's start. A text that is neither a `str` nor octets is a `TypeError`, from
  `try_read` and `is_valid` too; a released `memoryview` is the host's `ValueError`.
- An option is unset where it is `None`, and a 0 is set, but `allow_leading_zeros`, a `bool` that is
  `False` unless set. A `bool` is no number: it is a `TypeError`. A bound is a value of the format's
  type and not its text, and a count's an `int`. A number below zero, or past what an option allows,
  is a `ValueError` when the format is made. A number that is an `int` subclass, an `IntEnum` among
  them, is held as the plain `int`.
- **A refusal holds nothing of the text**, neither in a field nor in its message, which holds
  numbers and names only, so it can be logged. So a refusal by an option holds no value: it has
  `constraint`, and no `value`. A caller who wants the value reads the text with no option on it,
  and asks `is_writable(value)` of a format with the options, or reads the `constraint` of the error
  its write raises.
- A format is immutable and hashable. Two are equal where their options are once resolved and their
  refusals are equal (Differences, Two parsers that are equal).
- The package carries `py.typed`, and its own types pass `mypy --strict`.

The proposal that the port was written from put the value on a refusal by an option, as
`error.value`. The port holds none, as the Go and the Rust hold none.

**The Go.**

- The package is `datetime`, in the module `ltr8.io/datetime`. The standard library has none of that
  name. Its time with an offset is `OffsetTime`, so that no name of it is read as `time.Time`.
- A text is a `string`, which holds any bytes, and an index counts bytes. One read serves a text and
  its octets. The port asks the cases of `octets` and of `YEAR`, and declares that it lacks
  `lone_surrogates`, `MAGNITUDE` and `MONTHS_RANGE`.
- **The unknown offset** is a `time.Time` whose `Location()` is `UnknownOffset()`, known by the
  pointer and not by its name or its offset. **`UnknownOffset` is a function and not a variable**,
  so that no caller can rebind the name. Every call answers one pointer. The `Location` it points to
  can still be overwritten through it, as the one of `time.UTC` can, and nothing in the library
  prevents that. `Add`, `AddDate`, `Round` and `Truncate` keep the location. `UTC`, `Local`, `In`
  and `time.Unix` give another, and so does a trip through JSON, `MarshalBinary` or `gob`: the mark
  is lost, the value is a known 0, and the text written under `rfc9557` is `+00:00`.
- Every other offset is `time.UTC` for 0 and `time.FixedZone("", seconds)` for the rest.
  `time.Parse` gives `time.Local` where the offset is the machine's own, and this library never
  does.
- **The documentation names `Equal` and never `==`** for a `time.Time`. `==` compares the pointer of
  the zone. `time.FixedZone` gives one pointer for a whole hour from -12 to +14 and a new one for
  any other, so `==` of one text read twice is true of `+01:00` and false of `+05:45`.
- Dates are compared by `Compare`. `Sub` stops at 292 years, and `UnixNano` is wrong outside 1678 to
  2262.
- A `time.Time` holds what the form cannot write, and a `DateTimeFormat`'s write refuses it: a year
  outside 0000 to 9999 for `YEAR`; an offset with seconds, as Monrovia's of 1960 is, for
  `OFFSET_SECONDS`; an offset of 24 hours or more for `OFFSET_RANGE`. `Format` writes each in
  silence. The year is that of `Year()`, in the value's own offset, and not at UTC.
- **A `time.Duration` holds -2^63**, one past the contract's range. A `DurationFormat`'s write
  refuses it for `MAGNITUDE`. Its negation is itself, and its `Abs` is 2^63 - 1, so a writer takes
  neither before it has judged. No read gives it.
- **A `Date`'s year is an `int64`, held to -292277022399 to 292277024626**: the years in which
  `date.In(location)` gives a `time.Time` whose `Date` method gives the date back and whose order is
  the date's. `NewDate` refuses the rest with a `*RangeError`. `DateOf(t)` is a `func(time.Time)
  Date`, and gives what `t.Date()` gives, refusing nothing. A `DateFormat`'s write answers an
  `error` for a year outside 0000 to 9999.
- **A `*RangeError` names its field by a `Field`**, one of `FieldYear` to `FieldUnknownOffset`, each
  spelled as the parameter of the function that makes the value is.
- The zero value of a `Date` is `0000-01-01`, of an `OffsetTime` `00:00:00Z` and of a `Period`
  `P0M`, so that none is a value that does not exist. `==` of two compares the fields. A `Period` is
  32 bits of months.
- An option is a pointer, unset where it is `nil`, since a `FractionDigits` of 0 and a `Max` of
  `P0M` are each one that a caller sets. Go 1.26 writes one as `new(6)`. A `FractionDigits` below 0
  can be written, and is refused when the format is made.
- **A format is a pointer that its constructor makes.** The format beside the `error` of options
  that make none is nil, the zero format panics, and `==` of two format values does not compile.
- **A refusal holds nothing of the text**, neither in a field nor in its message, so it can be
  logged. So a refusal by an option holds no value. A caller who wants it reads the text with no
  option on the value, and asks `Writable(value)` of a format with the options, or reads the
  `Constraint` of the `*ConstraintError` its write answers.
- A `Date`, an `OffsetTime` and a `Period` are an `encoding.TextMarshaler`, and each pointer an
  `encoding.TextUnmarshaler`, which reads as the plain read does, to the default length. A
  `time.Time` and a `time.Duration` keep the host's JSON: a `time.Time` by `Format` and
  `time.Parse`, which read and write otherwise than this library, and a `time.Duration` as an
  integer of nanoseconds.
- A `Reason`, a `Constraint`, a `TextReason` and a `Field` are each a `string`. A later version may
  add one, so a `switch` over one has a `default`.

Three of these part from the proposal that the port was written from: `UnknownOffset` was proposed
as a variable, as `time.UTC` is; a refusal by an option was proposed to hold the value, as `Value`;
and a `Date` was proposed to hold a year of any sign, where the port holds the years that a
`time.Time` gives back. The `Field` of a `*RangeError` and the type of `DateOf` settle what the
proposal left unsaid.

**The Rust.**

- A text is anything that gives its bytes, a `str` or bytes that may be no UTF-8, and an index
  counts bytes. One read serves both. The port asks the cases of `octets`, and declares that it
  lacks `lone_surrogates`.
- A `Date` holds the years 0000 to 9999, a `Duration` up to 2^63 - 1 nanoseconds either side of
  zero, and a `Period` is an `i32`. `Duration::from_nanoseconds(i64)` refuses `i64::MIN`, one past
  the range. So every value has a text, and the port declares that it lacks `YEAR`, `MAGNITUDE` and
  `MONTHS_RANGE`, and `FRACTION`, since the count of seconds it writes is an `i64`.
- **A year is a `u16`, so `date.year() - 1` underflows at year 0000**: it panics in a debug build,
  and wraps to 65535 in a release build. A caller who counts back takes `i32::from(date.year())`
  first.
- A `core::time::Duration` has no negative. `TryFrom` converts each way: to it, a negative is
  `RangeError::Negative`, and from it, one past the range is `RangeError::Magnitude`. A conversion
  to a crate's types can be added after a release.
- `Date`, `Duration` and `Period` are `Ord`. `OffsetTime` and `OffsetDateTime` are `Eq` and `Hash`
  and not `Ord`, since their order is level for two that are not equal: `cmp_utc` and `cmp_instant`
  are the orders.
- **A refusal holds nothing of the text**, neither in a field nor in its message, so it can be
  logged. So a refusal by an option holds no value. A caller who wants it reads the text with no
  option on the value, and asks `is_writable(value)` of a format with the options, or reads the
  `constraint` of the `Err` its write answers. That read of a duration or a period is given the same
  `max_length`, where the format raises it.
- A digit is `b'0'` to `b'9'`. `parse::<u32>` takes `+1`.
- `fraction_digits`, `max_digits` and a length are each a `u64`, each unset where the builder is not
  given one. They cannot be given the ten the suite states below zero; the contract's section The
  options says what the reader does with them. A setter called twice keeps the second.
- The making of each value, the builders, their setters and `build` are `const`, so a format with
  options can be a `static`. Two formats are equal where the options in force are the same: one
  given the default as its `max_length` is equal to one with none, and one given a
  `fraction_digits` of 9 is not equal to one with none.
- The names are imported from `ltr8_datetime`, of the crate `ltr8-datetime`, which needs
  no standard library, and has one dependency, `ltr8-unicode-units`, which counts a length in code
  points and needs `alloc`, so a `no_std` program needs a global allocator. A format writes to the
  caller's `String` or `Vec<u8>`, and a value's `Display` writes to the caller's formatter.
