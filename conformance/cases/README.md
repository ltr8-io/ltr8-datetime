# The conformance suite

This directory is the conformance suite of ltr8-datetime: cases of texts, octets, values and
answers, in JSON, that every port must answer as stated. Each port has one test, its reader, that
reads every file here and checks every case against the library. This README is everything a
reader's author needs. Its first sections are the contract every ltr8 hub's suite shares, held
byte for byte with ltr8-io-standards' `docs/case-format.md`; the later ones are this hub's formats,
options, values, reasons and families.

A port reads the suite at a hub commit it pins, or from a checkout this hub's checker has passed.

The cases are written to version 3 of the case format.

<!-- common: begin -->
## The version

This is version 3 of the case format. The version is raised when a reader written to the last one
would misread a case. The hub's README states the version its cases are written to on a line of
its own, before this contract, reading exactly `The cases are written to version N of the case
format.`, and the hub's checker holds that line to the version it checks. A reader states the
versions it reads. It finds that line first, and a suite with no such line, or of a version it
does not read, is refused as a fault whose message names the version found and the versions the
reader reads; no case of it is judged.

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
`null` appears nowhere. A reader's JSON parser may keep the last of a repeated key, so a reader is
not asked to catch one: the hub's own checker does, and a port reads a pinned commit, or a checkout
the hub's checker has passed.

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
- `options`: absent, or an object of the options the question is asked under, each named and valued
  as this README's table of options says for the format, for its read and its write alike. An
  option the object does not name is unset, and one this README gives a default then holds it.
  Which reads and writes the question is asked of follows from the object (Judging a case). An
  option whose value is a list is the set the list holds, never a way of saying the option is unset.
  A list this README says admits what it holds admits nothing when it is empty, so no parser is made
  with it and the case refuses the options; a list that excludes what it holds excludes nothing when
  it is empty, and the parser is made as the options are written.
- At most one of:
  - `input`: a text value (below), read by the format.
  - `octets`: a string of lower-case base16 digits, the octets read by a format this README says
    reads octets. It is used only where the octets are no UTF-8 of a text; a text's octets are
    stated as its `input`.
  - `value`: a value, in the shape this README gives the format, written by it under the case's
    `options`, or under none where it holds none.
- Then:
  - with `input` or `octets`, exactly one of `refused` and `accepted`, and `written` beside
    `accepted` exactly where this README says, of the format, that an accepted read holds it. A
    format may write values, through `value` cases, while its reads hold none, as where two hosts'
    types write two texts for one value read: one that reduces a rational and one that keeps its
    terms as read;
  - with `value`, exactly one of `refused` and `written`;
  - with none of the three, `refused`, holding `options`: the options build no parser.
- `refused`: an object with exactly one of these, in this order:
  - `reason`, a string, and `index`, an integer of zero or more. With `input` or `octets`, the
    reason is one of the format's reasons of a read in this README, and the port refuses the text
    with its syntax refusal, of that reason, at that index, and `index` is absent exactly where
    this README says the reason names no position. With `value`, the reason is a reason of a read
    of the format or one of its writer's reasons (Judging a case, A writer's reason), the port's
    write refuses the value for it, and `index` is absent: a value has no position, and the case
    states no text the write would have made. Where the reason is a read's, the port's refusal
    still carries its index into that text (Indexes and lengths), which the reader does not
    compare.
  - `constraint`, a string, the name of the option broken, as `options` names it, which the case
    sets or which has a default; or of a rule this README lists for the format: one its parser holds
    every value to, which no option sets. The port refuses with its constraint refusal, naming that
    option or rule, and no index. What breaks it is the value read, from a text of the format,
    unless this README says that the constraint is on the text, or that it is judged of the text
    before its form, as a length in the value's unit counted from the text's size: then the text is
    refused for it whether or not it is of the format, and a text not of the format gives no value.
    With `value`, the port's write refuses the value for it: the value breaks it, or the text the
    write would write breaks a length. A port names a constraint as it names the option or the rule,
    in its own casing: `max_length` is `MAX_LENGTH` or `maxLength`, and nothing else.
  - beside a `constraint` that bounds a length, `min_length`, `max_length` or `length`, and
    beside no other, `count`: an integer of zero or more, the count the bound was held to
    (Indexes and lengths). A read's refusal for a length of two units that the text is within
    holds none.
  - `options`, the value `true`: building a parser with the case's options is refused.
- `accepted`: the value read, in the shape this README gives the format. A format that answers
  only whether a text is of it reads no value: its `accepted` is `true` where the text is of it
  and `false` where it is not, and its `refused` is only ever the options.
- `written`: a text value, the text the format writes for the value under the case's options: the
  value read, for a case with `input` or `octets`, or `value`.

## Text values

A text value is a sequence of Unicode code points. Every string in a case is one: an `input`, a
`written`, and any string within a `value`, an `accepted` or an option. Each is written in one of
two ways:

- a JSON string, whose escapes the reader's JSON parser decodes. A string never holds a lone
  surrogate, escaped or not; a surrogate pair's escapes denote the one supplementary code point
  they encode.
- exactly when the text holds a lone surrogate (a code point from U+D800 to U+DFFF), a JSON array
  of its code points, each an integer from 0 to 1114111 (0x10FFFF). An array never holds a high
  surrogate directly followed by a low one.

"Exactly when" holds both ways: an array that holds no lone surrogate, the empty array among them,
is a fault where a text is, and so is a string that holds a lone surrogate. No shape a hub gives a
value holds an array of integers one of which is from 55296 to 57343 (U+D800 to U+DFFF) but as a
text, so a reader tells a text written as an array by its content. A port whose string type
cannot hold a lone surrogate declares that it lacks the capability `lone_surrogates` (below).

A text that holds a lone surrogate has no octets: no UTF-8 encodes it, and it is never read as
octets. An encoder that writes another character in its place, as JavaScript's `TextEncoder` writes
U+FFFD and Java's `String.getBytes` a question mark, gives the octets of another text, so a reader
that reads a case's `input` as its UTF-8 octets asks no such read of such an input.

## Indexes and lengths

An index counts the code points of the text read from its start, the first being 0, a
supplementary character counting as one; the end of the text is its length. Where the input is
`octets`, or a port reads a case's `input` as its UTF-8 octets, the index counts octets instead:
the octet index of the code-point index `i` is the length of the UTF-8 encoding of the text's
first `i` code points. A port whose own index counts another unit, UTF-16 units in Java and
JavaScript or octets in Go and Rust, converts it before comparing. The conversion is exact: an
index stands before a character or at the end, never inside one. A port's index that falls
outside the text, or inside a character, fails the case; the reader takes for no index only the
port's sign of none, below.

A refusal's index has one rule, in every port. It counts from the start of the text, and not from
the start of a range of it that is read or written: of a read and of a write of a text, the text is
the caller's own. A refusal whose reason names no place carries no index: a port gives -1 where its
index is an integer that cannot be absent, as in Java and Go, and an absent index otherwise, as
`undefined` and `None`. A caller passes it through unchanged and reads no character by it. A write
of a text is refused as the read of that text, with the read's index. A write of a value refused for
a reason a read gives is refused as the read of the text the write would have made: the same reason,
and the same index, into that text. A case states no index for a writer's reason; a port's refusal
for one carries an index only where the hub's README says what it names, into the value the write
was given and counted as every index is, and no index otherwise. The index a caller's refusal is
handed counts from the start of the text it is handed with: where a write of a range hands it the
range's text, the index is into that text, and the library's own refusal, which carries the caller's
whole text, counts from that text's start. A case states the index of a read and of a write of a
text; it states none of a write of a value, since it states no text the write would have made, and
the reader compares none there, so that a port's own tests hold it.

A length a format judges a text by, a whole number of quanta or a maximum, counts code points too,
unless this README says otherwise for the format. Most texts are ASCII, where every unit agrees. A
length an option states of the value counts the value's own unit, which this README names for the
option.

A length an option states of the text counts its code points too, in every port. A lone surrogate
counts one, and so does a surrogate pair. Where the input is `octets`, each well-formed character of
their UTF-8 counts one, and so does each maximal subpart of an ill-formed sequence (the Unicode
Standard, section 3.9), the one U+FFFD a decoder puts in its place: `E2 82` is one, and `ED A0 80`,
the octets of an encoded surrogate, three.

A refusal for a length holds its `count` in the unit of the length it bounds, but as the next
paragraph says of a length of two units. Of a read, it is the code points of the text read, counted
as above, or the value's own unit where this README says the option counts the value. Of a write, it
is the same count of the text the write would have written, or of the value where the option counts
the value. The bound the count was held to is no key of a case (Judging a case, A refusal's
figures).

A length this README says counts the text in one read and the value in another, as a `max_length`
that holds a text's code points and, of a read that makes a value of more digits than its text, the
value's digits written out, is a length of two units. A refusal for one holds its `count` where the
text itself breaks the bound: the text's code points. Where the text is within the bound and the
value written out broke it, the refusal holds no `count`: the case states none, a port's refusal
carries none, which is the absent figure of its language, and a reader holds that it is absent. A
write of a text refuses as the read does. A write's refusal of a value for such a length always
holds one: the code points of the text it would have written. For an accepted text, a text written
and a write, a length of two units is a length on the text. A read whose text breaks the bound is
refused for a constraint on the text, and is not read again. A read whose text is within the bound
is refused for a constraint on the value, which broke it: it is read again and written again
(Judging a case, Refused, with a constraint), the length left out holding its default, or the figure
this README gives the read again, and not its ceiling, and the write's refusal is taken by its
constraint and a count that breaks the case's bound, since the case states none.

## Judging a case

A case with no `options` is asked of every read and every write the port has for the format: its
plain ones, and those of a parser made with no option. A case with `options` is asked of the
parser made with them alone. A parser is what a port makes from options to read the format, and to
write it where the format writes; in a port that has formats, it is the format made from them. The
questions a port may answer for a format are these, and the hub's `docs/surface.md` gives each
port's name for each:

- a read that raises a refusal;
- a read that answers nothing where it refuses, an absent value;
- a read that answers whether the text is of the format;
- a read of octets;
- a read of a range of a larger text, where both a refusal's index and an accepted read's end
  count from the larger text's start;
- the making of a parser from options;
- the judgement of a value by the options, which answers the option or rule it breaks, or none;
- why and where a text is refused, answered without raising;
- a write of a value, of each host type the port writes for the format, into a text and, where the
  port writes octets, into octets;
- a write by parts;
- a write of a text, which writes the text as given;
- the check of a write, which answers whether a value, its parts or a text would be written.

In a language that raises nothing, as Go and Rust, the read that raises a refusal is the one that
returns it as an error. What this contract says of a refusal raised holds of one returned.

A reader asks a case through every one of these its port has. A port that lacks a question
declares nothing for it and skips no case: it may have no read of a range, no refusal answered
without raising, no write by parts, no write of a text, or no check of a write. A port that has
the question but cannot ask a case of it declares a capability (below): one whose write takes no
options declares `write_options`, and skips each `value` that holds an option this README's list
of the writer's options does not. The reader holds each answer to the case:

- **Refused, with a reason.** The raising read raises the port's syntax refusal for the format,
  whose reason is the case's and whose index is the case's, or has none where the case states none.
  The refusal answered without raising gives the same. Every other read refuses. A port that gives
  the format no raising read, only a boolean or an absent value, is held to the verdict alone.
- **Refused, with a constraint.** The raising read raises the port's constraint refusal, naming the
  case's option or rule and carrying the case's `count` where it holds one, and no count where the
  case holds none, of a length of two units, and the refusal answered without raising gives the
  same. Every other read refuses. The judgement of the value names the same too. To have the value,
  the reader reads the text again with the case's options, leaving out each that names a constraint
  on the value. One that names a constraint on the text stays, and so does one that says how a text
  is read. The reader then asks the judgement of that value by all the case's options, and writes
  that value through every write of the parser made with them all, and of no other: no bound is
  lifted for the write again, as a spelling out of bounds lifts one, and nothing it refuses is read
  back. Each write refuses as the rule of
  a write (below) says, in the read's order: the reader takes the case's constraint, with the case's
  `count` where it holds one, and of a length of two units the case holds no count for, with a count
  that breaks the case's bound, or a refusal for a length that the case sets, which the text the
  write would write breaks, and nothing else. For such a length it compares no `count`, since the
  case states no text written. A hub writes no case refused for a constraint on the value read whose
  value, written again under all the case's options, has a text that breaks a length held by its
  default, which the case does not set. Where a format has such a value, the hub states that write
  as a `value` case of its own, refused for that length with its `count`. The hub's checker cannot
  see such a case, since a refused read states no value: the hub's generator holds it. A length this
  README says counts the value is a constraint on the value as any other: its value is read again
  and written again, and the write's `count`, of the same value, is the case's. The reader asks
  neither where the constraint is on the text, as a length that counts the text is, since no value
  is judged and a write chooses its own spelling, nor where no read of the port gives the value, as
  where each holds the rule that is broken, or where the text, read without the constraint, is
  refused. Where a constraint left out is itself a length, its default holds in the read again, as
  for any option the case does not set, and not its ceiling; where this README says the read again
  sets it to a figure of its own, as the format's greatest length, the reader reads again so.
