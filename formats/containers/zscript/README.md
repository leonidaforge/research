# ZSCRIPT script payloads

A `.zscript` row is the compiled form of one game script. This page describes
what the sampled installation establishes about the payload: where the rows
live, the RAGE resource framing around them, the constant prefix of the script
header, and the bounds of the part that stays undecoded. It does not describe
the instruction encoding.

Findings are [ZSCR-F01](#findings) to [ZSCR-F07](#findings); the evidence index
is [evidence/zscript](../../../evidence/zscript/INDEX.md). The world-state
reading of the corpus is in [ZMAP](../../metadata/zmap/README.md#world-state-and-content-sets).

## Location

Every script row of the sampled build sits in one nested archive:

```
pack/story000/story000_script.rpf
  !levels/americas/script/script_story000_master.rpf
  745 rows, type 89, extension .zscript
```

The archive holds 3,072 entries recursively: 2,322 `.zmt`, 745 `.zscript`,
four `.rpf` and one `.zdatb`. All 745 script rows sit in that one nested
archive. A recursive search for type 89 over all 22 root archives reports one
more match than the `.zscript` rows, so at most one script-typed row of the
installation lies outside the archive and no `.zscript` row does (ZSCR-F01).
742 of the 745 rows were extracted and read as payloads; the totals below are
over those 742 (151.9 MB of inflated system segments).

`archive search --extension zscript` reports no match on the same installation.
The filter reads the entry's resolved extension, and an unnamed row has none,
even though the row's type is a script type. The rows are there; the filter
cannot see them by extension (ZSCR-F02).

## Framing

A payload is a RAGE resource with a system segment only:

| Offset | Shape | Value |
| --- | --- | --- |
| 0 | `u64` | zero |
| 8 | `u64` | system pointer, `0x50xxxxxx`; low 28 bits are the page-map offset |
| page map | 16 bytes | page counts at +8 (system) and +9 (graphics); one zeroed 8-byte slot per page |

All 742 payloads have the zero sentinel, a page-map pointer inside the
resource, zeroed page-map slots and at least one system page. As stored, each
page is a zlib stream inside the archive entry; the payload a reader holds after
inflation is the concatenated system pages, which is the form this page
describes.

Page counts cannot be checked against the inflated length. A stored page may
inflate to more than one `0x10000` unit, so `ceil(len / 0x10000)` equals the
declared count on only 362 of 742 payloads. The stored granularity, not the
inflated one, is what the count describes.

## Script header prefix

The first bytes of the system segment are a header with a constant part:

| Offset | Shape | Value | Meaning |
| --- | --- | --- | --- |
| 0x10 | `u32` | script name hash | `joaat` of the file stem |
| 0x14 | `u32` | 1 | constant; a version |
| 0x18 | `u32` | `0x6F` | constant, unread |
| 0x1C | `u32` | `0xEADBCE67` | constant, unread |
| 0x20 | `u32` | `0x5936CAB2` | constant, unread |
| 0x24 | `u32` | per script | not a CRC-32 of any tried range |
| 0x28 | `u32` | n | equals the next word on every payload |
| 0x2C | `u32` | n | |
| 0x30 | `u64` | system pointer | first section |

All 742 payloads carry version 1 and the same three constants (ZSCR-F03). The
name-hash field is established: 603 payloads carry a readable stem, and on all
603 the field equals `joaat` of that stem, with no mismatch. The other 139 rows
are unnamed and carry a hash whose text this build does not hold (ZSCR-F04).

The word at 0x24 varies per script and is not the CRC-32 of the body, of the
header up to a pointer, or of the whole payload; its input stays unidentified.
The equal pair at 0x28 repeats the same number twice: 78, 78 on `Story000`, 94,
94 on one unnamed script, 200, 200 on another. A candidate reading is a count
paired with its length; nothing in the sample separates the two.

The first section pointer lands inside the resource on 741 of 742 payloads. The
section it names begins with a zero word, a count, three 32-bit hashes and a
flag word with the high bit set, followed by per-entry records that carry
pointers and `0x800000xx` tags. That shape is the flag-and-hash pattern the
parsable-structure formats use, but no `PSIN`, `LRSV` or `0DRP` magic appears
anywhere in the payload, so the section is not one of the established formats.

## Payload

The bytes after the header are 159.2 MB over the corpus and none of it is
decoded as instructions. Three properties are established:

- **No compression inside the payload.** No zstd, lz4, xpress or oodle frame
  starts anywhere in the 159.2 MB; the single gzip-magic hit is the one
  occurrence a 159 MB search expects by chance. Of 332 zlib-header candidates
  in the twelve frozen payloads, none inflates to a stream. The bytes are the
  content the resource names (ZSCR-F05).
- **Tag words.** Words with the high bit set (`0x80000000`, `0x80000029`,
  `0x80000052`, `0x8000000B`) recur next to file-relative 32-bit offsets, which
  is what a serialized, tagged structure looks like.
- **Sorted word tables.** 90 of 742 payloads carry at least one run of 64 or
  more strictly increasing little-endian 32-bit values at a 4-byte stride;
  3,116 such runs cover 1.4% of the payload bytes. The largest is 4,346 entries
  in `0xE8BBB61C255327B4.zscript`.

None of the 2,568 table members of the table that holds the content-set hashes
resolves in the published 32-bit name tables, while a random control over the
same size resolves one, so the tables are not a copy of a published namespace
(ZSCR-F06).

## World-state references

The corpus was searched for the name hashes that select world content, at every
byte alignment, with the seven map-name occurrences of the same corpus as the
positive control:

| Needle set | Needles | Occurrences | Where |
| --- | --- | --- | --- |
| Map names (control) | 7 | 24 | 10 payloads, all outside the sorted tables |
| Content-set names | 31 | 2 | one payload, both inside sorted tables |
| Entity-set names | 27 | 0 | - |

Scripts therefore name placement maps directly, as a 32-bit word in the
payload, and no script names an entity set (ZSCR-F07). Two content-set name
hashes appear once each, on `0xE8BBB61C255327B4.zscript`, as members of two
sorted tables and nowhere else in the payload, so no operand or record in the
sample ties them to an action.

A hash value does not identify a name: `joaat` collides, and the strings behind
the 31 content-set hashes are not in the installation. A table member equal to
a content-set hash is consistent with the script naming that set and with it
naming an unrelated string with the same hash. The sample does not separate
those readings.

The search sees stored bytes only. A reference the payload encodes, compresses
or derives would not appear as a name hash, so the absence of an entity-set
hash is an absence of **stored** references in this sample, not proof that no
script touches an entity set. The framing result stands on its own; the
reference counts do not extend past the bytes that were read.

## What this page does not establish

- the instruction encoding, the opcode table or any operand layout;
- which payload bytes are code, which are constants and which are data;
- the strings behind the content-set and entity-set name hashes;
- whether a script can select, mount or stream a content set, and by which call;
- what the sorted tables are for, and whether they are name sets at all;
- the name of any of the 139 unnamed scripts;
- behaviour on a build other than the sampled one.

## Findings

| ID | Finding | Confidence | Evidence |
| --- | --- | --- | --- |
| ZSCR-F01 | All 745 `.zscript` rows of the installation are type-89 entries of one nested archive, `story000_script.rpf!levels/americas/script/script_story000_master.rpf`; at most one script-typed row lies outside it | Confirmed | Recursive archive listing; recursive type-89 search over 22 root archives; 742 of 745 rows read |
| ZSCR-F02 | `archive search --extension zscript` matches none of those rows because an unnamed row has no resolved extension | Confirmed | 0 matches against 745 rows of a known archive |
| ZSCR-F03 | A payload is a RAGE resource with a system segment only; version 1 and `0x6F`, `0xEADBCE67`, `0x5936CAB2` are constant on all 742 payloads | Confirmed | 742/742 sentinel, page map, constants; 12-payload frozen sample and 730 held out |
| ZSCR-F04 | The word at 0x10 is `joaat` of the script name: it equals the file stem's hash on all 603 named payloads and on none of the 139 unnamed ones | Confirmed | 603/603 match, 0 mismatch |
| ZSCR-F05 | The payload after the header is not compressed and is not decoded; 159.2 MB of instructions and constants stay unread | Confirmed (negative) | 0 zstd, lz4, xpress, oodle frames over 159.2 MB; 332 zlib candidates in 12 payloads, 0 streams |
| ZSCR-F06 | 90 payloads carry sorted 32-bit word tables; the members resolve in no published name table, while a control of the same size resolves one | Confirmed (sample) | 3,116 runs, 1.4% of payload bytes; 0/2,568 resolved, control 1 |
| ZSCR-F07 | Scripts store placement map names directly and store no entity-set name hash; two content-set name hashes occur once each inside sorted tables | Confirmed (sample) | 24 control occurrences on 10 payloads; 2 content-set, 0 entity-set; stored bytes only |
