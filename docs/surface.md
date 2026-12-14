# The questions, and what each port calls them

A port is the same questions in its language's idiom. This is the map: a question in the first
column is asked of every port that has it, under the name its row gives, and an empty cell says
the port has no such entry point. A name a port adds or changes is added or changed here in the
same change. Before a port's first version its names are free; after it, a rename is a major
version.

The entry points are those the case format names, so that a port's reader asks each case through
every one its port has. Each row of a date is asked of a time, a date-time, a duration and a
period alike, under the names of the class or the function of each (`Times`, `DateTimes`,
`Durations`, `Periods`; `parseTime`, `parseDateTime`, `parseDuration`, `parsePeriod`).

The names are those of each port's first implementation, but for the length of a text, whose rows no
port has yet.

## The values

| Question                                    | Java                                                 | TypeScript                                                                                                    |
| ------------------------------------------- | ---------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| A calendar date                             | `java.time.LocalDate`, the JDK's                     | `PlainDate`: `{ year, month, day }`                                                                           |
| A time of day with its offset               | `java.time.OffsetTime`, the JDK's                    | `OffsetTime`: `{ hour, minute, second, millisecond, microsecond, nanosecond, offsetMinutes, unknownOffset? }` |
| A date-time with its offset                 | `java.time.OffsetDateTime`, the JDK's                | `OffsetDateTime`: the fields of a `PlainDate` and of an `OffsetTime`, flat                                    |
| An exact length of time                     | `java.time.Duration`, the JDK's                      | `Duration`: `{ nanoseconds }`, a `bigint`                                                                     |
| A number of calendar months                 | `java.time.Period` with no days, the JDK's           | `Period`: `{ months }`                                                                                        |
| The fields of a value as written            | the arguments of a `DateValue`, `TimeValue` and each | the value itself                                                                                              |
| A value made from its fields                | `Times.of(…)`, `Periods.of(months)`, the JDK's `of`  | an object of the fields                                                                                       |
| The order of two dates                      | `LocalDate.compareTo`, the JDK's                     | `compareDates(a, b)`                                                                                          |
| The order of two times, by time of day, UTC |                                                      | `compareTimes(a, b)`                                                                                          |
| The order of two date-times, by instant     | `OffsetDateTime.toInstant().compareTo`, the JDK's    | `compareDateTimes(a, b)`                                                                                      |
| The instant of a date-time                  | `OffsetDateTime.toInstant()`, the JDK's              | `dateTimeInstant(dateTime)`, an `EpochInstant`                                                                |

## Reading and writing

| Question                                              | Java                                                         | TypeScript                                       |
| ----------------------------------------------------- | ------------------------------------------------------------ | ------------------------------------------------ |
| A date from its text, raising a refusal               | `Dates.parse(text)`                                          | `parseDate(text)`                                |
| A date from its text, or nothing where it is refused  | `Dates.tryParse(text)` → `Optional`                          | `tryParseDate(text)` → `undefined`               |
| Whether a text is a date                              | `Dates.isValid(text)`                                        | `isValidDate(text)`                              |
| A date from its text given as octets                  | `Dates.parse(byte[], from, to)`, `isValid(byte[], from, to)` | every read takes `string \| Uint8Array`          |
| A date from a range of a larger text                  | `(text, from, to)`, an overload of each read                 |                                                  |
| Why and where a text is refused, without raising      | `Dates.parse(text, DateValue, DateRefusal)`, and `DateReader` bound once to the two | `dateRefusal(text)` → a `DateRefusal`, frozen data, or `undefined` |
| The text of a date                                    | `Dates.text(date)`                                           | `dateText(date)`                                 |
| The text of a date's fields, into a caller's array    | `Dates.writeText(year, month, day, byte[], offset)`          |                                                  |

## A parser with options