- **Refused, the options.** Making the parser with the case's options is refused. This is a
  verdict alone: a case never states why options admit nothing, and the names a port gives to why
  are its own, in its language's idiom.
- **Accepted.** Every read accepts, and the value read equals `accepted` as this README says for the
  format; the judgement of it by the case's options names nothing. Where the case holds `written`,
  every write of the parser the case is asked of, given the value read, writes exactly that text,
  but where the case is a spelling out of bounds (below). Wherever a reader asks a parser to write
  `written`, here and in a spelling out of bounds, it asks that same parser to read `written`, and
  holds the value it reads to the value the case's read gave, as the rule of a write says: the same
  value. The equality is of the values, as this README states them. Where `accepted` states a form
  and not only a value, as of a part not written or a magnitude as written, the read back is held to
  what this README says a read back of the form gives, and not to the form: a hub whose `accepted`
  is a form states that in its README. A `value` case is no part of this: its write may round. A
  format that answers whether answers `true` or `false` through every read, as `accepted` states.
- **A value.** The reader makes the port's value from `value`, as this README says, and writes it
  through every write of the parser the case is asked of: each writes exactly `written`, or each
  refuses as `refused` states. A refusal with a reason gives that reason; one with a constraint
  names it, with the case's `count` where it holds one. A write's refusal for a reason of a read
  names the index that read gives, into the text the write would have written (Indexes and
  lengths); a case names none, and the reader compares none.

**The rule of a write.** A write of a value appends a text that the same parser reads back as the
same value. It judges the value as that read would judge the text it would write, in the read's
order, a length first, once no writer's reason refuses it: it refuses where that read would refuse
the text, with the refusal the read would give, and it refuses a value the format cannot spell, for
a writer's reason (below). A writer's reason is judged first, before the lengths and every option: a
value the form cannot spell has no text to judge, and a value past the library's range is refused
for it whatever its text's length. So where a value read is refused for a `max`, and the text its
write would write is shorter than the case's `min_length`, the write is refused for `min_length`. A
write past a bound on a run of digits is refused for the reason `## The bounds of a run of digits`
gives, with the read's kind (The kind of a write's refusal), and no index is compared. Its one
exception is a spelling out of bounds. The cases state the rule, and the reader holds it by them and
by the questions below.

**The kind of a write's refusal.** A writer's reason, a row of `## The writer's reasons`, is given
with the port's refusal for a value it cannot write, whose name the hub's `docs/surface.md` gives,
whether a read has a reason of that name or not. A reason of a read that is no row of that table is
given with the port's syntax refusal, of that reason, or with its limit refusal where this README
lists the reason as a limit (A limit). A constraint is given with the port's constraint refusal,
naming it, or with its limit refusal where this README lists it as a limit. No index of a write's
refusal is compared. A write that refuses with another kind than this, or with another reason or
constraint, fails the case, and so does one that refuses where the case states `written`, or writes
where it states a refusal. A port that declares `write_reasons` is held to the verdict alone.

**A spelling out of bounds.** A case may hold a bound that judges a text's spelling, a length, a run
of digits or a text's exact value, by setting it or, but for a text's exact value, by its default,
which the text read keeps and `written` breaks: a duration read from `P1D` under a `max_length` of 3
is written `PT24H`. Then the write of the value read is refused for that bound. For a length, it is
refused with the constraint the bound is named for, and the code points of `written` as its `count`.
For a run of digits, it is refused with the reason this README gives the bound, and no index is
compared. For a text's exact value, it is refused with the constraint the bound is named for, and no
count, where the suite states it so (below). This README names each option of a format that bounds a
run of digits, and the reason a run out of bounds gives, under the heading
`## The bounds of a run of digits`, outside this contract, in a table of `Option`, `Of` and
`Reason`: the option in backquotes, the formats, each in backquotes, and the reason, a reason of a
read, in backquotes. The hub's checker holds the table and the bounds its `check.py` names to each
other. A hub whose formats bound no run of digits has no such section.

The parser that writes `written` is made with the case's options, each bound that `written` breaks
lifted: a `max_length` on the text, which the case sets or which holds by its default, to the
format's ceiling (A limit), since no parser of the format is made with more, and any other bound
that the case sets, a `min_length`, a `length`, a bound on a run of digits or of a text's exact
value, left out. It writes exactly `written`, and reads `written` back as the value read (Accepted).
Where `written` is longer than the ceiling, no parser can be made that reads it; where this README
states no ceiling for the case's options, as where each row of the format in the table of ceilings
names a `with` option the case does not set, the case has no figure to lift `max_length` to; and
where it breaks a bound but `max_length` that holds by its default, the case states no figure to
lift the default to: then the reader asks the refused write alone, and no parser is asked to write
`written` or to read it back. A length that this README says counts the value judges no spelling,
and is no part of this exception: the value read is the value written. The ceiling is this
exception's alone: the read again of a value refused for a constraint, and its write again, take
none (Refused, with a constraint).

A bound may judge a text's exact value where the value read is rounded, as a step does: a text that
is a multiple of the step may be read as a value whose own text is not. This README names each such
option of a format under the heading `## The bounds of a text's exact value`, outside this contract,
in a table of `Option` and `Of`: the option in backquotes, and the formats, each in backquotes. Such
a bound has no default. The hub's checker holds the table and the bounds its `check.py` names to
each other, and faults such a bound that has a default. For an accepted case that sets such a bound
and holds `written`, the parser made with the case's options but that one writes exactly `written`,
and reads it back as the value read (Accepted), and the write under the case's options follows the
rule of a write: it refuses as the read of `written` under those options refuses. The suite states
that read. Where the write is refused, it holds a case of the same format and options whose `input`
is that `written`, and whose `refused` is that bound alone. A reader looks for it by its format, its
options and its text among the cases refused for that bound: the accepted case itself, whose
`written` may be its `input`, is none, and nor is a case of another format or of other options.
Where there is one so refused, the reader expects the write of the value read refused for that
constraint, and compares no count; where there is none, the write writes `written`. A reader
computes no step. Where the hub gives its own `write`, the hub's checker holds that each accepted
case whose value it refuses for such a bound has that case.

**A write of a text.** For every case with `input`, a port that has a write of a text asks it of the
parser the case is asked of. Where the case is accepted, the write appends the input exactly as
given: not `accepted`, and not `written`. Where it is refused, the write refuses as the read does,
with the same reason and index, or the same constraint and `count`, and no count where the case
holds none. A case with `octets` asks no write of a text. A write of a range of a larger text counts
a refusal's index from the larger text's start, as a read of a range does; a caller's refusal handed
the range's text alone is handed the index into that text (Indexes and lengths). Which of this
README's formats a port's write of a text answers for is the hub's `docs/surface.md`'s to say. A
format whose value holds its text as given may be written by this write alone: where this README
says so of the format, and not of each case, no case of the format holds `written` or `value`, and a
port's write of its value is asked as the write of that text.

The suite asks a write of a value only of a value a read gives or a `value` case states. A hub
states, for each constraint of a format that writes a value, that a write of a value can break, at
least one `value` case refused for it, and the hub's checker holds it, so that a write that skips a
judgement of its format fails. The write again of a value refused for a constraint on the value
reaches such a write too. A write that skips a judgement only on a path that no case reaches passes
still, and a port's own tests hold it. This README lists each constraint of a format that writes a
value that no write of a value can break, and why, under the heading
`## The constraints no write breaks`, outside this contract, in a table of `Constraint`, `Of` and a
last cell that says why: the constraint in backquotes, and the formats, each in backquotes. No
`value` case is refused for one, and the hub's checker holds both. A README with none has no such
section.

**A write by parts.** Which parts a write takes, and in which types, is each port's own, as a
read's value function is, and no case states them. A port that has a write by parts asks it of
every case whose value its parts can be made from, a `value` or the value read, and holds it to the
case's answer. Parts that make no value, as a month of 13, are the port's own to refuse.

**One answer.** A refused write writes nothing: the text it appends to holds what it held before,
and a destination of octets the octets it held. Every write a port asks of a case gives the case's
one answer, through a host type, its parts, a destination of octets and the write of a text alike,
and the check of a write answers true exactly where the write succeeds.

**A host type that holds less than the value.** A write of a host type that holds less than the
value, as an instant holds no offset, is asked only of the values that type holds exactly, and of
each of those it gives the case's one answer. A value the type cannot hold exactly is no question of
that write: the reader asks it of the port's other writes. A read into such a type is held to the
part of `accepted` that the type holds. What the type loses, and how a caller keeps it, is in the
hub's `docs/differences.md`, as this README says for the format.

**A reader's own tests.** A port's reader proves each comparison it makes, by its own tests and
not by the suite. For each kind of answer it compares, a test gives it a planted answer of that
kind, wrong, in place of the port's, and the reader fails it: the verdict, the reason, the index,
the constraint, the kind of the refusal, the count, the bound where the port's refusal carries
one, the value read, the text written, the check of a write, and a refused write that appends to
its sink. A comparison that no planted answer fails compares nothing. The tests show, too:

- the name a reader records for each question is taken from the call it makes, and the names are
  held to the format's public surface both ways, by reflection, or where a language has none, by
  reading the source or the documentation's data in a test;
- each case is held to the set of entry points its shape must be asked through, and the suite to a
  tally of them;
- each entry point answering wrongly alone fails the reader;
- a ranged entry point is asked inside a larger text, with text on either side, and planted reading
  from the larger text's start and to its end, under each host type it is asked of;
- a caller's refusal, given where the port takes one, is proved to be the one that refuses;
- the end a write into octets answers is planted wrong, and fails the reader;
- a sink that holds text before an accepted write keeps it, and a write that clears it first fails
  the reader;
- every loop of the reader, and of the port's own tests, that advances by an answer of the library
  ends whatever the library answers, and a test plants each answer that would keep it going: a start
  before the last end, an end not past its start, and an end past the range. A fault of the library
  fails a case by name, and does not hang the run or exhaust its memory;
- the case a reader takes as the partner of a bound of a text's exact value is one refused for that
  bound: an accepted case whose `written` is its `input` is not taken for its own partner, and a
  case of another format or of other options is not taken;
- this README's sections are checked inside the entry point that every test uses.

**A writer's reason** is a reason this README lists under the heading `## The writer's reasons`, and
nothing else makes one. The hub lists there each reason a write gives for a value that no read of
the format gives: a year past 9999 where the form has four digits, a lone surrogate in a token. A
name is a writer's reason and a reason of a read only where it is the same fault in both, as a
magnitude past the library's range is, and it then takes a row, and a write gives it as a writer's
reason (The kind of a write's refusal). A reason of a read that a write gives for a value some read
gives, as a digit the case's options bound, takes none. The list is outside this contract and apart
from the reasons of a read, in a table of `Reason`, `Of` and `What is wrong`: the reason in
backquotes, then the formats it is of, each in backquotes. A hub whose formats have none says
`No format of this library has a writer's reason.` in its place. A case refused for a writer's
reason states no index (Indexes and lengths). Each that a case states is a capability of its own
name (Capabilities), and a reason of a read that is no writer's reason is none. The hub's checker
holds the table to the suite: each reason is a writer's reason of each format its row names, a
`value` of each is refused for it, but where its row says no case (below), and each writer's reason
of a format has a row. A reason a port's write gives only for a host value that no value of this
README's shape can state, as an offset with seconds where the shape holds minutes, is no writer's
reason of the suite and has no row: the hub's `docs/differences.md` names it, and the port's own
tests hold it. A value the shape can state is no
such value, however rare: its reason takes a row and a case.

A reason whose value no file of the suite can hold, as a value of more octets than a file is let be,
has a row whose last cell begins `no case:`, with the colon, and then says why. No case states it,
it marks no capability, and no port declares it; the hub's checker holds that no `value` is refused
for it. Each port's own tests hold it, as the hub's `docs/adding-a-port.md` says: the greatest value
written, the next refused for the reason, and the refusal holding nothing of the value. The checker
cannot tell a value no file can hold from a case no one has written. The mark is for the first
alone.

**A refusal's figures** are stated by rule, and only a length's count by a key. A length's bound is
the option the constraint names, as the case sets it or by the default this README states. A limit's
bound is the figure of this README's list of limits (A limit). A bound on the value is the option as
the case sets it, and so is a figure this README states of an option, as an integer's width. A
reader holds a port's count and its bound to these where the port's refusal carries them. Every
library's own refusal for a length carries its count beside its bound, so every port's refusal
carries the count, but a refusal for a length of two units that the value written out broke and the
text did not, which carries the absent figure; a port whose refusal does not carry it yet declares
`count` (Capabilities). The hub's checker holds a count to break its bound, and, where the length
counts the text, to be the code points of the case's text. Of a length of two units it holds a
read's refusal to hold the text's code points where the text breaks the bound and no count where the
text is within it, and a write's to hold a count that breaks the bound. It cannot count the value's
own unit, an identifier after its form or the octets an encoded text decodes to, nor the text a
refused write would have written, nor a run of digits. It cannot judge a `value` by a bound on the
value, set or by default. A hub's `check.py` may give a format its own means of a write, `write`,
and the checker then holds every `value` case of the format to it, both ways: whether it is written
or refused, the reason or the constraint, the text and the count. Without one, a `value` written
past a bound on the value, as a count of seconds past its default `max`, passes it. What else the
checker cannot see, the hub's own `check.py` holds where it can.

