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
