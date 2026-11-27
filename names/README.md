# Public name LUTs

These files map verified RPF9 name hashes to candidate names. The published
files are version 1; the reader and writer understand versions 1, 2 and 3.

## Format

```text
# leonida-forge-lut: 1
# namespace: hash64

0x0123456789ABCDEF<TAB>relative/path/file.ext
```

- UTF-8 text, one record per line.
- Both declarations are required before the first record.
- `HASH<TAB>NAME`; the name keeps its internal spaces.
- Blank lines and lines whose first non-space byte is `#` are ignored.
- `hash64` hashes are exactly 16 hexadecimal digits after `0x`.
- `key32` hashes are exactly 8 hexadecimal digits after `0x`.
- Output is sorted by hash and then name; hashes are uppercase.
- Exact duplicate records are dropped. Different names for one hash are kept.
- Malformed records, control characters, bidi overrides and records outside
  the declared namespace are rejected.
- A reader SHOULD enforce a file-size limit, a line-length limit and an entry
  count limit. Leonida Forge uses 64 MiB, 4096 bytes, 2^20 named entries,
  4 \* 2^20 unnamed keys and 2^20 string records. The size limit was 16 MiB
  before version 2.

### Version 2

A version 2 file declares `# leonida-forge-lut: 2` and may also hold a record
that is only `HASH`, with no tab and no name. Such a record is a key that was
discovered without a name; it is kept so that a later string can be matched
against it. A reader that understands version 1 can read version 2 by ignoring
the unnamed records; a reader that does not understand version 2 MUST refuse
the file instead of treating an unnamed record as a malformed mapping. A file
with no unnamed keys is written as version 1, so an existing version 1 file is
unchanged by a round trip through the reader.

### Version 3

A version 3 file declares `# leonida-forge-lut: 3` and may also hold a record
with three fields, `HASH<TAB>TEXT<TAB>string`. The third field marks a text
that reproduces the hash but is not a usable relative path. Without it, a key
whose only matched text was such a string would be written as an unnamed key
and the match lost.

A text that already has a filename record is not repeated as a string record.
A reader that only understands versions 1 and 2 MUST refuse a version 3 file
rather than misread the third field. A writer emits version 3 only when at
least one string record exists, version 2 when only unnamed keys exist, and
version 1 otherwise.

### Version 4

A version 4 file declares `# leonida-forge-lut: 4`. Every record has four
fields: the hash, a value, the record kind and the key's evidence.

```text
0x0123456789ABCDEF<TAB>relative/path/file.ext<TAB>name<TAB>literal,stored
0x0123456789ABCDEF<TAB>weapon_pistol<TAB>string<TAB>candidate
0x0123456789ABCDEF<TAB>*<TAB>unnamed<TAB>baseline
```

- The kind is `name`, `string` or `unnamed`. An `unnamed` record holds `*` as
  its value.
- The evidence is a comma-separated set drawn from `stored`, `literal`,
  `candidate` and `baseline`, written in that reversed alphabetical order and
  unioned when a key was found more than one way.
- `stored` means the key was read from a field whose class the archive
  establishes. `literal` means it was written as a hexadecimal literal in
  payload text or as a number under a field name that says it is a hash.
  `candidate` means the field's class is not established and the value is
  matched by width only. `baseline` means the key came from a previous LUT.
- Evidence describes the key's origin. It never changes a name: a name or
  string record is still written only when hashing its text reproduces the
  key, and an `unnamed` record carries no text at all.

A file is written with the lowest version that can express it: version 1 when
every record is a name, version 2 when there are unnamed keys, version 3 when
there are string records, and version 4 only when some record states evidence
other than `stored`. A version 1, 2 or 3 file therefore reads as if every key
were `stored`, and a round trip through the reader leaves it byte-identical.

A reader that understands versions 1 to 3 MUST refuse a version 4 file rather
than read its four-field records as a name with a tab in it.