What a refusal carries, by this contract, is its reason and its index, or no index where the
reason names no place (Indexes and lengths); or its constraint, and a length's count. A port's own
refusal may also carry three things more that its format hands a caller's refusal beside the text
and its range: the format's form, a host's reason, and a UUID's variant and version bits. It may
carry nothing more of what a caller's refusal is handed, and no case states the three. A refusal
holds nothing of the input, in every port, and is safe to log. Its message states the reason, the
index, counted from the start of the text, and a length or a count. No message, field or cause holds
a character or an octet of the input, quoted or otherwise: no field returns the text, and no
refusal keeps a host's error as its cause. An argument the caller gave, a limit, an index or a code
point, is outside the rule, and so are the three. None of them is a character or an octet of the
input. A UUID's version is four bits of the value and its variant up to three: they are facts of
the value the constraint judged, and the rule against holding the input is of its characters and
octets. A caller that shows its text quotes it itself, with ltr8-unicode-units' quotation. The
words of a message are each port's own, and no case states them. Raising anything else, a refusal
of another type or reason, or any abnormal end, fails the case. A case passes when all of this
holds. Where this README allows a port another answer, a rule that names the port's entry in the
hub's `docs/differences.md` and allows that and nothing wider, a reader holds the port to the rule.

## Capabilities

A capability is a question some cases ask, or a part of an answer some cases state, that a port may
be unable to give. A case's content marks each capability it asks, and there are six kinds:

- `octets`: a case holding `octets`. Reading octets is optional for a port.
- `lone_surrogates`: a case holding a text written as an array of code points, anywhere.
- a writer's reason, named as the reason is: a `value` case refused for that reason, one of its
  format's writer's reasons, a reason of a read too or not. A port whose value cannot hold what the
  writer refuses for that reason lacks it. A `value` refused for a reason of a read that is no
  writer's reason marks none.
- `write_options`: a `value` case holding an option that this README's list of the writer's
  options does not hold for its format. The list is under the heading `## The writer's options`,
  outside this contract, in a table of `Option` and `Of`: the option in backquotes, then the
  formats whose every port's write takes it, each in backquotes. It holds only options this README
  listed as a writer's at version 2. A hub with none says
  `No option of this library is a writer's.` in its place. The hub's checker holds the list and
  the writer's options its `check.py` names to each other. A port whose write takes no options
  lacks `write_options`.
- a capability of the hub's own, which its README states in one sentence: what in a case's content
  marks it, and what a port lacks that cannot ask it.
- a capability of an answer: `write_reasons`, which a `value` case that is refused marks, and
  `count`, which a refusal holding `count` marks. A port lacks `write_reasons` whose write's
  refusal carries no reason or constraint as data, and `count` whose refusal for a length carries
  no count. A read's refusal for a length of two units that holds no count marks nothing.

The hub's README lists each capability a case of its suite marks, under the heading
`## The capabilities`, in a table of one row a capability: its name in backquotes, then the number
of cases it marks. The two capabilities of an answer have their rows in every README, at 0 where
no case marks one. A port declares each capability it lacks, and the hub's `docs/differences.md`
states each port's declarations. A reader is given its port's declarations. It skips exactly the
cases a declaration marks, and judges every other, but a capability of an answer skips no case: a
reader whose port declares `write_reasons` holds every refused write, of a case or asked by a rule
above, to the verdict alone, and one whose port declares `count` compares no count. A port may
declare a capability of an answer whatever the suite marks, since the rules above ask refused
writes and counts of cases that mark neither. A declaration of any other capability that marks no
case of the suite fails the reader, and so does a skip that no declaration marks. No other case is
skipped.

## A limit

A limit is a refusal that no option moves (`docs/limits.md` of ltr8-io-standards): its receiver
must store the value another way, or use another reader. The case format has no kind of refusal for
it.

- The hub's README lists its limits under `## The limits`, outside this contract. A table of
  `Refusal`, `Reads`, `What it holds` and `Bound` has a row for each: the reason or constraint in
  backquotes, and the formats it applies to. A hub with no limit says `No refusal of this library
  is a limit.` in its place. A second table, of `` `max_length` of ``, `Default` and `Ceiling`,
  gives the ceiling of each format that holds a `max_length`, eight times its default. A row's
  first cell names its formats, each in backquotes, and may go on with `with` and one or more
  options, each in backquotes, each an option of each of its formats: its default and its ceiling
  are then a case's only where the case sets each of those options, to other than `false`.
- A limit is a refusal of a read: its remedy is another reader. A writer's reason that is no
  reason of a read is no limit, and a row of one is a fault. A write refused for a limit's
  constraint, or for a limit's reason that is no writer's reason, gives the port's limit refusal,
  as its read does. A write that meets what a read calls a limit, where its name is a writer's
  reason of the format, gives it as a writer's reason (The kind of a write's refusal).
- A case refused for a limit states its refusal as any other: a `reason`, or a `constraint`.
- A reader maps the list onto its port's kind of refusal, and the cases need no other key. A
  limit's bound is the figure the list states. A refusal for a `max_length` at its ceiling holds
  its `count` as every refusal for a length does.
- A `max_length` past its ceiling builds no parser: a case that sets one holds no `input`, `octets`
  or `value`, and is refused its options. So no parser reads a text longer than the ceiling of a
  `max_length` on the text, and none writes one: a case states of such a text a refusal alone, of a
  read, of a write of a value, or of the write of the value read where its `written` is past the
  ceiling (Judging a case, A spelling out of bounds).
- The hub's checker holds the list to the suite: each reason or constraint is one of each format
  the row reads, and a text of each format is refused with it; each ceiling is eight times its
  default, and each option a row names after `with` is one of its formats; each format with a
  `max_length` has a row, whose default the hub's `check.py` names; and a case that sets a
  `max_length` past its ceiling holds no subject.

## Families

A family's name says the format it asks and what it aims at. A family whose answers rest on a
choice the library makes where its standard leaves one open, or on a place where the library
departs from its standard, is named `choice-…`, and its row in this README's table names the
document that makes the choice. Where such a choice is met within a family of the standard's
answers, this README lists it instead, under the heading `## The choices`, in a table of one row a
choice whose last cell names, each in backquotes, the ids of the cases that rest on it; the hub's
checker holds each id to the suite. A hub with no such choice has no such section. Every other
answer is the standard's.

A case on which a port and the standard, or the suite's own derivation, disagree is not in the
suite. It is in `../disputed/`, laid out as a family's file, each case holding after its other keys
a `dispute`: a string saying what each side answers and the clause of the standard. No reader reads
that directory; it waits for the owner's ruling, and then moves into the suite or out of the hub.

## When the suite and a reader disagree

A reader fails, as a fault of the suite and not as a case, on anything this README does not
describe:

- in the README: no line stating the version, or a version the reader does not read;
- in the directory: an entry whose name ends in `.json` that is not a regular file; no file; no
  case in any file;
- in a file: a byte that is neither printable ASCII nor a line feed, or a byte order mark; a breach
  of strict JSON, where the reader's parser can tell; `null`; a `family` that is not the file's
  name;
- a key this README does not name, in a file, a case or a refusal; a key it requires that is
  missing; a case holding two of `input`, `octets` and `value`, or two of `refused`, `accepted` and
  `written` where one is allowed;
- a value of the wrong kind: a number that is no integer, a string holding a lone surrogate, an
  array of code points holding none where a text is, an `octets` that is no lower-case base16;
- a format, an option, a reason or a constraint this README does not list for the format; a writer's
  reason that is no reason of a read of the format, beside `input` or `octets`;
- a `count` beside a refusal that is not for a length, or a refusal for a length without one, but
  a read's of a length of two units that the text is within, where a `count` is the fault;
- an id not of the form `FAMILY.NAME` of its file's family, or an id that appears twice.

A fault in a file fails the reader. Whether it goes on to judge that file's well-formed cases is
its own choice; it judges every other file.

## What a reader reports

A reader reports how many files it read, how many cases it ran, how many passed, how many it
skipped for each capability its port declares, each capability of an answer it declares, each
fault with its file, and, for each case that failed, its id and what differed: the expected and
the actual verdict, reason, index, constraint, count, value or text, and the entry point that
answered so, a write among them. It passes only when no case failed and the
suite held no fault.
<!-- common: end -->

## The formats

Six formats, each of which reads a text and writes a value.

| Format | Reads | Standard | `accepted` holds |
|---|---|---|---|
| `date` | `YYYY-MM-DD` | RFC 3339 section 5.6 `full-date` | `year`, `month`, `day` |
| `time` | `HH:MM:SS`, a fraction, an offset | section 5.6 `full-time` | `hour`, `minute`, `second`, `nanosecond`, `offset_minutes`, `unknown_offset` |
| `date-time` | a date, `T` or `t`, a time | section 5.6 `date-time` | the fields of both |
| `duration` | `-`?`P`, a week alone, or a day and a time part | XML Schema 1.1 Part 2 section 3.4.27 `dayTimeDuration`, RFC 3339 Appendix A `dur-week` | `nanoseconds` |
| `period` | `-`?`P`, years and months | XML Schema 1.1 Part 2 section 3.4.26 `yearMonthDuration` | `months` |
| `epoch-seconds` | `-`? and digits, a count of seconds from the epoch | POSIX.1-2024 XBD section 4.19, Seconds Since the Epoch, in the form ltr8-io/ltr8-datetime#58 rules (A count of seconds) | `seconds`, `text`, and in some cases `date_time` |

A case reading a text holds `input` or `octets`, and every accepted case holds `written`.

The rest of this section is of the first five. A count of seconds has a section of its own.

- **A value read** is the fields the library's value function receives, each an integer but
  `unknown_offset`, a boolean, and `nanoseconds`, a string. `nanosecond` is the fraction in
  nanoseconds, its digits padded to nine. `offset_minutes` is the offset as written, in minutes as
  RFC 3339 writes it, east positive, to `±23:59` (1439): `Z`, `z`, `+00:00` and `-00:00` are all
  `0`. `unknown_offset` is true where the local offset is not known, and false for every other
  offset; which of the four spellings it is true for is the reading of `Z` (The reading of `Z`).
  A duration is one signed count of nanoseconds, `nanoseconds`, in decimal digits with `-` before a
  negative count, no leading zero, and `0` for zero: `-PT1.5S` is `"-1500000000"`. A period is a
  signed count of months, a year twelve.
- **A port with no value function** gives the same fields of the value its read answers: those of a
  type of its own, or those its host's type gives in the offset as written, and never at UTC. A
  host's type that has no unknown offset is marked in the port's own way, and the reader asks for
  the mark.
- **An offset past `±18:00`** is read by a port whose value cannot hold it as
  [`docs/differences.md`](../../docs/differences.md) allows under *An offset past ±18:00*, and in
  no other way: the fields its value function receives, and the text it writes from them, are as
  stated.
- **A text** is ASCII digits and the format's letters and separators: a character beyond ASCII,
  a full-width digit among them, is refused where it stands. `T`, `t`, `Z` and `z` are read in
  either case, as RFC 3339 section 5.6's note allows; a duration's and a period's letters are upper
  case only.
- **Octets** are read where a text's UTF-8 is. `octets` cases are octets that are no UTF-8, refused
  at the first octet out of place, the index counting octets; an octet beyond ASCII is out of place
  wherever it stands. Each is judged alone, whether it begins a character, continues one or does
  neither, so one that continues nothing is refused at its own place, after a text that is
  complete as elsewhere.
- **`written`**, in a case reading a text, is the text the library writes from the fields read; in
  a `value` case, the text it writes of the host's value the reader makes from the fields (below).
  The date and time fields are in two digits, the year in four, a fraction in the fewest digits
  that state it and none for zero, and an offset of zero as the reading of `Z` writes it (The
  reading of `Z`); a duration in hours, minutes and seconds, hours carrying every day and week
  (`P3W` is `PT504H`), zero components left out, zero `PT0S`; a period in years and months, years
  carrying every twelve months, zero `P0M`, XML Schema 1.1 Part 2 Appendix E.2's canonical text
  (`duYearMonthCanonicalFragmentMap`). A duration's text is the library's choice: Appendix E.2's
  `duDayTimeCanonicalFragmentMap` states a canonical text that carries days (`P21D`), and the
  library writes hours carrying them, because an hour is no unit a consumer reads as nominal. A
  calendar-aware consumer adds a `D` as a wall-clock day, so that `P21D` across a change of daylight
  saving time is not 504 hours there. Either way a value has one text. The `choice-writing` family
  states the library's.

