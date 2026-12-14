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
- **Rust** declares four.
  - `lone_surrogates`: its text is UTF-8 or bytes, and neither holds one. It reads octets.
  - `YEAR`: a `Date` is made by a read or by `Date::new`, whose year is a `u16` and is refused past
    9999, so none holds a year that the form cannot write.
  - `MAGNITUDE`: a `Duration` is a signed 64-bit count of nanoseconds, and its making refuses -2^63,
    the one count past the range.
  - `MONTHS_RANGE`: a `Period` is a signed 32-bit count of months, which is the range.

The writer of the Rust refuses nothing, therefore. The last two are still reasons of its read:
`SpanReason::Magnitude` and `SpanReason::MonthsRange` refuse a text past the range.

The Python and the Go are not written, and declare nothing yet.

## Ones that change an answer

### An offset past ±18:00

The Java port's `OffsetTime` and `OffsetDateTime` hold an offset to `±18:00` alone, where RFC 3339
writes one to `±23:59`. It reads a time or a date-time with an offset past `±18:00` as the same
instant at UTC: `10:00:00+19:00` is `15:00Z`. The fields as written are still what its value
functions receive and what it writes from fields, so every case's `accepted` and `written` hold;
the value its `parse` answers is the one that differs. The rule is in
[`conformance/cases/README.md`](../conformance/cases/README.md), The formats, *An offset past
`±18:00`*, and allows this and nothing wider.

## Ones that change no answer

### An offset with seconds

The Java port's writer refuses a time or a date-time whose offset is whole minutes and some seconds
(`OFFSET_SECONDS`), which its `ZoneOffset` can hold and RFC 3339's form cannot write. A port whose
offset is minutes, as RFC 3339's is, has no such value. A port whose value holds one refuses it for
that reason too, and a port whose value holds an offset of 24 hours or more refuses that for
`OFFSET_RANGE`. No case states either.

### What a text is, and an index

The Java and the TypeScript read a text, whose index counts UTF-16 units, and octets, whose index
counts octets. The Rust has one read of a text and of octets, and counts bytes. Every text read is
ASCII, and the first character beyond it is refused where it stands, so the index is one number in
all of them. The Java takes a part of a larger text as `from` and `to`, and an index counts from the
start of the whole text. The Rust takes a slice, whose start an index counts from. The TypeScript
has no read of a part.

### The order of a time and of a date-time

`==` compares the fields, the offset among them, and the order compares a time of day at UTC or an
instant. Two that are level need not be equal: `10:00:00Z` and `11:00:00+01:00` are so, and `Z` and
`-00:00`. In the Rust a type that is `Ord` promises that level is equal, so `OffsetTime` and
`OffsetDateTime` are not `Ord`, and `cmp_utc` and `cmp_instant` are the orders. The TypeScript has
`compareTimes` and `compareDateTimes`. The Java has the JDK's types, whose `compareTo` is the JDK's
own order and not the contract's: the bounds of a parser keep the contract's.

### The mark of `-00:00`

The TypeScript's and the Rust's values hold that the offset was `-00:00`, and write it so. The
Java's are the JDK's, which hold no such mark: `parse` answers the value of `Z`, and it is written
`Z`. The Java's value functions are told of the mark, and its writer from fields writes it, so each
case holds.

### An option below zero

`fraction_digits` is a `u8` in the Rust, and `min_length` and `max_length` are each a `usize`, so a
number below zero cannot be written there. The Java and the TypeScript refuse one when a parser is
made. The seven cases that state one are run in the Rust and not skipped
([`conformance/cases/README.md`](../conformance/cases/README.md), The options).

### What a refusal holds

A refusal by an option on the value holds the value in the Java and the TypeScript, and the message
of every refusal quotes the text or the value. In the Rust a refusal holds nothing of the text, so
that it can be logged, and a caller reads the text with no option on the value and asks
`parser.violation(&value)`. The reason, the index and the option are the same.

### Entry points that a port is without

No answer of the suite needs one.

- A read that answers nothing where it refuses: the Java and the TypeScript have one, and the Rust
  answers a `Result`.
- The order of two times: the Java has none.
- The fields read without a value made of them, and a text written into a caller's array: the Java
  alone has them.
- Every reason that options make no parser, as data: the TypeScript alone has it.
