# ZSCRIPT evidence

Findings for compiled script payloads and for what the script corpus holds
about world state. The specification is
[formats/containers/zscript](../../formats/containers/zscript/README.md).

Build `e95020b2`. Paths are relative to the game root; `<GAME_ROOT>` stands
for the private installation directory.

## Samples

| Sample | Locator | Size | What it establishes |
| --- | --- | --- | --- |
| Script corpus | `pack/story000/story000_script.rpf!levels/americas/script/script_story000_master.rpf` | 742 payloads, 151.9 MB inflated | Framing, header prefix, name hash, payload properties |
| Frozen sample | Twelve payloads named in the reader: `Story000`, `Shared`, `scriptbase`, `GameModes`, `vehicletip`, `skymessageraid`, `showroomtrailercardeliver`, `survivalcompoundretestdefenses`, `0xE8BBB61C255327B4`, `0x91AB4EE807CCCEB4`, `0x027546C4E2F8625A`, `0x074733FD997CAFE0` | 12 payloads | Every header invariant the reader asserts |
| Held-out set | The other 730 payloads | 730 payloads | Same invariants, plus the negative results |
| Content-set occurrence | `0xE8BBB61C255327B4.zscript` at 0x141513 and 0x142B5F | 2 words | Content-set name hashes inside sorted tables |
| Map-name control | Ten payloads, 24 occurrences | 7 distinct hashes | Scripts name placement maps directly |
| Sorted tables | 90 payloads, 3,116 runs | 2.2 MB | Sorted word tables exist; their members resolve nowhere |

## Findings

| ID | Finding | Method | Confidence | Limits |
| --- | --- | --- | --- | --- |
| ZSCR-F01 | Every script row of the installation is a type-89 entry of one nested archive; the recursive type-89 search over 22 root archives returns rows from that branch only | Recursive CLI search by type | Confirmed | One build |
| ZSCR-F02 | `archive search --extension zscript` matches none of those rows, because the filter reads the row's resolved extension and an unnamed row has none | Search returns 0 against a known archive that `archive ls` lists | Confirmed (negative) | Defect report only; not changed |
| ZSCR-F03 | A payload is a RAGE resource with a system segment only; the zero sentinel, the in-range page-map pointer, zeroed page-map slots, version 1 and the constants `0x6F`, `0xEADBCE67`, `0x5936CAB2` hold on all 742 payloads | Bounded reader over the corpus, 12 frozen and 730 held out | Confirmed | Page counts cannot be validated against inflated length |
| ZSCR-F04 | The header word at 0x10 is `joaat` of the script name; it equals the stem's hash on all 603 named payloads and on none of the 139 unnamed ones | Hash comparison against the file stem | Confirmed | 139 names stay unknown |
| ZSCR-F05 | The payload after the header carries no compressed stream and is not decoded; 159.2 MB of content stays unread | Four- and five-byte magic counts over 159 MB; 332 zlib-header candidates in the frozen sample, 0 streams | Confirmed (negative) | A custom encoding is not excluded |
| ZSCR-F06 | 90 payloads carry sorted 32-bit word tables; the 2,568 members of the table holding the content-set hashes resolve in no published name table while a random control of the same size resolves one | Strictly increasing 4-byte-stride run scan; name-table intersection | Confirmed (sample) | The table's purpose is Unknown |
| ZSCR-F07 | Scripts store placement map names directly and store no entity-set name hash; two content-set name hashes occur once each, inside sorted tables | Any-alignment search for 31 content-set, 27 entity-set and 7 control map hashes over 742 payloads | Confirmed (sample) | Stored bytes only: an encoded, compressed or derived reference is invisible to the search; a hash does not identify a name; activation Unknown |

## Method notes

- The reader states only what it can check per payload: sentinel, page-map
  pointer, page-map slots, version and constants, the equal header pair, the
  first section pointer against the resource bounds, and the name hash against
  the stem. Everything else is carried as unread bytes.
- The name-hash test used the file stem as written in the extracted tree. That
  tree came from the installation, so a match also confirms the extracted name;
  it is not an independent source for the name.
- The search ran at every byte alignment, not at 4-byte alignment only. A
  needle is counted once per occurrence; the map-name control reports 24
  occurrences of 7 hashes on ten payloads.
- The statistical argument for the two content-set occurrences is that a
  2,568-entry table over the 32-bit space meets one of 31 needles with
  probability 1.9e-5, so two such meetings in one table are not an accident of
  the scan. Two independent readings survive that argument: the script names
  the set, or it names another string with the same hash.
- The payload CRC-32 tests covered the body after the header, the header up to
  the first section pointer, the header up to the page map and the whole
  payload. None reproduced the word at 0x24 on any payload.
- No whole-executable analysis was run for this subject and no decompiler
  output is cited.

## Hypotheses that did not survive

| Hypothesis | Test | Result |
| --- | --- | --- |
| The section at header +0x30 is a PSIN document | Magic search over the payloads | No `PSIN` magic anywhere; the flags-and-hashes shape is shared, the format is not |
| The word at 0x24 is a CRC-32 of the payload | Four range/algorithm combinations on `Story000` | No match; also 0/742 across the corpus |
| Content sets are selected by 64-bit path hash | `hash64` of the set names searched at every alignment | No occurrence |
| Every payload carries a name-hash table | Sorted-run scan over 742 payloads | Only 90 payloads do |
| Sorted tables are copies of a published name namespace | Intersection with the 32-bit name tables | 0 of 2,568; the control resolves one |

## History

- 2026.12: framing, header prefix and name hash established; the payload
  recorded as undecoded; content-set and entity-set references searched and
  bounded. The reader and its coverage report live in the application
  repository's research scratch, not here.
