# Adding a port

A port is the library in another language: the same questions, answered in that language's idiom.

A new port is written from this repository: the contract,
[`conformance/cases/README.md`](../conformance/cases/README.md), the cases beside it,
[`surface.md`](surface.md) and [`differences.md`](differences.md). No port is the reference, and no
answer is taken from another port's code. A question that these do not answer is an issue here, and
is answered here for every port.

## Before any code

1. **An issue here, labelled `new port`.**
2. **What does the platform give?** List what the language's standard library already does with a
   date, a time, a date-time, a duration, a period and an instant counted in seconds from the
   epoch. Where it has a type that holds the standard's value exactly, that type is the port's
   value, and the port adds what it lacks as functions over it; an immutable type is preferred.
   Where it has none, the port defines its own. List also where the platform's own parsers read
   text that the standards refuse, or refuse what they admit, and what its types lose in silence:
   the port answers those questions itself.
   [`surface.md`](surface.md) gives the types of the Python, the Go and the Rust, whose ports are
   written. What it says of the Python's and the Go's host was run, and is to be run again at the
   versions the port admits. It is the port's first design decision and goes in its `CLAUDE.md`.
3. **How it refuses.** A read refuses with a typed error that carries a stable reason and an index,
   or the option broken. A language that raises has a typed exception, and one that does not returns
   the error: a `Result` in Rust, an `error` in Go. The reason, the index and the option are the
   contract between ports; the message is the port's own. Beside that read a port may have one that
   answers nothing where it refuses, and one that answers a boolean.
4. **What a text is**, and what an index counts: characters, code units or octets. Every text read
   is ASCII, and the first character beyond it is refused where it stands, so an index is the same
   number in each unit. An option's length counts code points in every port, whatever an index
   counts.
5. **The names**, in the language's idiom, as a column of [`surface.md`](surface.md). The
   questions are fixed; a method, a function, a builder or a record is the language's choice. A port
   need not have an entry point for every row, and an empty cell says that it has none. A column
   marked as a proposal is a start and not a ruling: the port changes it here where the language
   asks for another name.
6. **What it will not have**, and why, as entries of [`differences.md`](differences.md).

## The repository

`ltr8-io/ltr8-datetime-<language>`, its directory beside the others, with:

- a `CLAUDE.md` of its own: its build, the checks before a pull request, its conventions, its
  invariants each with the test that holds it, and its release steps. It says the port is managed
  from here. A worker on the port reads that and not this repository's.
- no runtime dependency outside the ltr8 family: another ltr8 library, and nothing else. Not
  ltr8-number: the library reads and counts a count's digits itself (the owner, 2026-12-22, on #58:
  "don't put a dependency on ltr8-number though").
- a `README.md` with the siblings' sections, Issues and contributions and the Licence's copyright
  line among them, and a `CONTRIBUTING.md` that points here.
- the `LICENSE` every ltr8 repository carries, and a `NOTICE`.
- a `CHANGELOG.md`, of what each version changed for its users. It names no version until the owner
  has agreed one.
- CI on the oldest runtime the package admits and on the newest released line.

The repository is created with the siblings' settings, on the owner's word: public, Apache-2.0,
issues off, the creation of pull requests restricted to collaborators, and `main` protected so
that it takes only a pull request whose checks passed. Its package's issues URL is this
repository's.

## Joining the suite

The port has a test that reads every case of [`conformance/cases/`](../conformance/cases/) and asks
it of the library, its reader. [`conformance/cases/README.md`](../conformance/cases/README.md) is
all that its author needs.

- It reads the suite at a commit of this repository, pinned by its full SHA in the port. A script of
  the port fetches it, in CI as on a desk. A suite that was not fetched fails the test.
- It reads the version of the case format that the README's line states, 3, and refuses a suite of
  another version.
- It skips no case but those of a capability the port declares it lacks. The declaration is a row of
  [`differences.md`](differences.md), Capability declarations. `write_options` skips the `value`
  cases that hold an option a port's write does not take. `write_reasons` and `count` skip nothing:
  a port that declares `write_reasons` holds every refused write to the verdict alone, comparing no
  reason, constraint or kind, and one that declares `count` compares no count.
- It asks every write a case states, and the writes the contract's rules ask of other cases: the
  write of a text of every `input`, the write again of a value read and refused for a constraint,
  and the refused write of a spelling out of bounds.
- A wrong answer planted in a copy of the cases is shown to fail it. `ltr8cases.py plant --kind
  answer` makes the copy, and the README's section The tools has the command.
- Its own tests prove each comparison it makes, by a planted wrong answer of each kind in place of
  the port's, which it fails: the verdict, the reason, the index, the constraint, the kind of the
  refusal, the count, the bound where the port's refusal carries one, the value read, the text
  written, the check of a write, and a refused write that appends to its sink (the README, A
  reader's own tests). A comparison that no planted answer fails compares nothing.
- The library's own refusal for a length carries its count beside its bound (`surface.md`). A port
  whose refusal does not carry it yet declares `count`, and its reader compares no count.
- The port's own tests hold what no case states:
  - the making of a value: a date that does not exist, year 0000 and its 29th of February, an offset
    of `±23:59` and one past it, and, where the value cannot hold what `YEAR`, `MAGNITUDE` or
    `MONTHS_RANGE` refuses, that its making refuses it;
  - a value that does not change, and two that are equal have one hash, where the language has one;
  - the order: two times and two date-times that differ as written and are level, and two date-times
    further apart than 64 bits of nanoseconds;
  - a value its host's type holds and the form cannot write, as `surface.md` lists for the language;
  - each conversion to the host's types and from them: year 0000, the seventh place and the ninth,
    an unknown offset, an offset with seconds, and a value with no offset;
  - an option of a wrong type, where the language lets a caller write it;
  - a read of a range of a larger text, where the port has one: what stands before and after the
    range changes no answer, the length is the range's, and an index counts from the start that
    `surface.md` says.

A port is one of the ports when its reader passes every case it is asked, and every difference is
an entry of `differences.md`. The comparison of ports that
[`conformance/README.md`](../conformance/README.md) describes is not written, and a new port writes
no adapter for it.

## Joining the project

1. Its column in [`surface.md`](surface.md), with its mark as a proposal gone; its row in
   `README.md`'s table and in each of `CLAUDE.md` and [`releasing.md`](releasing.md), in place of
   "to be written"; and its option in the issue form.
2. A release candidate through a trusted publisher where the registry has one, with no token stored
   anywhere, approved by the owner. A Go module has no candidate: its tag is as public and as
   lasting as a release's.
3. The release that aligns it, on the owner's word: a patch of its own of the current `MAJOR.MINOR`,
   normally `.0` ([`releasing.md`](releasing.md)).