| Question                             | Java                                                                 | TypeScript                                                                              |
| ------------------------------------ | -------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| A parser made from options           | `Dates.parser()` → `DateParser.Builder`, `build()`; the same of each | `dateParser(options)`, `timeParser`, `dateTimeParser`, `durationParser`, `periodParser` |
| The bounds                           | `min`, `exclusiveMin`, `max`, `exclusiveMax` on each builder         | `min`, `exclusiveMin`, `max`, `exclusiveMax` in each options object                     |
| The greatest length of a duration's or a period's text, in octets of its UTF-8, 64 unless it is set and 512 at most | `maxLength(int)` on a duration and a period | `maxLength`, on the same two |
| The least length of one, in the same octets | `minLength(int)` | `minLength` |
| The most fraction digits of a second | `fractionDigits(int)` on a time, date-time and duration              | `fractionDigits`, on the same three                                                     |
| A step every value is a multiple of  | `multipleOf` on a duration and a period                              | `multipleOf`, on the same two                                                           |
| Reading under the options            | `parse`, `tryParse`, `isValid` of the parser, each form above        | `parse`, `tryParse`, `isValid` of the parser                                            |
| Why and where a text is refused, without raising | `parser.parse(text, value, refusal)`, `parser.reader(value, refusal)` | `parser.refusal(text)` |
| The option a value breaks, if any    | `violation(value)` → `Optional<Constraint>`                          | `violation(value)` → the option's name in upper case (`FRACTION_DIGITS`), or `undefined` |
| The parser with no option            | `DateParser.ANY` and its like                                        | `dateParser()`, or the top-level functions                                              |
| Options that make no parser: those the suite's README names, under The options | `IllegalArgumentException` from `build()`                       | `RangeError` from the factory                                                           |
| Why those options make none          | the message of that exception, the first reason                      | `dateOptionViolations(options)` and its like, every reason: an `OptionViolation`, whose `rule` is an `OptionRule` |

## A refusal

| Question                                  | Java                                                                   | TypeScript                                                              |
| ----------------------------------------- | ---------------------------------------------------------------------- | ----------------------------------------------------------------------- |
| A text that is no date, time or date-time | `DateTimeSyntaxException`: `reason()`, `index()`                       | `DateTimeSyntaxError`, a `SyntaxError`: `reason`, `index`               |
| Its reasons                               | `DateTimeSyntaxException.Reason`                                       | the same names, as strings                                              |
| A text that is no duration or period      | `SpanSyntaxException`: `reason()`, `index()`                           | `SpanSyntaxError`, a `SyntaxError`: `reason`, `index`                   |
| Its reasons                               | `SpanSyntaxException.Reason`                                           | the same names, as strings                                              |
| A value the options refuse, or a text of a length they refuse | `DateConstraintException`: `constraint()`; and of each                 | `DateConstraintError`, a `RangeError`: `constraint`; and of each        |
| The option it names                       | the option's name in upper case (`MIN`, `FRACTION_DIGITS`, `MAX_LENGTH`) | the same names, as strings: a `DateConstraint`, and of each             |
| The value it refused, or none where its length was refused | `date()` and of each; of a duration and a period, an `Optional` | `date` and of each; of a duration and a period, absent for none |
| A refusal answered without raising, as data | the arguments of a `DateRefusal`'s `syntax` and `constraint`, and of each; of a duration and a period, `length` too | `DateTimeSyntaxRefusal` or `SpanSyntaxRefusal`, and `DateConstraintRefusal` and of each |
| A date, time or date-time with no text    | `DateTimeTextException`: `reason()`, `YEAR` or `OFFSET_SECONDS`        | `DateTimeTextError`, a `RangeError`: `reason`, `YEAR`                   |
| A duration or period with no text         | `SpanTextException`: `reason()`, `MAGNITUDE`, `DAYS` or `MONTHS_RANGE` | `SpanTextError`, a `RangeError`: `reason`, `MAGNITUDE` or `MONTHS_RANGE` |

The reason and the index are the same in every port. The message, the detail, the text quoted
and the cause are each port's own.