A case holding a `value` asks the format's writer to write it: the reader makes its host's value
from the fields and writes it as text. A value has the fields of a value read, and may hold what
no read gives, where a host's value is wider than the form: a date's `year` of any sign, a
duration past 2^63 - 1 nanoseconds, a period's `months` outside 32 bits. `unknown_offset` is true
only in a `time` or a `date-time` whose `offset_minutes` is 0, and `offset_minutes` is within
`±18:00` (1080). A `value` case may hold `options`, any of its format's (The options), and is
asked of the parser made with them. It answers `written`, or a refusal that names no index: a
writer's reason (The writer's reasons), or the reason or the constraint that the read of the text
it would write gives (The options, A write).

## The writer's reasons

A write refuses a value the form cannot spell, or the library cannot hold, for one of these, and
names no index:

| Reason | Of | What is wrong |
|---|---|---|
| `YEAR` | `date`, `date-time` | a year outside `0000` to `9999`, which the form cannot write |
| `MAGNITUDE` | `duration` | a magnitude past 2^63 - 1 nanoseconds, the library's range, which no duration read has |
| `MONTHS_RANGE` | `period` | a number of months outside -2^31 to 2^31 - 1, the library's range, which no period read has |
| `FRACTION` | `epoch-seconds` | a fraction of a second, which the form cannot write (A count of seconds) |

A port gives each with its refusal for a value it cannot write, which
[`docs/surface.md`](../../docs/surface.md) names under A date, time or date-time with no text, A
duration or period with no text and A count of seconds with no text. `YEAR` and `FRACTION` are a
writer's alone: no read gives either.
`MAGNITUDE` and `MONTHS_RANGE` are reasons of a read too, of a text past the same range, and the
same fault: a read gives each with the port's limit refusal (The limits), and a write gives each, of
a value past the range, with its refusal for a value it cannot write.

A port whose value cannot hold what one of these refuses lacks that reason's capability. One whose
value holds some of it lacks the capability too, and its own tests write what it holds: a signed
64-bit count of nanoseconds holds -2^63, which is past the range and refused for `MAGNITUDE`.

A writer's reason is judged first, before the lengths and every option (The rule of a write). Here
`writing-options.writer-reason.1` to `.5` state it: `MAGNITUDE` under a `max_length` of 5,
`MONTHS_RANGE` under a `max_length` of 12, and `YEAR` of a date under a `max` and of a date-time
under a `max` and under a `min`, each of whose text would break that option. So do
`epoch-seconds-writing.options.29` and `.30`, `FRACTION` under a `min_length` and under
`max_digits`, and `epoch-seconds-writing.fraction.10` to `.15`, past the default `max` or `min` as
well, are refused for `FRACTION`.

A reason a port's write gives only for a host value that no value of this README's shape can state
is no writer's reason of the suite and has no row (A writer's reason, in the contract above). A
value of this README holds its offset in whole minutes and a period as its months, so
`OFFSET_SECONDS`, of an offset with seconds, and `DAYS`, of a period with days, are not rows: the
hub's [`docs/differences.md`](../../docs/differences.md) names each, as An offset with seconds and A
period with days, and the port's own tests hold it.

## The writer's options

A write takes every option of its format (The options). The option this README listed as a
writer's at version 2 of the case format is the one a `value` case may hold and mark no capability:

| Option | Of |
|---|---|
| `z_reading` | `time`, `date-time` |

A `value` case holding any other option marks `write_options` (The capabilities).

## The bounds of a run of digits

| Option | Of | Reason |
|---|---|---|
| `max_digits` | `epoch-seconds` | `DIGIT` |

A count whose digits pass `max_digits` is refused for `DIGIT`, a reason of a read, by its read and
by its write alike. A write gives it with the read's kind, the port's syntax refusal, and no index
is compared (The rule of a write); `DIGIT` is no writer's reason. Which reason a digit past the
bound gives awaits a ruling (The choices).

## A count of seconds

