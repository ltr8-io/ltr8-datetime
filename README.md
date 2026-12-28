# ltr8-datetime

ltr8-datetime is for the dates and times of [RFC 3339](https://www.rfc-editor.org/rfc/rfc3339),
and for the durations and periods cut from its Appendix A as
[XML Schema 1.1 Part 2](https://www.w3.org/TR/xmlschema11-2/) cuts ISO 8601's duration.

What it reads is short text: a date, `2026-01-31`; a time of day with its offset, `10:15:30Z`;
the two joined as a date-time, `2026-01-31T10:15:30+05:30`; and a span, `PT1H30M` or `P1Y6M`. A
duration is a number of seconds and a period a number of months, because a month has no fixed
number of seconds.

A count of seconds from the epoch, `1659578233`, as RFC 9651's Date and RFC 7519's NumericDate carry
one, is a sixth format, of [ltr8-datetime#58](https://github.com/ltr8-io/ltr8-datetime/issues/58).
The conformance suite holds its cases. The Java and the Python have it on their `main`, not
released: [`docs/surface.md`](docs/surface.md) says what is ruled of it and what awaits a ruling.

ltr8-datetime is one library for dates, times and spans in several languages, and every port
answers alike. This repository is the project's hub, and holds what the ports share and none of
them owns: the issues, the conformance suite and the versions, for every language. The
documentation of the ltr8 libraries is published at https://ltr8.io.

A duration or a period longer than 64 code points is refused before it is read, unless the caller
raises the limit, to 512 at most: [`docs/surface.md`](docs/surface.md) names the option. Every
value fits in 27, so only leading zeros reach the limit, which is the library's and no standard's.
A longer text takes a parser of one's own. A date, a time and a date-time are bounded by their form.

Every port has released 1.0.0: the Java, the TypeScript, the Python, the Go and the Rust, each in
its own repository. [`docs/surface.md`](docs/surface.md) gives each question and its name in each
language. The `main` of the Java and of the Python, not released, holds formats in place of their
parsers: the same document's A format names them.

## The ports

| Port       | Repository                                                                      | Package                               | Released      | Minimum runtime               |
| ---------- | ------------------------------------------------------------------------------- | ------------------------------------- | ------------- | ----------------------------- |
| Java | [ltr8-datetime-java](https://github.com/ltr8-io/ltr8-datetime-java) | [`io.ltr8:ltr8-datetime`](https://central.sonatype.com/artifact/io.ltr8/ltr8-datetime) | 1.0.0 | Java 21 |
| TypeScript | [ltr8-datetime-typescript](https://github.com/ltr8-io/ltr8-datetime-typescript) | [`@ltr8/datetime`](https://www.npmjs.com/package/@ltr8/datetime) | 1.0.0 | Node 24, or a current browser |
| Python | [ltr8-datetime-python](https://github.com/ltr8-io/ltr8-datetime-python) | [`ltr8-datetime`](https://pypi.org/project/ltr8-datetime/) | 1.0.0 | Python 3.11 |
| Go | [ltr8-datetime-go](https://github.com/ltr8-io/ltr8-datetime-go) | [`ltr8.io/datetime`](https://pkg.go.dev/ltr8.io/datetime) | 1.0.0 | Go 1.26 |
| Rust | [ltr8-datetime-rust](https://github.com/ltr8-io/ltr8-datetime-rust) | [`ltr8-datetime`](https://crates.io/crates/ltr8-datetime) | 1.0.0 | Rust 1.85 |

This table is the record of what is released, and is changed with each release. Each port's
README says how to install and use it.

## Versions

The ports agree on `MAJOR.MINOR`, and the patch is each port's own. Every port at `1.0.x` has the
same surface and gives the answers of the conformance suite at `1.0`, but for the differences
[`docs/differences.md`](docs/differences.md) lists, and a conformance run that passed between the
commits released. A minor or major version is released in every port together, and a port with
nothing to change still releases the number. A patch is one port's, and moves no other port's
number. A prerelease is a port's own, spelled as its ecosystem spells one, and claims no alignment
with the other ports. A new port joins at the current `MAJOR.MINOR`, at a patch of its own, normally
`.0` and higher where its registry already holds that number, once it passes the suite. The
conformance suite at project version `MAJOR.MINOR` is this repository at the tag `vMAJOR.MINOR.0`.
The table above records what each port has released.

The first project version is 1.0.0, and every port has released it. This repository is tagged
`v1.0.0` at `4cc5c91`.

## Conformance

The conformance suite is kept here, under [`conformance/`](conformance/README.md). It is what "the
ports agree" means. Its stated cases are written, in
[`conformance/cases/`](conformance/cases/README.md); the comparison of ports is not written yet.

## No port is the reference

The standards are: RFC 3339, XML Schema 1.1 Part 2 for the durations and periods, and POSIX's
Seconds Since the Epoch for a count of seconds. A port is
right where it answers as the standard says, and two ports that disagree are settled by reading
the standard, never by which was written first or which is published. The suite finds the
disagreement; it does not say who is wrong.

## Reporting a problem

A report about any port, or about the project, is filed at
[ltr8-io/ltr8-datetime/issues](https://github.com/ltr8-io/ltr8-datetime/issues). The ports' own
repositories take no issues.

A useful report of a wrong answer holds the value, the question asked of it, what the standard
says should happen, what each port you tried did, and the version of each with the runtime it ran
on. A value on which two ports disagree is a report even when you cannot tell which one is wrong.
A place where the documentation is wrong, or a proposal, is filed the same way.

## Contributing

The ports must answer alike, so a change is made by the project across every port at once, from an
issue here. Pull requests from third parties are not accepted, in this repository or in any port:
you contribute by filing an issue. [CONTRIBUTING.md](CONTRIBUTING.md) says what to file and what
happens to it.

## Licence

Copyright (c) 2026, [Litterat Pty Ltd](https://litterat.io).

Apache License 2.0; see [LICENSE](LICENSE).