`hash64` is the engine's 64-bit name hash: MurmurHash3 x64-128 with seed 0,
first word, over the normalized stem, with only the low byte of the length
mixed in. `key32` is Jenkins one-at-a-time over the normalized string, with the
engine's leading-quote rule. Normalization maps ASCII `A`-`Z` to lower case
and `\` to `/`; nothing else changes. See
[formats/containers/rpf9/names.md](../formats/containers/rpf9/names.md).

## Namespaces

The two files are separate namespaces:

| File              | Namespace | Width     | Field            |
| ----------------- | --------- | --------- | ---------------- |
| `rpf9-hash64.lut` | `hash64`  | 16 digits | 64-bit name hash |
| `rpf9-key32.lut`  | `key32`   | 8 digits  | 32-bit name key  |

A 32-bit value is never reinterpreted as a 64-bit hash or the reverse.

## Validation

Every named record was checked by hashing the name, or the stem before its last
`.`, with the declared algorithm and comparing it to the declared hash. A
matching hash proves only that the text is a mathematical preimage. It does not
prove that the game developer chose that text as the original filename.

An unnamed record is a key that some archive stored and no discovered string
reproduced. It carries no claim beyond the key's width and namespace.

## Provenance

The current files contain hash-validated candidates from two local sources:

- text extracted from readable, authenticated native RPF9 payloads;
- text extracted from the initialized sections of a user-provided executable.

A candidate was accepted only when the extension and row type were consistent
with the public type/extension knowledge. For `hash64` the only established
extension mapping is `rpf` to type 0, so these records are relative `.rpf`
paths. For `key32` the established types are 255, the engine's no-type class,
and types 11 and 14 from the executable's per-type class tables. Types 11 and
14 have no confirmed extension, so their candidates are path stems without an
invented extension. Payloads behind the unsupported payload transform were
skipped and are not sources. Raw payload text, executable bytes, archive bytes
and local paths are not published.

The records are candidate mappings, not independently established original
developer filenames. A hash match can be coincidental, particularly in the
32-bit namespace. Ambiguous hashes remain ambiguous: the LUT may contain
several names for one hash.

## Current coverage

The published files hold 2250 `hash64` records and 233 `key32` records. Of the
`key32` keys, 106 address type 255 rows and 127 address type 11 rows; 211 keys
over 228 payload-matched rows came from payload text and 22 keys over 31 rows
from the executable, with no key from both sources. Applied to the 22
authenticated local archives, the pair resolves 2525 of 6534 rows with no
ambiguous row under the strict type matching described above: 2266 type-0
rows, 125 type-255 rows and 134 type-11 rows. The remaining 4009 rows have no
published candidate. A re-hash audit found no unverified record, no key with
more than one normalized name, no duplicate spelling and no path-unsafe name.
These counts are observations from one build and one local sample, not limits
of the format; the harvest run was truncated by its explicit byte, string and
match limits.

The type-255 numbers count different things and are not expected to agree. The
harvest matched 177 type-255 rows, the published `key32` table holds 106
type-255 keys, and the final table resolves 125 type-255 rows. A match record
is one occurrence of a candidate string whose hash equals a stored key; the
distinct keys are the unique hashes among those records; the matched rows are
all rows whose class-authoritative key is one of those hashes, so several rows
can share one key and the row count exceeds the key count. The resolved rows
are those whose class-authoritative key survives validation and publication.
Rows that matched only through the other class's column, or through an unknown
class, are rejected by the type-class rule and are not counted as resolved.

## Contributing

Only mapping data is accepted here, not payload text or executable extracts.
A contribution MUST state:

- the namespace and the exact hash;
- the candidate filename as written;
- how the candidate was obtained, without private paths or secret material;
- whether the hash was recomputed from the name;
- any known collision or ambiguity.

A maintainer MUST validate every record with the published algorithms before
merging it. A mapping whose provenance raises a licensing or publication
concern stays out of this repository and is reported instead.

## License

The files and this document are original Leonida Forge contributions under
GPL-3.0-or-later. They grant no rights to Rockstar Games or Take-Two
Interactive material. See [RESEARCH-POLICY.md](../RESEARCH-POLICY.md) and
[LICENSE.md](../LICENSE.md).