`epoch-seconds` reads a count of seconds from 1970-01-01T00:00:00Z, leap seconds not counted:
POSIX's Seconds Since the Epoch (POSIX.1-2024, XBD section 4.19), in which "each and every day shall
be accounted for by exactly 86400 seconds". POSIX leaves a negative count undefined: "If the year is
<1970 or the value is negative, the relationship is undefined." This format reads one as RFC 9651
section 3.3.7 does: "Dates have a data model that is similar to Integers, representing a (possibly
negative) delta in seconds from 1970-01-01T00:00:00Z, excluding leap seconds." Its text is `["-"]
1*DIGIT`: an optional `-`, then ASCII digits, with no leading zero unless `allow_leading_zeros` is
set. `-0` is 0. It has no `+`, no fraction and no exponent. The form is the one
ltr8-io/ltr8-datetime#58 proposes and the owner accepted
([`docs/surface.md`](../../docs/surface.md), A count of seconds). RFC 9651's `sf-date` is `@` and
such a count, of at most fifteen digits and with leading zeros allowed, and RFC 7519's NumericDate
is such a count as a JSON number, which may hold a fraction.

**A value read**, `accepted`, holds:

- `seconds`: the count, an integer.
- `text`: the count's canonical text, the one the writer writes: `-` before a negative count, then
  digits, no leading zero, and `0` for zero. `007` read with `allow_leading_zeros` is `7`, and `-0`
  is `0`. Which text this answer is awaits a ruling (The choices).
- `date_time`, in some cases alone: the count as a date-time of the unknown offset, as the
  `date-time` writer writes it under `rfc9557`, so ending in `Z`. Only a count in the years 0000 to
  9999 has one. Whether a port converts a count so awaits a ruling (The choices).

**A port's reader** asks every read of the format for each of its three answers, and holds each to
the case:

- the count, the host's integer, equals `seconds`;
- the text equals `text`;
- the instant, the host's type for one, names the instant of `seconds`: its whole seconds from the
  epoch equal `seconds`, and it holds no fraction of a second;
- where `accepted` holds `date_time`, the port's conversion of the count to its date-time of the
  unknown offset, written by its `date-time` writer with no option, is exactly `date_time`. A case
  without it asks nothing of the conversion.

A refused case is refused alike by the read of each answer: the same reason and index, or the same
constraint. `written` is the text the writer writes given the count, and given the instant, through
each writer the port has. Every port's instant, the Java's and the Python's on their `main` and the
others' as proposed, holds every count a parser admits ([`docs/surface.md`](../../docs/surface.md),
A count of seconds), so no read of an instant is refused where the case accepts the count.

**A value written**, `value`, holds `seconds`, the whole seconds toward the past, an integer, and
`nanosecond`, the fraction after them, from 0 to 999,999,999, as a Java `Instant` holds them:
-1.5 seconds is `seconds` -2 and `nanosecond` 500000000. The reader makes the port's instant of the
two and writes it, and where `nanosecond` is 0 it writes the count `seconds` too, through the writer
of the integer where the port has one. The writer writes `-` and digits, no leading zero, and
refuses a value with a fraction, for `FRACTION`, so that a write loses no part of a value unasked. A
port whose value to be written holds no fraction lacks the capability `FRACTION`. The case format
states no integer past 2^53 - 1, so no case writes a count past it. A count is written under the
case's options and judged as the read of its text is (The options, A write): one past the default
range is refused for `min` or `max`, as `epoch-seconds-writing.written.9` to `.14`, `.17` and `.18`
are; one of more digits than `max_digits` for `DIGIT`; and one whose text breaks a length for that
length. Within a wider bound that the case sets a count past the default range is written, as
`epoch-seconds-writing.options.26` and `.27` are; and under an `exclusive_max` alone, which
replaces the default `max` (The choices), as `.28` is. A fraction is refused for `FRACTION` before
any option, as `.29` and `.30` are. The writer writes no leading zero under `allow_leading_zeros`,
so a `min_length` that a text read reaches by its zeros alone refuses the write.

**A read of a range.** A case holds no range. A reader puts each text into a larger one: before the
range a digit and a character beyond U+FFFF, `5` and U+1F600, and after it the digits `00`. A port
that counts an index in another unit, or reads past the range's end, is then found. A refusal's
index counts from the larger text's start, and a length is the range's.

**The value judged.** To have the value of a case refused for a bound, the reader reads the text
again with the case's options, `min`, `exclusive_min`, `max` and `exclusive_max` left out and `min`
-999999999999999 and `max` 999999999999999 put in their place, since the default range would refuse
it again. Where the count is past those, no read gives it, and no judgement is asked. The reader
writes the value read again under all the case's options, and the write is refused for the case's
bound, or for a length the case sets that its text breaks (The options, A write).

**The bound on the digits.** The owner, 2026-12-22, on ltr8-io/ltr8-datetime#58: "\"ltr8-datetime: a
digit bound for the Date.\" agree.. don't put a dependency on ltr8-number though." The words in the
inner quotation marks are the heading the point was put to the owner under. So the format has a
bound on its digits as written, an option unset unless given, and the library reads and counts its
own digits. Its name, its range and its refusal await a ruling. The suite proposes `max_digits`
([`docs/surface.md`](../../docs/surface.md), A count of seconds), and the family
`epoch-seconds-digits` is written to these proposals:

- It counts every digit written, leading zeros among them, and not the sign, as RFC 9651 section
  4.2.4 counts an Integer's: "If type is "integer" and input_number contains more than 15
  characters, fail parsing." `0000000000000001` is sixteen digits, and `-000000000000001` fifteen.
- A digit past the bound is refused for `DIGIT`, the format's one syntax reason, at its place: the
  first character that no text of the format holds there. Under 15, `1000000000000000` is refused at
  15 and `-1000000000000000` at 16. Which reason this is awaits a ruling (The choices).
- It is of the form, and so judged in the scan from the left, after the lengths and before the
  bounds on the count. A text the lengths refuse is refused for them whatever its digits. A fault of
  the form before the bound's place is refused where it stands. A count past the bound is refused
  for `DIGIT`, and not for `max` or `min`, though its value may be past them too.
- Where `allow_leading_zeros` is not set, a leading zero is refused at the digit after it, which is
  never after the bound's place. Under a bound of 1, `00` is refused at 1 for the leading zero and
  for the bound alike, so the two are one answer.
- It is 1 to 512, the greatest `max_length`. 0, a negative figure and one above 512 make no parser.
  A bound above the `max_length` in force is one no text reaches, and makes a parser. Both await a
  ruling (The choices). A bound equal to it makes a parser under either reading, and no text reaches
  it either.
- Options that admit no count with it, as a `max_digits` of 1 and a `min_length` of 3 do, make a
  parser that refuses every text, as other options that admit nothing do (The options).

**RFC 9651's setting.** A caller that reads RFC 9651's Date (section 4.2.9) takes the `@` and reads
the rest with this format, `allow_leading_zeros` set and `max_digits` 15. RFC 9651's range,
±999,999,999,999,999, is the widest bounds, `min` -999999999999999 and `max` 999999999999999, which
fifteen digits never pass. The default range instead, the years 0000 to 9999, holds the years 1 to
9999 that section 3.3.7 requires a parser to support, and refuses a count past it for `min` or
`max`, which the working group's tests allow (`can_fail`). The group `rfc9651` holds both settings
over the working group's `date.json` (httpwg/structured-field-tests at `d2631437`), each raw text
without its `@`, and over the edges of section 4.2.4: fifteen digits and sixteen, signed and not,
and led by zeros. Each answer is this library's. Every text a test must fail is refused:
`1659578233.12` for `DIGIT` at 10, since no fraction is read, where RFC 9651 fails it as a Decimal;
`1000000000000000` and `-1000000000000000` for `DIGIT` at the sixteenth digit; and the empty text,
`-`, ` 12345678` and `abc`. `-0` is accepted as 0 and written `0`, the test's canonical `@0`.

## The reading of `Z`

An offset is a known number of minutes, 0 included, or the unknown offset: the time is known in
UTC, and the offset to local time is not. A value says which, in `offset_minutes` and
`unknown_offset`, and the unknown offset has `offset_minutes` 0. The instant of a value, every order
and every bound are the same whichever it is, so the reading of an offset moves no bound's answer.

RFC 3339 section 4.3 as first written says that `-00:00` is the unknown offset, and that `Z` and
`+00:00` imply that UTC is the preferred reference. RFC 9557 section 2.2 updates it: `Z` says that
UTC is known and the local offset is not, and `+00:00` alone says that UTC is the preferred
reference. A trailing `Z` has two meanings, so the reading is an option of a `time` and a
`date-time`, and of their writers:

| Option | Of | Admits |
|---|---|---|
| `z_reading` | `time`, `date-time` | `rfc9557`, the default, or `rfc3339` |

It is no constraint: no value breaks it, and no case is refused for it. A text is read under it as
the table says, and the same text is written under it as the second table says. `date`, `duration`
and `period` have no offset and no such option.

| Text | `rfc9557` (the default) | `rfc3339` |
|---|---|---|
| `Z`, `z` | `offset_minutes` 0, `unknown_offset` true | `offset_minutes` 0, `unknown_offset` false |
| `+00:00` | `offset_minutes` 0, `unknown_offset` false | `offset_minutes` 0, `unknown_offset` false |
| `-00:00` | `offset_minutes` 0, `unknown_offset` true | `offset_minutes` 0, `unknown_offset` true |

| Value | `rfc9557` (the default) | `rfc3339` |
|---|---|---|
| `offset_minutes` 0, `unknown_offset` true | `Z` | `-00:00` |
| `offset_minutes` 0, `unknown_offset` false | `+00:00` | `Z` |

Every other offset is read and written as `+hh:mm` or `-hh:mm` under both, with `unknown_offset`
false. The writer takes the same option as the parser, and a value does not keep it: a text that is
read under one setting and written under the same gives back the meaning of the text it was read
from. A text of `Z` is written `Z` under `rfc9557` and under `rfc3339` alike, `+00:00` is written
`+00:00` under `rfc9557` and `Z` under `rfc3339`, and `-00:00` is written `Z` under `rfc9557` and
`-00:00` under `rfc3339`. A caller who reads under one setting and writes under the other changes
what the text says.

A case with no `options` is read and written under `rfc9557`. A case with `options` is read under
the `z_reading` it names, or under `rfc9557` where it names none, and where it holds `written`, the
port's writer is given the same `z_reading`. A `value` case writes under the `z_reading` its
`options` name, or under `rfc9557` where it holds none. The reading of `Z` changes no refusal: the
reason and the index of every text refused are the same under both, and so is every constraint.

A value made from a host's value follows one rule in every port (`docs/surface.md`, An offset of
zero): a bare instant is the unknown offset, and a value that names an offset other than 0 is a
known one. A 0 is known where the host's value tells it from the unknown offset, and is the
caller's to say where it cannot. A case states a value by its fields, so none states that rule.

A host type of a time or a date-time that holds no offset, as an instant or a local time of day,
holds less than the value, and its write is asked only of the values it holds exactly (A host
type that holds less than the value, in the contract above). It writes the value at an offset of
zero, as the unknown offset or a known 0, as the port's format says; the offset the type does not
hold is lost, and a caller keeps it by writing a type that holds one. The hub's
[`docs/differences.md`](../../docs/differences.md), A write of a type with no offset, says what each
port's such type loses.

A port whose writer or conversion takes a host value that holds no mark and whose offset is 0
leaves the meaning of that 0 to the caller, with no default (`docs/surface.md`, An offset of zero).
A case states `unknown_offset` in its `value`, and a reader of such a port gives it as the caller's
choice, so the cases of both choices are the value cases of a time or a date-time whose
`offset_minutes` is 0, in `choice-z-reading` (both, under each reading), `choice-writing` and
`host-values`; no case is added for it.

A port whose value holds no mark of the unknown offset states what it answers in
[`docs/differences.md`](../../docs/differences.md), and its value function and its writer from
fields hold every case.

## The length of a text

A `duration`, a `period` and an `epoch-seconds` hold the length of the text they read to two
options, before any character is read. Each is an integer.

| Option | Admits | Where a case does not set it |
|---|---|---|
| `min_length` | a text of at least this length, 0 or more | any length |
| `max_length` | a text of at most this length, 1 to 512 | 64 |

The length is the code points of the text (Indexes and lengths). A span and a count are ASCII, so
the unit changes no answer of theirs, but only why a text beyond ASCII is refused: for its length
where its code points break an option, and otherwise for its form. A read of a range holds the
range's length, and a read of octets that of the code points they decode to.

A text of a length they refuse is refused for that, whatever else is wrong with it, naming the
option and no index, and holding the text's code points as its `count`. The refusal is a constraint
on the text: there is no value to judge or to hand back.

The default and the upper bound are the library's own: no standard bounds a span's digits. Every
value the library reads has a text of 27 characters or fewer, so a longer one is led by zeros. A
limit of `n` code points admits at most `4n` octets of UTF-8, or `2n` UTF-16 units.

The lengths hold a write as they hold a read: the text a write would write is held to them, and a
write whose text breaks one is refused for that option, with the text's code points as its `count`
(The options, A write). A duration's text may be longer than the one it was read from, as `P3W` is
written `PT504H`, and a count's or a period's shorter, as `007` is written `7` and `P12M` `P1Y`.
Fourteen accepted cases state a `written` that a length of their own breaks, the contract's
spelling out of bounds: `choice-length-limit.duration.upper-bound.10`,
`choice-length-limit.duration.set.7`, `.set.20` and `.set.25`,
`choice-length-limit.duration.shortest.1` and `choice-length-limit.duration.first.2`;
`choice-length-limit.period.upper-bound.10`, `.set.7`, `.set.20`, `.set.25` and `.first.2`; and
`epoch-seconds-length.upper.10`, `epoch-seconds-length.least.2` and
`epoch-seconds-length.set.19`. A reader expects the write of each value read refused for that
length, with the code points of `written` as its `count`.

A count's lengths are a duration's, by ltr8-io/ltr8-datetime#58. The longest count a parser admits,
`-999999999999999` at the widest bounds, is 16 characters, so a text of a count that is longer is
led by zeros, or is past every bound. A count's text written is never longer than the one read.

A `date`, a `time` and a `date-time` have neither option, since their form bounds them: the longest
read are 10, 24 and 35 characters.

## The reasons a text is refused for

Each names an index, of the code point (of the octet, for `octets`) it was found at.

**A date, a time and a date-time.** The form is judged from the left first: a date is `dddd-dd-dd`,
a time `dd:dd:dd`, then `.` and one or more digits if a `.` follows, then `Z`, `z`, or `+` or `-`
and `dd:dd`; a date-time is a date, `T` or `t`, and a time. Then the fraction's length, then each
field from the left: month, day (the proleptic Gregorian calendar's, year 0000 a leap year), hour,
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

**A count of seconds** is judged for its length, then for its form from the left, then for its
bounds in the order of the table of options. That is the order this README gives every format (The
options), and the issue gives the count its lengths "as a duration's". Its text is read from octets
too, as the other formats' are: octets are read where a text's UTF-8 is, and an `octets` case,
octets that are no UTF-8, is refused at the first octet out of place, the index counting octets,
where an octet beyond ASCII is out of place wherever it stands. Reading octets is optional for a
port (Capabilities). Its one reason:

| Reason | What is wrong | `index` |
|---|---|---|
| `DIGIT` | the first character that no text of the format holds there: one that is no ASCII digit, where a digit or the end is wanted, as in `+1`, `1.5` and `1 `; a digit after a leading `0` where `allow_leading_zeros` is not set, as in `007` and `-00`; a digit past `max_digits`, as the sixteenth of `1000000000000000` under 15; and the end, where no digit has come, as in the empty text and `-` | that character, or the text's length |

**A duration** is judged from the left for its form, then for its fraction's length, then for its
magnitude: an optional `-`, `P`, then digits and `W` standing alone, or digits and `D`, or neither;
then, if anything follows, `T` and one or more of digits and `H`, `M`, `S` in that order, the
seconds alone with `.` and digits; nothing after `S`. **A period**: an optional `-`, `P`, then
digits and `Y`, digits and `M`, or both in that order, and nothing after `M`.

| Reason | What is wrong | `index` |
|---|---|---|
| `DIGIT` | no digit where one belongs: after `P` with no component, after a duration's `T`, after a component of its time part that others may follow, after `.`, after a period's `Y` | that character |
| `DESIGNATOR` | a character where a designator or the `P` belongs, a lower-case one among them; in a duration, after a day, anything but `T`, and after a fraction's digits, anything but `S`; in a period, a `T` after digits | that character |
| `COMPONENT` | a component the format does not hold: in a duration, `Y` or `M` after the digits that follow `P`; in a period, `W` or `D` after digits, or a `T` where a component begins | that character |
| `ORDER` | a designator out of order or repeated | that designator |
| `END` | the text ends where the form goes on | the text's length |
| `TRAILING` | a character after `W`, a duration's `S` or a period's `M` | that character |
| `EMPTY` | no component: `P` and `-P`, and a duration's `PT` and `-PT` | the text's length |
| `FRACTION_LENGTH` | ten fraction digits or more | the tenth digit |
| `MAGNITUDE` | a duration past 2^63 - 1 nanoseconds either side of zero | the first digit of the component that carries the sum past it |
| `MONTHS_RANGE` | a period past `2147483647` months, or `-2147483648` | the first digit of the component that carries the sum past it |

## The options

A parser of each read format takes options, each unset until given, but `z_reading`, which holds
`rfc9557` until given, and a count's `min`, `max` and `max_length`, which hold their defaults. A
bound is a text of the format, and a count's an integer; the others are integers or texts of the
format as the table says, and `z_reading` one of two names. The two of a length are judged
before the text is read. A text refused for its form is refused for that next, and an accepted value
is judged against each other option in the table's order, the first it breaks named as the
constraint.

| Option | Of | Admits |
|---|---|---|
| `min_length`, `max_length` | `duration`, `period`, `epoch-seconds` | a text of that length (The length of a text) |
| `allow_leading_zeros` | `epoch-seconds` | a count led by zeros, as `007` and `-00`, where it is `true` |
| `max_digits` | `epoch-seconds` | a count of at most that many digits as written, leading zeros among them and the sign not, refused for `DIGIT` past it (A count of seconds) |
| `fraction_digits` | `time`, `date-time`, `duration` | a fraction that is a whole number of 10^-n seconds, n from 0 to 9 |
| `min` | all six | the bound and after |
| `exclusive_min` | all six | after the bound |
| `max` | all six | the bound and before |
| `exclusive_max` | all six | before the bound |
| `multiple_of` | `duration`, `period` | a magnitude that is a whole multiple of it |
| `z_reading` | `time`, `date-time` | no value: it says how `Z` is read and written (The reading of `Z`) |

Before and after are the time line's order: a time by its time of day at UTC, the offset as written
taken from it, modulo a day; a date-time by its instant; a duration by its signed length; a period
by its signed months. A parser is not built, and the case is `{"options": true}`, where `min` and
`exclusive_min` are both set, or `max` and `exclusive_max`; where the lower bound is after the
upper, or at it where either is exclusive; where `fraction_digits` is outside 0 to 9, or
`max_digits` outside 1 to 512; where `multiple_of` is zero or negative; where `min_length` is
negative, `max_length` is 0, negative or above 512, or `min_length` is above `max_length`, set or by
default. A 0 is an option that is set, and none left out. Options that admit nothing in another way
make a parser that refuses every text, as a `min` of `P1M`, a `max` of `P2M` and a `multiple_of` of
`P3M` do, or an `exclusive_min` of the last time of the day. Options are the library's own surface,
which no standard speaks of; their answers are this README's.

**A write.** A write takes the same options as the read. It judges a writer's reason first, before
the lengths and every option (The rule of a write). It judges any other value as the read of the
text it would write is judged: the two of a length first, against that text's code points; then,
for a count, its digits against `max_digits`; then each other option in the table's order, the
first the value breaks named as the constraint. It refuses for the first it meets, with the refusal
that read would give, and names no index: a length with the text's code points as its `count`, a
count's digits past `max_digits` for `DIGIT`, a bound for its option. So `PT3H` under a `min_length`
of 5 and a `max` of `PT2H` is refused for `min_length`, with a `count` of 4, and not for `max`. The
value of a case refused for a constraint on the value, written again under all the case's options,
is refused for that constraint, or for a length the case sets that its text breaks: the value of
`choice-length-limit.duration.first.3`, refused for `max`, is written `PT6S`, of 4 code points,
under a `min_length` of 8. The family `writing-options` states writes under options of the first
five formats, and `epoch-seconds-writing` of a count, each with values refused for a writer's
reason under a length or a bound that their text would break. No case refused for a constraint on
the value read has a value whose text, written again, breaks the `max_length` held by its default
(Refused, with a constraint, in the contract above): the longest such text is 27 code points of a
duration, 14 of a period and 16 of a count, against 64, and `write_cases.py` stops on a case that
would be one.

**The options of a count.** `allow_leading_zeros` is a boolean, off where it is unset and where it
is `false`, and the standard's reading is off. It says how a text is read and is no constraint: the
text it does not admit is refused for `DIGIT`. So does `max_digits`, an integer unset unless given,
whose figure is a count of digits (A count of seconds). Where neither `min` nor `exclusive_min` is
set, the lower bound is `min` -62167219200, 0000-01-01T00:00:00Z; where neither `max` nor
`exclusive_max` is set, the upper bound is `max` 253402300799, 9999-12-31T23:59:59Z: the years of
the other formats. A count past either is refused for that `min` or `max`. A bound that is set may
reach ±999,999,999,999,999, RFC 9651's range of an Integer, and a bound past it by its own figure
makes no parser, an exclusive one among them, since the issue says "a bound past it makes no
parser". A count past the widest, which the group `overflow-widest` reads with bounds set at the
widest, is refused where no option moves it, which the test of `docs/limits.md` in ltr8-io-standards
would call a limit. It is answered as the constraint `MIN` or `MAX` because the issue's point 5,
accepted, says "No limit", and that answer rests on point 5. When the parser is made a bound that is
set is compared with the other side's, set or by default, as `min_length` is with `max_length`: a
`min` of 300000000000 with no upper bound set makes no parser, nor does an `exclusive_min` of
253402300799. Options that build and admit no count, as an `exclusive_min` of 5 and an
`exclusive_max` of 6 do, make a parser that refuses every text. Two of these readings await a ruling
(The choices).

A language whose options are fields with a zero value tells a 0 from one left out, as with a pointer
in Go. A port whose type for an option cannot hold a number that a case states cannot be given it,
and that is its refusal. 291 cases state an option below 0, 281 of them a count's bound, which is
signed. Ten state a length, `fraction_digits` or `max_digits` below 0, which an unsigned integer
cannot hold: `choice-length-limit.duration.refused.1` and `.2`,
`choice-length-limit.period.refused.1` and `.2`, `options.time.124`, `options.date-time.77`,
`options.duration.147`, `epoch-seconds-length.refused.1` and `.2`, which the capability
`epoch_seconds` marks, and `epoch-seconds-digits.refused.2`, which `max_digits` marks too. Its
reader passes those it asks, as cases run and not skipped, and asserts their number.

## The capabilities

`epoch_seconds` is the hub's own: a case whose `format` is `epoch-seconds` marks it, and a port that
has no such format lacks it. A port that declares it skips every case of that format and no other,
so it is never asked to pass a case by leaving out an option. `max_digits` is the hub's own too: a
case of that format whose `options` hold `max_digits` marks it, and a port whose parser of a count
has no such option lacks it. `write_options` marks a `value` case holding an option other than
`z_reading` (The writer's options). `write_reasons` and `count` are capabilities of an answer, which
skip no case: a port that declares `write_reasons` is held to the verdict alone of every write
refused, and one that declares `count` compares no count.

| Capability | Cases | A port lacks it where |
|---|---:|---|
| `octets` | 511 | it reads no octets |
| `lone_surrogates` | 27 | its string cannot hold a lone surrogate, or is octets |
| `YEAR` | 11 | its date cannot hold a year outside `0000` to `9999` |
| `MAGNITUDE` | 5 | its duration cannot hold more than 2^63 - 1 nanoseconds either side of zero |
| `MONTHS_RANGE` | 3 | its period cannot hold months outside -2^31 to 2^31 - 1 |
| `FRACTION` | 17 | its count of seconds to be written cannot hold a fraction of a second |
| `write_options` | 117 | its write takes no options |
| `write_reasons` | 114 | its write's refusal carries no reason or constraint as data |
| `count` | 178 | its refusal for a length carries no count |
| `epoch_seconds` | 1,481 | it has no format `epoch-seconds` |
| `max_digits` | 368 | its parser of a count has no option `max_digits` |

Each port's declarations are in
[`docs/differences.md`](../../docs/differences.md).

## The families

| Family | Cases | What it aims at | Answers from |
|---|---:|---|---|
| [`choice-duration-forms`](choice-duration-forms.json) | 16 | Duration forms where RFC 3339 and XML Schema differ from each other or from the library, and `P1DT`, which all three refuse | the library's `Durations` Javadoc and README |
| [`choice-fraction-length`](choice-fraction-length.json) | 22 | Fractions of ten digits or more, refused | the module README |
| [`choice-leap-second`](choice-leap-second.json) | 11 | Second 60, refused | the owner's ruling |
| [`choice-length-limit`](choice-length-limit.json) | 200 | Durations and periods at the length limit and past it, in code points, by default, set lower, set higher and to its upper bound, and below and at a least length, spans and not, in ASCII and beyond it, with characters of each leading octet of UTF-8, lone surrogates, and octets that are no UTF-8; lengths that admit nothing | this README, The length of a text |
| [`choice-span-range`](choice-span-range.json) | 29 | A duration past 2^63 - 1 ns and a period past 32 bits of months, refused, the index staying at the component that passes the range where others follow | this README, The library's choices |
| [`choice-writing`](choice-writing.json) | 50 | Values written as text, the values the form cannot write, and durations of a day or more, whose hours a length may refuse | this README, The formats |
| [`choice-z-reading`](choice-z-reading.json) | 812 | A time and a date-time with `Z`, `z`, `+00:00` and `-00:00`, read, bounded and written under each reading of `Z`, and each other offset beside them | this README, The reading of `Z` |
| [`date-fields`](date-fields.json) | 428 | Every month 00 to 13 and the days about each month's end, leap and common years, centuries, years 0000 to 9999 | RFC 3339 sections 5.6 and 5.7 |
| [`date-grammar`](date-grammar.json) | 122 | Each character of a date put to another, the date cut and continued | section 5.6 |
| [`date-time-grammar`](date-time-grammar.json) | 192 | Each character of a date-time put to another, its separator, its parts | section 5.6 and its note |
| [`duration-grammar`](duration-grammar.json) | 375 | Each character of a duration put to another, cut and continued | XML Schema sections 3.3.6.2 and 3.4.27, RFC 3339 Appendix A |
| [`duration-values`](duration-values.json) | 43 | Durations of each component and their sums, to the magnitude's edge | the same |
| [`epoch-seconds-digits`](epoch-seconds-digits.json) | 360 | Counts under `max_digits`, at several figures, at the bound and one past it, signed and not, led by zeros with `allow_leading_zeros` set and unset, beside a fault of the form, the lengths and the bounds on the count, in ASCII, beyond it and as octets; the options that make no parser; RFC 9651's setting over the working group's `date.json` and the edges of section 4.2.4 | the owner's ruling on ltr8-io/ltr8-datetime#58, this README, A count of seconds, RFC 9651 sections 4.2.4 and 4.2.9, and httpwg/structured-field-tests at `d2631437` |
| [`epoch-seconds-grammar`](epoch-seconds-grammar.json) | 394 | Counts of seconds with each character put to another, cut and continued, texts a host's reading of a number takes, and the cases ltr8-io/ltr8-datetime#58 names | ltr8-io/ltr8-datetime#58, and this README, A count of seconds |
| [`epoch-seconds-leading-zeros`](epoch-seconds-leading-zeros.json) | 75 | Texts of a count led by zeros and not, with `allow_leading_zeros` unset, `true` and `false` | the same |
| [`epoch-seconds-length`](epoch-seconds-length.json) | 92 | Counts at the length limit and past it, by default, set lower and higher, at its upper bound, and at and below a least length, led by zeros and not, in ASCII, beyond it and as octets; a length judged before the form and the bounds; lengths that admit nothing | the same, and The length of a text |
| [`epoch-seconds-options`](epoch-seconds-options.json) | 357 | Each bound at its figure and either side, alone and together, at the widest and past it, beside `allow_leading_zeros`, after a text refused for its form, and bounds that admit nothing | the same, and The options |
| [`epoch-seconds-range`](epoch-seconds-range.json) | 127 | The default range's edges and past them, the widest figure of a bound and past it, counts past 64 bits with and without leading zeros and at the widest bounds, and counts with their date-time, either side of leap seconds | the same, and POSIX.1-2024 XBD section 4.19 |
| [`epoch-seconds-writing`](epoch-seconds-writing.json) | 63 | Counts written, past the default range and refused, values with a fraction of a second, refused, and counts written under options: within them, past the default range within a wider bound, past a length, past `max_digits` and past a bound, with two faults, refused for the one judged first, and with a fraction, refused before any option | the same, and The options |
| [`first-fault`](first-fault.json) | 35 | Texts with two faults, refused for the one judged first | this README's order |
| [`fractions`](fractions.json) | 108 | Fractions of one to nine digits | section 5.6 |
| [`host-patterns`](host-patterns.json) | 322 | Texts that a host's own reader, its pattern or its reading of a number takes and the grammar does not: ISO 8601's other forms, digits of other scripts, a sign, a space or an underscore in a number, a letter that folds to ASCII's, a line's end | RFC 3339 section 5.6, XML Schema 1.1 Part 2 section 3.3.6.2 |
| [`host-values`](host-values.json) | 328 | Instants before year 0000 and after 9999, bounds further apart than 64 bits of nanoseconds, a time its offset carries into another day, `-00:00` as a bound, each number of fraction digits, steps past what a floating point number holds, and date-times written at the edges of the years | this README, The formats and The options |
| [`module-tables`](module-tables.json) | 98 | Refusals first stated as one port's test tables, of which no port is the reference | as each case's format |
| [`octets`](octets.json) | 457 | Octets that are no UTF-8: before, after and in place of each character of each format, alone, cut short where the text ends, beside a whole character beyond ASCII, beside a fault in ASCII, and under an option | this README |
| [`offsets`](offsets.json) | 72 | `Z`, `z`, `+00:00`, `-00:00`, and offsets to `±23:59`, past `±18:00` among them, read under the default reading of `Z` | RFC 3339 sections 4.3 and 5.6, RFC 9557 section 2.2 |
| [`options`](options.json) | 513 | Each option at its bound and either side, together, after a syntax refusal, and refused | this README |
| [`period-grammar`](period-grammar.json) | 158 | Each character of a period put to another, cut and continued | XML Schema section 3.4.26 |
| [`period-values`](period-values.json) | 22 | Periods of years, months and both, to the edge of 32 bits | the same |
| [`rfc-examples`](rfc-examples.json) | 9 | RFC 3339 section 5.8's examples the library reads, whole and in parts | section 5.8 |
| [`sampled`](sampled.json) | 399 | Valid texts with one to three characters changed, removed or added, seeded | as each case's format |
| [`time-fields`](time-fields.json) | 99 | Each field of a time and its offset at the edges of its range and past them | section 5.6 |
| [`time-grammar`](time-grammar.json) | 461 | Each character of a time put to another, the time cut and continued | section 5.6 |
| [`writing-options`](writing-options.json) | 83 | Dates, times, date-times, durations and periods written under options: within them and at them, past a `max_length`, short of a `min_length`, past a bound, a fraction's digits or a step, and with two faults, refused for the one judged first; and values refused for a writer's reason before a length or a bound | this README, The options |
| Total | 6,932 | | |

Every verdict and every value read is computed twice: by `../tools/write_cases.py`'s own scan,
written from this README, and by regular expressions written from RFC 3339 section 5.6's ABNF and
Appendix A's `dur-week`, and from XML Schema 1.1 Part 2 section 3.3.6.2's duration expression cut
as sections 3.4.26 and 3.4.27 cut it, with Python's `calendar` for a month's length and `fractions`
for a span's exact value, which share nothing with it. Where the two differ, the case is in the
`choice-` family of that difference, wherever it was drawn, and its answer is the library's; any
other difference stops the writer. The reason and the index are the scan's, by the rules above; no
standard names either. A value's answer is computed twice too. The writer spells it, reads the
text back by both means, which must give the value, and judges it as that read is. Then
`../tools/check.py` gives each of the six formats a `write` of its own, written from this README:
a value's text from its fields, each bound's place from a regular expression with a count of civil
days and `fractions`, and the order of a write. It shares nothing with the writer, and the shared
checker holds every `value` case to it, both ways: written or refused, the reason or the
constraint, the text and the count. Each `count` of a refusal for a length is counted twice, as
code points and as UTF-16 units less the pairs among them, or for octets by Python's decoder and by
the Unicode Standard's Table 3-7. `check.py` holds the list of the spellings out of bounds (The
length of a text) to the cases both ways, which the shared checker does not.

A count of seconds is computed twice by `../tools/epoch_seconds.py`: by its own scan, written from
this README, and by a regular expression of its grammar with Python's `int` and `str`, the longest
prefix of the text that a count begins with for the index, an interval of `fractions` for the
bounds, and `datetime` for a date-time. Each of the cases ltr8-io/ltr8-datetime#58 names is held to
the answer the issue gives it, and before any family is made each of the anchors of `max_digits`,
texts with the answers stated for them by hand, is held to both means, so that a fault made in both
at once still stops the writer. Any difference stops the writer, and so does each of 263 classes of
case that it requires and does not find: each fault at the first character and at a later one, each
reason at each index to 11, each setting of `allow_leading_zeros` for each of `0`, `-0`, `00`,
`-00`, `007` and `-007`, each bound at the edges, each length at 64 and 512, each order of two
faults, counts past 64 bits, the seconds either side of a leap second, the writer's answers under
options and under none, and for `max_digits` each figure met and passed, signed and not, each order
of it against the other judgements, each holder of a text, and each of the working group's dates
under RFC 9651's setting among them.

## The library's choices

Each `choice-` family holds the cases whose answers rest on a choice of the library's, which a
port makes as the document named makes it.

- **`choice-leap-second`**: second `60`, which RFC 3339 sections 5.6 and 5.7 admit, is refused for
  `LEAP_SECOND`, by the owner's ruling.
- **`choice-fraction-length`**: a fraction of ten digits or more, which RFC 3339 and XML Schema
  admit, is refused for `FRACTION_LENGTH` whatever its digits, not rounded (the module README).
- **`choice-duration-forms`**: the library's duration (the `Durations` Javadoc of the Java's 1.0.0,
  and the `DurationFormat` Javadoc on its `main`) is wider than RFC 3339's `duration` by the sign,
  the fraction and an omitted middle component (`PT1H1S`), and wider than `dayTimeDuration` by the
  week. A week stands alone, as in RFC 3339. Seconds of `PT.5S` and
  `PT1.S` are refused, as section 3.3.6.2's expression refuses them, though its production
  `duSecondFrag`, through decimal's `unsignedDecimalPtNumeral`, admits them. The family also holds
  `P1DT`, `-P1DT` and `P0DT`, a `T` with nothing after it, which no choice admits: RFC 3339
  Appendix A's `dur-time` and XML Schema 1.1 Part 2 production [13] `duTimeFrag` each require a
  component after the `T`, and the library refuses it with them, for `END` at the text's length.
- **`choice-length-limit`**: a duration and a period longer than 64 code points are refused unless
  an option raises the limit, to 512 at most. Neither standard bounds a span's length.
- **`choice-span-range`**: a duration past 2^63 - 1 nanoseconds either side of zero and a period
  past 32 bits of months (-2^31 to 2^31 - 1) are refused for `MAGNITUDE` and `MONTHS_RANGE`. Neither
  standard bounds either; the ranges are the library's own limits, which every target language holds
  natively.
- **`choice-writing`**: the text written of a value, as The formats says under `written`, the
  values the writer refuses, and a duration of a day or more, whose hours a `max_length` its read
  keeps refuses: `P1D` reads under a `max_length` of 3, and `PT24H` is refused under it.
- **`choice-z-reading`**: a trailing `Z` says that the local offset is not known in RFC 9557 section
  2.2, and that UTC is the preferred reference in RFC 3339 section 4.3 as first written. The
  reading is an option, `z_reading`, whose default is RFC 9557's (The reading of `Z`). The family
  holds both readings, read and written, so that a port that takes one only is found.

## The limits

A limit is a refusal that no option moves, by the owner's rule
(ltr8-io-standards `docs/limits.md`): its receiver must store the value another way, or use
another reader. A case refused for a limit states its refusal as any other, and a reader maps
this list onto its port's kind of refusal.

| Refusal | Reads | What it holds | Bound |
|---|---|---|---|
| `MAGNITUDE` | `duration` | a duration's nanoseconds in a signed 64-bit count | 2^63 - 1 |
| `MONTHS_RANGE` | `period` | a period's months in a signed 32-bit count | -2^31 to 2^31 - 1 |
| `FRACTION_LENGTH` | `date-time`, `duration`, `time` | a fraction of a second in nanoseconds | nine digits |

`MAGNITUDE` and `MONTHS_RANGE` are limits of a read. A write that meets either, of a value past the
range that no read gives, gives it as a writer's reason (The writer's reasons), and not as a limit.

A limit's refusal carries the bound it passed as its figure. `MONTHS_RANGE` has two ends: a period
past the range above zero carries 2^31 - 1, and one past it below zero -2^31. `MAGNITUDE` is a
bound of a duration's magnitude, 2^63 - 1 nanoseconds either side of zero, so a negative duration
past the range carries 2^63 - 1 too, as `-PT9223372036.854775808S`, -2^63 nanoseconds, does in
`choice-span-range.duration.2`. A case states a limit's name and index, and no figure.

`max_length` is a constraint, which a caller raises up to its ceiling. A text over a
`max_length` at its ceiling can be moved no further.

| `max_length` of | Default | Ceiling |
|---|---:|---:|
| `duration`, `period`, `epoch-seconds` | 64 | 512 |

## The choices

Choices of the library's met within families of the standards' answers, outside the `choice-`
families. Each row names the cases that rest on it: for a time or a date-time, every accepted case
outside a `choice-` family whose `written` is not its `input`; for a duration, every such case of a
day or more, which XML Schema 1.1 Part 2 Appendix E.2's `duDayTimeCanonicalFragmentMap` writes
with a `D`.

For a count of seconds each row is a reading that awaits the owner's ruling, and names every case
whose answer the other reading would change. `../tools/epoch_seconds.py` finds them by asking each
case again under the other reading, and `check.py` holds each of those seven rows to its list. A
case may rest on more than one. Three readings that the issue or this README settle are no row: the
order of judgement and the reading of octets (The reasons a text is refused for), and a bound past
the widest by its own figure (The options).

| Choice | Made by | Cases |
|---|---|---|
| A time and a date-time are written with `T` and `Z` in upper case, an offset of zero as the reading of `Z` writes it (`Z` for a read of `z` or `-00:00`), and a fraction in the fewest digits that state it, where RFC 3339 states no canonical text | this README, The formats and The reading of `Z` | `date-time-grammar.date-time.82`, `date-time-grammar.separator.2`, `date-time-grammar.parts.6`, `fractions.time.4`, `fractions.date-time.4`, `fractions.time.10`, `fractions.date-time.10`, `fractions.time.11`, `fractions.date-time.11`, `fractions.time.16`, `fractions.date-time.16`, `fractions.time.17`, `fractions.date-time.17`, `fractions.time.22`, `fractions.date-time.22`, `fractions.time.23`, `fractions.date-time.23`, `fractions.time.28`, `fractions.date-time.28`, `fractions.time.29`, `fractions.date-time.29`, `fractions.time.34`, `fractions.date-time.34`, `fractions.time.35`, `fractions.date-time.35`, `fractions.time.40`, `fractions.date-time.40`, `fractions.time.41`, `fractions.date-time.41`, `fractions.time.46`, `fractions.date-time.46`, `fractions.time.47`, `fractions.date-time.47`, `fractions.time.52`, `fractions.date-time.52`, `fractions.time.53`, `fractions.date-time.53`, `offsets.time.2`, `offsets.date-time.2`, `offsets.date-time-edge.3`, `offsets.date-time-edge.4`, `offsets.time.4`, `offsets.date-time.4`, `offsets.date-time-edge.7`, `offsets.date-time-edge.8`, `time-grammar.time.83`, `host-values.digits.12`, `host-values.digits.19`, `host-values.digits.26`, `host-values.digits.33`, `host-values.digits.40`, `host-values.digits.47`, `host-values.digits.54`, `host-values.digits.61`, `host-values.digits.66`, `host-values.instant.5`, `host-values.unknown.3`, `host-values.unknown.5`, `host-values.unknown.10`, `host-values.unknown.11`, `host-values.unknown.13`, `host-values.unknown.17`, `options.date-time.9`, `options.date-time.19`, `options.date-time.29`, `options.date-time.69`, `time-fields.offset.37` |
| A duration is written in hours carrying its days and weeks, where Appendix E.2's canonical text carries days | this README, The formats | `duration-grammar.duration.50`, `duration-grammar.duration.63`, `duration-grammar.duration.75`, `duration-grammar.duration.88`, `duration-grammar.duration.100`, `duration-grammar.duration.113`, `duration-grammar.duration.125`, `duration-grammar.duration.153`, `duration-grammar.duration.155`, `duration-grammar.duration.157`, `duration-grammar.duration.202`, `duration-grammar.duration.248`, `duration-grammar.duration.262`, `duration-values.duration.11`, `duration-values.duration.18`, `duration-values.duration.19`, `duration-values.duration.20`, `duration-values.duration.21`, `duration-values.duration.28`, `duration-values.duration.29`, `duration-values.duration.30`, `duration-values.duration.31`, `duration-values.duration.32`, `duration-values.duration.33`, `duration-values.duration.34`, `duration-values.duration.35`, `duration-values.duration.36`, `duration-values.duration.37`, `duration-values.duration.39`, `options.duration.12`, `options.duration.13`, `options.duration.26`, `options.duration.27`, `options.duration.40`, `options.duration.41`, `options.duration.54`, `options.duration.55`, `options.duration.96`, `options.duration.97`, `options.duration.110`, `options.duration.111`, `options.duration.124`, `sampled.duration.24`, `sampled.duration.30`, `sampled.duration.34`, `sampled.duration.46`, `sampled.duration.54`, `sampled.duration.57`, `sampled.duration.68`, `sampled.duration.74`, `host-values.step.2`, `host-values.step.10`, `host-values.step.11`, `host-values.bound.119`, `host-values.bound.120`, `host-values.bound.121`, `host-values.bound.124`, `host-values.bound.125`, `host-values.bound.127`, `host-values.bound.128`, `host-values.bound.129`, `host-values.bound.131`, `host-values.bound.133`, `host-values.bound.135`, `host-values.bound.136`, `host-values.bound.137` |
| The text answer of a count is its canonical text, the text the writer writes, and not the text as read | Awaiting a ruling (`docs/surface.md`, A count of seconds). The other reading answers the text as read, leading zeros and `-0` kept | `epoch-seconds-grammar.issue.2`, `epoch-seconds-grammar.issue.10`, `epoch-seconds-leading-zeros.zeros.4`, `epoch-seconds-leading-zeros.zeros.5`, `epoch-seconds-leading-zeros.zeros.6`, `epoch-seconds-leading-zeros.zeros.8`, `epoch-seconds-leading-zeros.zeros.11`, `epoch-seconds-leading-zeros.zeros.14`, `epoch-seconds-leading-zeros.zeros.17`, `epoch-seconds-leading-zeros.zeros.20`, `epoch-seconds-leading-zeros.zeros.23`, `epoch-seconds-leading-zeros.zeros.26`, `epoch-seconds-leading-zeros.zeros.29`, `epoch-seconds-leading-zeros.zeros.32`, `epoch-seconds-leading-zeros.zeros.35`, `epoch-seconds-leading-zeros.zeros.38`, `epoch-seconds-range.overflow-zeros.1`, `epoch-seconds-range.overflow-zeros.2`, `epoch-seconds-range.overflow-zeros.9`, `epoch-seconds-range.overflow-zeros.10`, `epoch-seconds-range.conversion.19`, `epoch-seconds-range.conversion.20`, `epoch-seconds-options.beside.1`, `epoch-seconds-options.beside.3`, `epoch-seconds-options.beside.4`, `epoch-seconds-options.beside.8`, `epoch-seconds-length.default.1`, `epoch-seconds-length.default.2`, `epoch-seconds-length.upper.1`, `epoch-seconds-length.upper.10`, `epoch-seconds-length.least.2`, `epoch-seconds-length.set.1`, `epoch-seconds-length.set.19`, `epoch-seconds-length.set.33`, `epoch-seconds-digits.figure.19`, `epoch-seconds-digits.figure.20`, `epoch-seconds-digits.figure.37`, `epoch-seconds-digits.figure.38`, `epoch-seconds-digits.figure.55`, `epoch-seconds-digits.figure.56`, `epoch-seconds-digits.figure.73`, `epoch-seconds-digits.figure.74`, `epoch-seconds-digits.figure.91`, `epoch-seconds-digits.figure.92`, `epoch-seconds-digits.figure.109`, `epoch-seconds-digits.figure.110`, `epoch-seconds-digits.zeros.4`, `epoch-seconds-digits.zeros.5`, `epoch-seconds-digits.zeros.6`, `epoch-seconds-digits.zeros.32`, `epoch-seconds-digits.zeros.33`, `epoch-seconds-digits.zeros.34`, `epoch-seconds-digits.zeros.36`, `epoch-seconds-digits.zeros.39`, `epoch-seconds-digits.zeros.56`, `epoch-seconds-digits.zeros.57`, `epoch-seconds-digits.zeros.58`, `epoch-seconds-digits.zeros.60`, `epoch-seconds-digits.zeros.63`, `epoch-seconds-digits.zeros.66`, `epoch-seconds-digits.zeros.69`, `epoch-seconds-digits.lengths.4`, `epoch-seconds-digits.lengths.10`, `epoch-seconds-digits.lengths.11`, `epoch-seconds-digits.lengths.13`, `epoch-seconds-digits.above-length.1`, `epoch-seconds-digits.above-length.4`, `epoch-seconds-digits.above-length.7`, `epoch-seconds-digits.above-length.10`, `epoch-seconds-digits.above-length.13`, `epoch-seconds-digits.above-length.16`, `epoch-seconds-digits.above-length.19`, `epoch-seconds-digits.above-length.22`, `epoch-seconds-digits.answers.3`, `epoch-seconds-digits.answers.4`, `epoch-seconds-digits.rfc9651.25`, `epoch-seconds-digits.rfc9651.26`, `epoch-seconds-digits.rfc9651.43`, `epoch-seconds-digits.rfc9651.44`, `epoch-seconds-digits.rfc9651.47`, `epoch-seconds-digits.rfc9651.48`, `epoch-seconds-digits.rfc9651.51`, `epoch-seconds-digits.rfc9651.52`, `epoch-seconds-digits.rfc9651.55`, `epoch-seconds-digits.rfc9651.56` |
| A bound a caller sets, `min` or `exclusive_min`, `max` or `exclusive_max`, replaces the default of its side | Awaiting a ruling; the library points this way, with one bound a side, `min` or `exclusive_min` and `max` or `exclusive_max`, and no two set on one side. The other holds the default `min` until `min` itself is set, and the default `max` until `max` is, so that an exclusive bound narrows the default range and never widens it | `epoch-seconds-options.single.33`, `epoch-seconds-options.single.39`, `epoch-seconds-options.single.41`, `epoch-seconds-options.single.42`, `epoch-seconds-options.single.46`, `epoch-seconds-options.single.47`, `epoch-seconds-options.wide.41`, `epoch-seconds-options.wide.42`, `epoch-seconds-options.wide.43`, `epoch-seconds-options.wide.44`, `epoch-seconds-options.wide.45`, `epoch-seconds-options.wide.46`, `epoch-seconds-options.wide.60`, `epoch-seconds-options.wide.73`, `epoch-seconds-options.wide.74`, `epoch-seconds-options.wide.75`, `epoch-seconds-options.wide.76`, `epoch-seconds-options.wide.77`, `epoch-seconds-options.wide.78`, `epoch-seconds-options.wide.79`, `epoch-seconds-options.wide.101`, `epoch-seconds-options.wide.102`, `epoch-seconds-options.wide.103`, `epoch-seconds-options.wide.104`, `epoch-seconds-options.wide.105`, `epoch-seconds-options.wide.106`, `epoch-seconds-options.wide.113`, `epoch-seconds-options.wide.114`, `epoch-seconds-options.wide.115`, `epoch-seconds-options.wide.116`, `epoch-seconds-options.wide.117`, `epoch-seconds-options.wide.118`, `epoch-seconds-options.wide.119`, `epoch-seconds-options.wide.120`, `epoch-seconds-options.wide.153`, `epoch-seconds-options.wide.154`, `epoch-seconds-options.wide.155`, `epoch-seconds-options.wide.156`, `epoch-seconds-options.wide.157`, `epoch-seconds-options.wide.158`, `epoch-seconds-options.wide.159`, `epoch-seconds-options.wide.181`, `epoch-seconds-options.wide.182`, `epoch-seconds-options.wide.183`, `epoch-seconds-options.wide.184`, `epoch-seconds-options.wide.185`, `epoch-seconds-options.wide.186`, `epoch-seconds-options.wide.200`, `epoch-seconds-options.wide.213`, `epoch-seconds-options.wide.214`, `epoch-seconds-options.wide.215`, `epoch-seconds-options.wide.216`, `epoch-seconds-options.wide.217`, `epoch-seconds-options.wide.218`, `epoch-seconds-options.wide.219`, `epoch-seconds-options.wide.221`, `epoch-seconds-options.wide.222`, `epoch-seconds-options.wide.223`, `epoch-seconds-options.wide.224`, `epoch-seconds-options.wide.225`, `epoch-seconds-options.wide.226`, `epoch-seconds-options.wide.240`, `epoch-seconds-writing.options.28` |
| A bound a caller sets is held to the other side's default when the parser is made, as `min_length` is to the default `max_length` | Awaiting a ruling; the library points this way, since `min_length` is compared with `max_length` "set or by default". The other compares a parser's set bounds with each other alone, so that these options make a parser that refuses every text | `epoch-seconds-options.refused.16`, `epoch-seconds-options.refused.17`, `epoch-seconds-options.refused.18`, `epoch-seconds-options.refused.19` |
| A count in the years 0000 to 9999 converts to a date-time of the unknown offset | Awaiting a ruling: ltr8-io/ltr8-datetime#58's point 4 proposes it, and the owner's words on that point do not speak of it. The cases named hold `date_time` | `epoch-seconds-range.leap-second.1`, `epoch-seconds-range.leap-second.2`, `epoch-seconds-range.leap-second.3`, `epoch-seconds-range.leap-second.4`, `epoch-seconds-range.leap-second.5`, `epoch-seconds-range.leap-second.6`, `epoch-seconds-range.conversion.1`, `epoch-seconds-range.conversion.2`, `epoch-seconds-range.conversion.3`, `epoch-seconds-range.conversion.4`, `epoch-seconds-range.conversion.5`, `epoch-seconds-range.conversion.6`, `epoch-seconds-range.conversion.7`, `epoch-seconds-range.conversion.8`, `epoch-seconds-range.conversion.9`, `epoch-seconds-range.conversion.10`, `epoch-seconds-range.conversion.11`, `epoch-seconds-range.conversion.12`, `epoch-seconds-range.conversion.13`, `epoch-seconds-range.conversion.14`, `epoch-seconds-range.conversion.15`, `epoch-seconds-range.conversion.16`, `epoch-seconds-range.conversion.17`, `epoch-seconds-range.conversion.18`, `epoch-seconds-range.conversion.19`, `epoch-seconds-range.conversion.20`, `epoch-seconds-digits.answers.1`, `epoch-seconds-digits.answers.2`, `epoch-seconds-digits.answers.3`, `epoch-seconds-digits.answers.4`, `epoch-seconds-digits.answers.5` |
| A digit past `max_digits` is refused for `DIGIT`, the format's one syntax reason, at its place | Awaiting a ruling. By the family's rule a bound on a run the grammar reads is refused as syntax at the first character past it, and by the owner's ruling on ltr8-io/ltr8-number#72 with no new reason ("3. agree character."). Against it, `DIGIT` reads oddly of a digit too many, as it does of a leading zero. The other gives a reason of the bound's own. The cases named are those refused for the bound | `epoch-seconds-writing.options.3`, `epoch-seconds-writing.options.5`, `epoch-seconds-writing.options.21`, `epoch-seconds-writing.options.23`, `epoch-seconds-digits.figure.4`, `epoch-seconds-digits.figure.5`, `epoch-seconds-digits.figure.10`, `epoch-seconds-digits.figure.11`, `epoch-seconds-digits.figure.12`, `epoch-seconds-digits.figure.16`, `epoch-seconds-digits.figure.17`, `epoch-seconds-digits.figure.18`, `epoch-seconds-digits.figure.22`, `epoch-seconds-digits.figure.23`, `epoch-seconds-digits.figure.28`, `epoch-seconds-digits.figure.29`, `epoch-seconds-digits.figure.30`, `epoch-seconds-digits.figure.34`, `epoch-seconds-digits.figure.35`, `epoch-seconds-digits.figure.36`, `epoch-seconds-digits.figure.40`, `epoch-seconds-digits.figure.41`, `epoch-seconds-digits.figure.46`, `epoch-seconds-digits.figure.47`, `epoch-seconds-digits.figure.48`, `epoch-seconds-digits.figure.52`, `epoch-seconds-digits.figure.53`, `epoch-seconds-digits.figure.54`, `epoch-seconds-digits.figure.58`, `epoch-seconds-digits.figure.59`, `epoch-seconds-digits.figure.64`, `epoch-seconds-digits.figure.65`, `epoch-seconds-digits.figure.66`, `epoch-seconds-digits.figure.70`, `epoch-seconds-digits.figure.71`, `epoch-seconds-digits.figure.72`, `epoch-seconds-digits.figure.76`, `epoch-seconds-digits.figure.77`, `epoch-seconds-digits.figure.82`, `epoch-seconds-digits.figure.83`, `epoch-seconds-digits.figure.84`, `epoch-seconds-digits.figure.88`, `epoch-seconds-digits.figure.89`, `epoch-seconds-digits.figure.90`, `epoch-seconds-digits.figure.94`, `epoch-seconds-digits.figure.95`, `epoch-seconds-digits.figure.100`, `epoch-seconds-digits.figure.101`, `epoch-seconds-digits.figure.102`, `epoch-seconds-digits.figure.106`, `epoch-seconds-digits.figure.107`, `epoch-seconds-digits.figure.108`, `epoch-seconds-digits.figure.112`, `epoch-seconds-digits.figure.118`, `epoch-seconds-digits.figure.120`, `epoch-seconds-digits.figure.124`, `epoch-seconds-digits.figure.126`, `epoch-seconds-digits.zeros.8`, `epoch-seconds-digits.zeros.11`, `epoch-seconds-digits.zeros.14`, `epoch-seconds-digits.zeros.17`, `epoch-seconds-digits.zeros.20`, `epoch-seconds-digits.zeros.22`, `epoch-seconds-digits.zeros.23`, `epoch-seconds-digits.zeros.24`, `epoch-seconds-digits.zeros.25`, `epoch-seconds-digits.zeros.26`, `epoch-seconds-digits.zeros.27`, `epoch-seconds-digits.zeros.28`, `epoch-seconds-digits.zeros.45`, `epoch-seconds-digits.zeros.51`, `epoch-seconds-digits.zeros.52`, `epoch-seconds-digits.zeros.72`, `epoch-seconds-digits.form.2`, `epoch-seconds-digits.form.10`, `epoch-seconds-digits.form.15`, `epoch-seconds-digits.form.18`, `epoch-seconds-digits.octets.1`, `epoch-seconds-digits.octets.3`, `epoch-seconds-digits.octets.4`, `epoch-seconds-digits.lengths.2`, `epoch-seconds-digits.lengths.3`, `epoch-seconds-digits.lengths.6`, `epoch-seconds-digits.lengths.8`, `epoch-seconds-digits.lengths.12`, `epoch-seconds-digits.lengths.17`, `epoch-seconds-digits.bounds.2`, `epoch-seconds-digits.bounds.4`, `epoch-seconds-digits.bounds.6`, `epoch-seconds-digits.bounds.8`, `epoch-seconds-digits.bounds.10`, `epoch-seconds-digits.bounds.12`, `epoch-seconds-digits.bounds.14`, `epoch-seconds-digits.rfc9651.21`, `epoch-seconds-digits.rfc9651.22`, `epoch-seconds-digits.rfc9651.23`, `epoch-seconds-digits.rfc9651.24`, `epoch-seconds-digits.rfc9651.37`, `epoch-seconds-digits.rfc9651.38`, `epoch-seconds-digits.rfc9651.41`, `epoch-seconds-digits.rfc9651.42`, `epoch-seconds-digits.rfc9651.45`, `epoch-seconds-digits.rfc9651.46`, `epoch-seconds-digits.rfc9651.49`, `epoch-seconds-digits.rfc9651.50`, `epoch-seconds-digits.rfc9651.53`, `epoch-seconds-digits.rfc9651.54`, `epoch-seconds-digits.rfc9651.57`, `epoch-seconds-digits.rfc9651.58` |
| `max_digits` is 1 to 512, the greatest `max_length` | Awaiting a ruling. The other is 1 to 1,024, as ltr8-io/ltr8-number#72 has it for a number's. The cases named are those of a `max_digits` above 512 | `epoch-seconds-digits.refused.3`, `epoch-seconds-digits.refused.4`, `epoch-seconds-digits.refused.6` |
| A `max_digits` above the `max_length` in force makes a parser, whose bound no text reaches | Awaiting a ruling. The other makes no parser, as a `min_length` above the `max_length` in force makes none. The cases named are those of such a bound, which this reading reads as no bound | `epoch-seconds-digits.above-length.4`, `epoch-seconds-digits.above-length.5`, `epoch-seconds-digits.above-length.6`, `epoch-seconds-digits.above-length.7`, `epoch-seconds-digits.above-length.8`, `epoch-seconds-digits.above-length.9`, `epoch-seconds-digits.above-length.10`, `epoch-seconds-digits.above-length.11`, `epoch-seconds-digits.above-length.12`, `epoch-seconds-digits.above-length.16`, `epoch-seconds-digits.above-length.17`, `epoch-seconds-digits.above-length.18`, `epoch-seconds-digits.above-length.19`, `epoch-seconds-digits.above-length.20`, `epoch-seconds-digits.above-length.21`, `epoch-seconds-digits.above-length.22`, `epoch-seconds-digits.above-length.23`, `epoch-seconds-digits.above-length.24` |

## Disputed cases

`../disputed/` holds the cases on which a port and this suite differ, out of the suite until the
owner rules, each stating the suite's answer and, in `dispute`, the other; `write_cases.py`'s
`DISPUTES` table moves a case there. There are none, and so no directory: no port disputes a
case.

## The tools

They are in [`../tools/`](../tools/) and need Python 3.11 or later and nothing else.

```bash
python3 conformance/tools/write_cases.py        # writes the families and the disputed cases
python3 conformance/tools/write_cases.py --check
python3 conformance/tools/check.py              # the contract, the formats, the values, the writer
python3 conformance/tools/check.py --cases DIR  # another directory, without the writer
python3 conformance/tools/ltr8cases.py plant --kind answer --out DIR  # a copy with wrong answers
python3 conformance/tools/ltr8cases.py plant --kind layout --out DIR  # a copy with breaches
python3 conformance/tools/ltr8cases.py plant --kind write --out DIR   # faults of version 3's parts
python3 conformance/tools/host_answers.py       # what Python's datetime answers for the texts
ruff check conformance/tools           # the lint, by tools/ruff.toml; it needs ruff
ruff format --check conformance/tools  # the layout, by the same
```

`ltr8cases.py` is ltr8-io-standards' shared code, copied byte for byte; it is changed there and
synced. A new case goes at the end of its group in `write_cases.py`, so that no id moves; a new
family is a new file here, written by the tool, with its row in the table above. `epoch_seconds.py`
writes the cases of `epoch-seconds` for `write_cases.py`, and its own groups of `octets`.
