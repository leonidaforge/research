# PSIN, `LSCH` family (decoded metadata)

A GTA VI `.zmt` row holds a `PSIN` container whose first section is `LSCH`. Inside it is a complete, self-describing document: a schema of structures and fields, optional enumerations, an instance block table, and a copy of the metadata resource header. This document records what was established by decoding those containers from a local game installation.

The framing — the section walk, the `LSCH` descriptor table, the `PMAP` family and the `CHKS` checksum — is documented separately in [unknown/psin](../../unknown/psin/README.md). Findings there keep their `PSIN-F` numbers; the findings here use `PSIN-D` numbers.

Numbers as of 2026-11-29. Confidence is **confirmed**, **inferred** or **unknown**, in the sense the rest of this repository uses.

## Status

| Part | Status |
| ---- | ------ |
| `.zmt` rows hold `PSIN` containers | Confirmed on the 865 decoded rows of 9,365 reachable (PSIN-D01) |
| Instance block table | Confirmed (775 containers, PSIN-D03) |
| Structure and field tables | Confirmed (PSIN-D04, PSIN-D05) |
| Enumeration table | Confirmed on 431 containers (PSIN-D06) |
| Copied resource header and its counts | Confirmed (775 containers, PSIN-D07) |
| References | Confirmed (PSIN-D08) |
| Arrays and maps | Confirmed (PSIN-D09, PSIN-D10) |
| Field and structure name hashing | Confirmed (PSIN-D12) |
| Type codes and their widths | Inferred from an external specification, corroborated by decoding (PSIN-D11); the composite and opaque widths below are measured (PSIN-D17) |
| Pool element widths | Graded per block type: `0x5c` verified, six types from the field table, four from the divisor alone (PSIN-D14) |
| Array and map headers | Confirmed: `0x52`/`0x71` keep their own layouts, `0x5c`/`0x75` store `u32` length, `u32` capacity, `u64` reference (PSIN-D15); `0x73` stores `u32` capacity, `u32` length, `u64` reference (PSIN-D18) |
| Array elements | Confirmed for structure, reference, hash, enumeration and scalar elements; element bytes kept where the element value is not established (PSIN-D16) |
| Map entries | Confirmed: entries are the records of the target block, in stored order, not copies (PSIN-D16); a link states whether its target record was decoded (PSIN-D19) |
| Bit sets | Confirmed: `0x63`, `0x64`, `0x65`, `0x68` are 1, 2, 4 and 8-byte lanes, qualifier is the bit count (PSIN-D17) |
| Inline arrays | Confirmed for `0x50` and `0x53`: qualifier is the descriptor index, auxiliary the count, elements at the field's offset; `0x53` also carries one word past the elements that repeats the count. `0x54` is an inline array whose element storage is **not placed** (PSIN-D21) |
| Opaque widths | Established by the population for 65 type words; the value's meaning is not claimed (PSIN-D17) |
| Array-header pools (`0x5c`) | Confirmed on both stored blocks: 3,412 headers, every span inside its target (PSIN-D14) |
| Field semantics | Unknown |
| Every structure block decodable | **No**: one 55-byte `0x10` text pool in `data.rpf` does not end with a NUL, and the `0x13` pools of `packs.rpf` are undecided |
| `PMAP` family decoded | Yes for the grammar, on the 56 payloads of `data.rpf` and five of the six the wider sample adds; the family has its own document ([metadata/pmap](../pmap/README.md), PSIN-M01 to M08) |
| The 8,500 rows inside nested archives | **No**: reachable, not decoded |

## Population

A search of `<GAME_ROOT>` for readable `.zmt` rows found **865** rows in **10** archives: 657 in `data.rpf`, 113 in `packs.rpf`, 30 in `anim.rpf`, 28 in `levels.rpf`, 25 in `story000.rpf`, 7 in `core_restofworld.rpf`, 2 in `shared_minigame000.rpf` and one each in `navmeshes.rpf`, `story000_restofworld.rpf` and `textures.rpf`. The four archives named without a parent are nested under `pack/`; the search reports only their leaf name. Every row is RPF9 type 11.

Those 865 rows are only the `.zmt` rows of archives that are files on disk. Most archives in this installation are stored **inside** `data.rpf` and `packs.rpf`, and the search as it stood did not enter them, so it never saw their rows. Entering the archive a row holds (the search's `--recursive`, the census's walk) raises the count fourfold:

| Root | Rows at the searched file | Rows after entering the archives it holds | Archives opened |
| ---- | ------------------------: | ----------------------------------------: | --------------: |
| `data.rpf` | 657 | 5,321 | 42 |
| `packs.rpf` | 113 | 2,268 | 60 |
| `navmeshes.rpf` | 1 | 1,210 | 29 |
| `story000.rpf` | 25 | 184 | 64 or more |
| `levels.rpf` | 28 | 239 | 64 or more |
| `shared_minigame000.rpf` | 2 | 74 | 50 |
| `anim.rpf` | 30 | 30 | 64 or more |
| `story000_restofworld.rpf` | 1 | 29 | 19 |
| `core_restofworld.rpf` | 7 | 9 | 11 |
| `textures.rpf` | 1 | 1 | 21 |

The `64 or more` rows are roots where the walk stopped at a 64-archive budget, so their counts are floors. No nested archive needed temporary storage: every one was stored byte-for-byte in its row and could be read where it lies.

**9,365 `.zmt` rows are reachable** across these ten roots and the archives inside them, against 865 without entering an archive, and the figure is a floor.

Sizes of the 865 rows decoded here range from 215 to 17,406,784 bytes.

| Outcome | Rows |
| ------- | ---: |
| Decoded completely | 686 |
| Decoded partially: at least one block is not a structure the schema defines | 89 |
| `PMAP` family (counted before that family's decoder; see [metadata/pmap](../pmap/README.md)) | 62 |
| Not a `PSIN` container: `RBF0` payload | 27 |
| Not a `PSIN` container: the metadata resource form (`0DRP`) | 1 |

The 775 decoded containers hold 3,929,948 records between them. Every one of the 775 has a verified `CHKS` checksum and a copied resource header whose structure, enum and block counts equal the tables that were read (PSIN-D07).

### What the rest of the reachable population is

A recursive classification census of `data.rpf` — `archive census data.rpf --recursive --entries`, classifying each entry from a bounded decoded head and deserializing nothing — opened 42 archives and probed all 23,075 entries. It finished complete, with no failed archive and nothing stopped by a limit. **5,321** of those entries are RPF9 type 11, spread over 31 of the 42 archives:

| Recognised form | Entries |
| --------------- | ------: |
| `PSIN` signature | 2,573 |
| `RBF0` payload | 1,462 |
| `0DRP` resource form | 1,286 |

The census cannot tell the two `PSIN` families apart, because both carry the same magic. A sample of 129 of the 2,573 rows, every twentieth in census order, extracted each payload and read the first section tag: **126 are `LSCH` and 3 are `PMAP`**. That is a sample, not a count; the 3:126 ratio is consistent with the 62 `PMAP` rows of the 837 `PSIN` rows in the decoded population.

None of the 5,321 is text. The `0DRP` form is far more common inside nested archives than at the top level, where only one row of 865 is one.


## Container

Seven sections tile the payload exactly, the first of them being the `PSIN` section itself:

| Section | Contents |
| ------- | -------- |
| `PSIN` | the instance block table and the blocks |
| `LSCH` | the structure and field tables |
| `LENM` | the enumeration table; empty in 344 of 775 containers |
| `LSNS` | not decoded; empty in the studied `.zmt` population |
| `LGID` | not decoded; empty in the studied `.zmt` population |
| `LRSC` | a copy of the metadata resource header |
| `CHKS` | the integrity section |

The big-endian length at `+0x04` is the length of the `PSIN` section. A section with no body is eight bytes: the tag and the length.

## Instance block table

The table follows the `LSCH` descriptor relation: each entry is a little-endian `(type, byte length)` pair followed by eight `0xAA` bytes, the entries begin at `+0x08`, and eight `0x70` bytes end the table. Blocks follow in table order, each beginning on a 16-byte boundary and padded to one with zeros.

| Property | Observation |
| -------- | ----------- |
| First block | `0x10 + 16 × entries` |
| Entry | `u32` type word, `u32` byte length, 8 × `0xAA` |
| Terminator | 8 × `0x70` |
| Block alignment | 16 bytes; padding is zero in every accepted container |
| Block count | 1 to 1,093 |

A block's type word decides what it holds:

- If the type equals exactly one structure's name, the block holds that structure's records, each `size` bytes, and the block length must be a whole multiple of `size`.
- Otherwise the block is a value pool, keyed by one of the pool type words below.

A container may name more than one structure with the same name; a block whose type names several is then reported as unsupported rather than guessed at. No container in the studied population does this.

## Schema

All structure records come first, then every field record, in structure order.

| Record | Layout |
| ------ | ------ |
| structure, 32 bytes | `u32` name hash, `u32` signature, `u32` flags, `u32` zero, 8 × `0xAA`, `u32` record size, `u16` zero, `u16` field count |
| field, 16 bytes | `u32` name hash, `u32` byte offset, `u32` type word, `u32` auxiliary word |

The eight `0xAA` bytes stand where the resource form of the same metadata stores a pointer to the structure's member list, so the layout is the one the resource form uses with the pointer replaced by a marker.

The flags word is `0x200`, `0x300` or `0x400` in the studied population. The low byte is `0x0C` or `0x24` on the generated helper structures, which are numbered from `0x100` instead of hashed (PSIN-D13).

A field whose name hash is `0x100` is an element descriptor: it describes an array's element, or a map's key or value, and occupies no storage of its own. Its offset is zero whether or not the owning structure stores anything at zero.

## Type word

The low 16 bits are the type code; the high 16 bits qualify it and, for arrays, hold an index into the owning structure's field list. The auxiliary word holds an embedded structure's name, an enumeration's hash, or a map's key and value descriptor indices.

| Code | Meaning | Width | Confidence |
| ---- | ------- | ----- | ---------- |
| `0x01` | Boolean | 1 | Inferred |
| `0x05` | embedded structure | the structure's size | Confirmed |
| `0x07` | reference | 8 | Confirmed |
| `0x08` | `u64` | 8 | Inferred |
| `0x10` / `0x11` / `0x12` / `0x13` | `i8` / `u8` / `i16` / `u16` | 1 / 1 / 2 / 2 | Inferred |
| `0x15` / `0x16` | `u32` / `i32` | 4 | Inferred |
| `0x20` / `0x21` | `f16` / `f32` | 2 / 4 | Inferred |
| `0x32` / `0x33` / `0x34` | 3 or 4 `f32` components | 12 / 16 / 16 | Inferred |
| `0x44` | text slot | 16 | Unknown layout |
| `0x4a` | 32-bit hash | 4 | Confirmed |
| `0x4d` | 64-bit hash | 8 in a record, 4 in a pool | Inferred |
| `0x4f` | identifier, qualifier 5 | 8 | Inferred |
| `0x50` | inline array: `auxiliary` elements of the descriptor, at the field's offset | count x element | Confirmed layout (PSIN-D17) |
| `0x53` | inline array of `auxiliary` elements at the field's offset, then one word that repeats the count | count x element + 4 | Confirmed (PSIN-D21) |
| `0x54` | inline array whose element storage is not placed | — | Unknown (PSIN-D21) |
| `0x52` / `0x5c` | array | 16 | Confirmed |
| `0x60` / `0x61` / `0x62` | enumeration value | 1 / 2 / 4 | Inferred |
| `0x63` / `0x64` / `0x65` / `0x68` | bit set, lane 1 / 2 / 4 / 8 bytes | qualifier bits rounded to the lane | Confirmed (PSIN-D17) |
| `0x71` / `0x73` / `0x75` | map | 24 / 16 / 16 | Confirmed (PSIN-D18) |

The width of a field is also available from the schema itself: the next named field's offset, or the structure's size for the last field. That extent is reported for every field, so a field whose type is not in the table still has a known byte range.

The codes this table does not give meaning to, and the widths measured for them, are in [Field representations](#field-representations-2026-11-29). A code outside both tables is not read: its bytes are kept and the field is reported as unresolved, with the complete type word.

## Field representations (2026-11-29)

Every metadata document in `data.rpf` was decoded and the fields grouped by their complete type word. Two things came out of it that the field table alone does not give: the widths of the words the table leaves open, and the qualifier rules for bit sets and inline arrays.

### Widths measured over the population

A width is stated only where every field of that type occupies the same extent, or where the fields that occupy less have zero bytes past the width, so the wider slot is the value plus padding. The width is a fact about the storage; the meaning of the bytes is not claimed.

| Type word | Width | Field values | Basis |
| --------- | ----: | -----------: | ----- |
| `0x0c` | 4 | 23,076 | every wider slot is zero past four bytes |
| `0x0d` | 16 | 33 | the fields agree |
| `0x14` | 4 | 277,373 | every wider slot is zero past four |
| `0x17` | 8 | 14,797 | the fields agree |
| `0x30` | 8 | 38,869 | the fields agree; wider slots are zero past eight |
| `0x31` | 16 | 38,892 | the fields agree |
| `0x35` | 48 | 21,814 | the fields agree |
| `0x36` | 64 | 1,971 | the fields agree |
| `0x40` | 16 | 6 | the fields agree |
| `0x4b` | 4 | 2,015 | every wider slot is zero past four |
| `0x5a`, any qualifier | 8 | 301,498 over 41 distinct qualifiers | the fields agree; the qualifier does not change the width |
| `0x76` | 16 | 241 | the fields agree |
| `0x4d` composite (`0x044d`, `0x084d`, `0x0e4d`, `0x124d`, `0x1d4d`, `0x1e4d`, `0x0f4d`) | 4 | 249,466 | every occurrence occupies four bytes, contrary to the eight `type_width` states for `0x4d` |
| `0x4f` composite (`0x014f`, `0x024f`, `0x034f`, `0x054f`, `0x064f`, `0x074f`, `0x0f4f`) | 8 | 235,734 | every occurrence occupies eight bytes |

The composite rule is a rule about the observed pairs, not an established encoding. What the high byte selects is unknown, and no observed occurrence contradicts the rule. The second byte is **not** the field-table width: a `0x0e4d` field occupies four bytes in every occurrence while `type_width` states eight for `0x4d`.

Two candidates are stated and not claimed: `0x30` is eight bytes and `0x31` sixteen, which is what two and four single-precision floats occupy. Nothing in the data separates a float pair from any other eight bytes, so no value is read from either.

### Bit sets

The qualifier is the declared bit count and the code is the lane: `0x63` one byte, `0x64` two, `0x65` four, `0x68` eight. The stored width is the bit count rounded up to whole lanes, and the auxiliary word names the enumeration the bits belong to. A qualifier of zero declares no count.

**Superseded.** This file stated that every observed bit set declares 1 to 32 bits and occupies four bytes, and that a larger count was sized by a rule no value exercised. The population contradicts it: bit sets of 205 bits in 28 bytes exist, and 79,291 PSIN bit sets are wider than one 64-bit word. A reader that keeps eight bytes per set loses data on every one of them. All stored bytes are kept.

### The `0x73` map

`0x73` is the one map whose length is the second word: `{u32 first word, u32 length, u64 reference}`. The population has 8,296 maps of this code; the first word is 32 in every non-empty one, whatever the entry count, so it is neither the entry count nor a bound the entries are measured against. **Superseded:** this file stated that the 1,026 maps of the vehicle layout document were `0x73` and that the entry block advances by the first word times the entry stride. Those 1,026 maps are `0x75`, and the advance was never measured. The key and value descriptors are the low and high halves of the auxiliary word, as for `0x71`.

### Inline arrays

`0x50` and `0x53` are inline arrays whose elements start at the field's offset: the qualifier is the index of the element descriptor in the owning structure, the auxiliary word is the element count, and the array fits when `count x stride` is no larger than the field's extent, the rest being alignment padding. In the population, 702 of 706 `0x50` fields of the top-level documents fill their extent exactly.

An `0x53` field also carries one word past its elements, and that word equals the count: 46 of 74 such fields leave exactly four bytes over, and the rest leave that word plus alignment padding (8 bytes in 18, 12 in 1, 16 in 9). In the object graph of `data.rpf` row 476, every `0x53` field of the 28-byte form holds six single-precision floats followed by `06 00 00 00`, and the floats run in the ordered ramps a table of angles or weights would have. The word is not part of the elements and does not shift them.

`0x54` is not the same thing. **Superseded:** this file stated that all three codes share one encoding. Its one observed field (PSIN-D21) leaves eight bytes it cannot account for, and its two element records of structure `0x6491710E` read coherently only when they start eight bytes into the field: read from the field's offset they give a map and an array with a length past a zero second word and references to misaligned offsets; read eight bytes in, every reference binds an aligned record, the two maps state 2 entries against second words 3 and 9, and the float fields hold -1.0 and 360.0. That is one document, so the field's element offset is recorded as unestablished and the bytes are kept.

### Map entries that were not decoded

An entry is a link into the block its reference names, so a structurally valid link does not imply a decoded record. A link states whether its target record was decoded; the population has 1,040 entries whose target record was not, all in documents whose entry blocks were cut by the value budget or left unsupported. A reader that treats a link as a decoded entry reports values it never read.

### Text pools

A `0x10` pool is NUL-terminated UTF-8. A pool that does not end with a NUL is reported unsupported rather than split on a guess. This replaces the printable-ASCII rule, which refused 30 pools; 29 of them are valid UTF-8 with `\r\n` line endings and now read, and one 55-byte pool in `data.rpf` still does not end with a NUL. It is the only unsupported block of the population.

### Counts after the change

`data.rpf`, recursive, 23,075 rows. The walk reads 2,573 `PSIN` signatures — 2,517 `LSCH` documents and 56 `PMAP`, which the PMAP decoder reads — 15,768 `0DRP` and 1,462 `RBF0`: 19,803 recognised metadata resources, all of supported forms. The structural status over them is 19,800 decoded, 3 partial and 0 failed; the three partial are one `LSCH` document whose text pool has no terminator (row 338) and two a value budget cut (rows 143 and 611).

| Outcome | PSIN | 0DRP |
| ------- | ---: | ---: |
| Field values unresolved | 6,023 | 0 |
| Distinct type words unresolved | 3 | 0 |
| Field values opaque, width established | 1,205,785 | 264,051 |
| Distinct type words opaque | 65 | 8 |
| Bit sets wider than one 64-bit word | 79,291 | 0 |
| Map entries whose record was not decoded | 1,040 | 0 |
| Containers whose element type establishes no width | 23 | 0 |
| Unsupported blocks | 1 | 0 |
| Arrays whose element bytes were kept | 141,507 | 725 |
| Unresolved references | 2 | 0 |
| Truncated pools | 4 | 0 |
| Truncated documents | 2 | 0 |

**Superseded.** The figures of 1,571,720 and 1,850,868 values without an established width counted values whose width is now opaque, and the figure of 1,205,785 opaque values with 5,057 unresolved ones belonged to a pass that read `0x54` elements from the field's offset. That reading is withdrawn (PSIN-D21): the 966 `0x54` values are unresolved, the three failed containers and four unresolved references it produced in row 167 are gone, and the figures are 966 lower because the element records of those fields are no longer decoded.

The unresolved words are `0x54` (966 values whose element storage is not placed), `0x42` (4,337, a reference into a `0x10` pool in the resource form whose `PSIN` occurrences name no block this decoder can follow) and `0x77` (720, of which 715 have zero bytes past eight, so an eight-byte value in a sixteen-byte slot and a sixteen-byte value cannot be told apart). Two references bind nowhere, both in `data.rpf` row 189 (`0x39FBA401.zmt`) inside an `0x53` inline array of references: two of its stored words name no block, while the sibling element in the same array binds a record.

The 23 containers that were not read name an element type with no established width: 11 in row 312 whose element descriptor is a bit set with a qualifier of zero, and 12 in row 667 whose element descriptor is `0x53`.


## Enumerations

| Record | Layout |
| ------ | ------ |
| enumeration, 24 bytes | `u32` name hash, `u32` signature, 8 × `0xEE`, `u32` value count, `u32` zero |
| value, 16 bytes | `u64` value, `u32` name hash, `u32` zero |

The `0xEE` marker stands where the resource form stores the pointer to the value list. A 32-bit enum field matches a value whose low 32 bits are equal, so a value stored as a sign-extended 32-bit negative number matches too. Signedness itself is not established.

## Copied resource header

The `LRSC` body starts with `0DRP` and the object type byte `0x7A`. In this container the interesting words are:

| Offset | Type | Observation |
| ------ | ---- | ----------- |
| `+0x04` | `u8` | object type; `0x7A` in 775 of 775 |
| `+0x10` | `u32` little-endian | number of root objects |
| `+0x38` | `u16` little-endian | structure count |
| `+0x3A` | `u16` little-endian | enumeration count |
| `+0x3C` | `u16` little-endian | block count |

The three counts equal the tables that were read in 775 of 775 containers. That agreement is the strongest single validation of the decode: the section walk, the block table and the schema table are three independent reads of the same container, and a misread of any of them would break the equality.

The root-object count does not equal the number of structures nothing embeds, and no rule connecting the two is established.

## References

A reference is a `u64`:

```
word = (byte offset within the block << 20) | block
```

The block is counted from one; zero is the null reference. The offset must be a whole multiple of the target structure's size and the record it names must lie inside the block. Over the 775 decoded containers, every nonzero reference either satisfies that or names a block whose type is a value pool; a reference that satisfies neither is reported with the reason and not followed.

No pointer above `0x5FF…` occurs: `0x5xxxxxxx` and `0x6xxxxxxx` values are not resource pointers here, because the low 20 bits are a block number.

## Arrays and maps

Two header layouts exist, and which one a type uses is not a matter of taste: the bytes decide it.

| Form | Header | Confidence |
| ---- | ------ | ---------- |
| array `0x52` | `u64` reference, `u16` length, `u16` capacity, `u32` zero | Confirmed |
| array `0x5c` | `u32` length, `u32` capacity, `u64` reference | Confirmed (PSIN-D15) |
| map `0x71` | `u64` one, `u64` reference, `u16` length, `u16` capacity, `u32` zero | Confirmed |
| map `0x75` | `u32` length, `u32` second word, `u64` reference | Confirmed (PSIN-D15) |
| map `0x73` | `u32` first word, `u32` length, `u64` reference | Confirmed (PSIN-D18) |

**Superseded.** An earlier version of this file stated `0x5c` and `0x75` as `u16` length, `u16` capacity, `u64` reference, `u32` zero. That reading is refuted by the bytes: in a `0x5c` field whose header is `CD 01 00 00 CD 01 00 00 02 00 C0 05 …` the length and capacity are both 461 and the reference begins at byte 8, and the `u16` reading takes the capacity from the length's high half (always zero below 65,536) and the reference four bytes early. Every non-empty container that failed under the old reading fails exactly this way: 106,192 arrays and 8,122 maps reported a length that disagreed with a zero capacity, and the reference they read named no block. The corrected layout is the one a `0x5c` pool element holds and the one the resource form reads, so the two forms agree.

The length word is how many elements the array or the map holds. For an array the second word is the capacity, and a length within it is read as that many elements; a length **beyond** it contradicts the buffer and is reported, not guessed at. For a `0x71` map the second word equals the length in all 1,877 observed maps, and a length beyond it is a contradiction.

A `0x75` map's second word is larger than the entry count in the four maps that were first examined (16 entries against 114, 2 against 24, 64 against 509, 4 against 43), and what it counts is not established. A hash-table bucket count would explain a ratio of 7 to 12, and so would an allocated capacity, and no observed map separates the two. **Superseded:** this file stated that the word is never smaller than the entry count. Over the whole population it is: 7,242 of the 50,958 `0x75` maps state 2 entries against a second word of 1, and 2,534 state 2 against 2. A bucket count that can fall below the number of buckets used is not a hash-table size, and no bound of any kind is established. The word is never compared with the length, and the entries are the length's count either way.

A `0x73` map is the one form whose length is the second word. Its first word is 32 in every non-empty map of the population (8,253 maps), whatever the entry count, so it is not a capacity the entries are measured against and not a count of anything observed; it is kept as stored and never compared. The entries are the length's count from the reference's offset, as in every map form.

A `0x71` map that holds nothing is an all-zero header, so its count is read before its leading `one` word is checked. An empty `0x75` map stores no block either, so its reference is zero.

An array's element descriptor is the field whose name hash is `0x100` and whose index is the type word's qualifier; a map's key and value descriptors are the low and high halves of its auxiliary word. The descriptor's type word is the element type.

## Compound values (2026-11-29)

The element or entry representation is chosen by what the bytes establish, in this order. Nothing is inferred from a block's length divided by a count.

| Element type | Reading | Confidence |
| ------------ | ------- | ---------- |
| a structure (`0x05`) | the target block must be that structure's block, the offset a whole record, and `count` whole records are linked in place | Confirmed |
| a reference (`0x07`) | 8-byte words, each bound on its own | Confirmed |
| a 32-bit hash (`0x4a`) | 4-byte words, with name candidates beside them | Confirmed |
| an enumeration (`0x60`, `0x62`) | 1- or 4-byte values matched against the table | Confirmed |
| any other code | the target block's own element width, because the block is where the bytes are; the descriptor's field-table width only where the block establishes none; the block's pool type where neither does. A value is read only when a reader consumes exactly the stride; otherwise the bytes are kept | Confirmed for the width, candidate for the value |
| a code with no width anywhere | not read; the descriptor and the bytes are kept | — |

The stride rule has three sources and they are not equal. The target block holds the bytes, so its own element width governs; the descriptor's field-table width applies only where the block establishes none, which is the case of a block whose type this decoder does not interpret; the block's typed-pool stride applies where neither does. The order matters and the earlier version of this file had it wrong: it preferred the descriptor's width whenever the count fitted the span, which for a `0x4d` element means eight bytes even though a `0x4d` pool stores four, pairing two pool elements into one value. Nothing is ever inferred from a block's length divided by a count.

Two cases where the sources disagree were examined. A `0x4d` field is eight bytes in a record and four in a pool, so the pool's four bytes is the stride of an array of them. A composite element code such as `0x0e4d` or `0x054f` states no width of its own and is stored in a pool whose type is the low byte, `0x4d` or `0x4f`; the pool's width is the stride there too. No array in the scanned population stores elements at a width its block contradicts, so the two never compete in the data seen; the rule exists so that the case is decided by the storage, not by which candidate is tried first.

When the span is shorter than the count states, the elements are read until the block ends and the read is reported as a truncation. A document with a truncated read is not reported as wholly decoded.

Three outcomes are kept apart in the value model, and the counts state them apart:

| Outcome | Meaning |
| ------- | ------- |
| elements read | the element values are established (`scalars`, `hash32`, `enum32`, `reference`, `structure`, `records`) |
| elements kept | the stride is established and the value is not: the bytes are kept at that stride |
| empty | the count is zero, so no element value exists; the element type word is kept even when this decoder does not interpret it |

An empty array is not a decoding failure: there is no value to miss. An array of an uninterpreted element type that **holds** elements is one, and it is counted as such.

A container failure carries a stable category beside its text, so a population can be aggregated without parsing messages: `null_reference`, `block_outside_table`, `offset_past_block`, `descriptor_missing`, `element_type_undecoded`, `element_structure_unknown`, `span_past_block`, `offset_misaligned`, `target_type_mismatch`, `length_capacity_differ`, `trailing_word_non_zero`, `budget_refused`.

A map's entries are the records of the block its reference names: the offset is a whole multiple of the entry structure's size, and `count` records from there are the entries. They are the block's own records, not copies of them. That distinction is measurable. Reading them again per map decodes every value inside them a second time, and a map stored in an entry record expands again each time it is reached: one `data.rpf` document reaches 64 maps through 64-entry records and repeats the same blocks until the value budget stops it, and the first version of this implementation counted that document's 63,170 containers as 179,722. Duplicate keys survive because the records are read in stored order and a map is never folded into an object.

Every element read spends the document's value budget. An array is cut by the budget that is left and says how many of its elements were read; a block whose records do not fit is cut the same way. A truncated array is never reported as complete.

### Review corrections (2026-11-29)

A second pass over the population changed four things, three of them in the decoder and one in the reporting.

**The block decides the element stride.** The first version preferred the element descriptor's field-table width whenever the header's count fitted the span. That is an ordering argument, not evidence, and it is wrong for the one type where the record form and the pool form disagree: `0x4d` occupies eight bytes in a record and four in a pool. The target block's width now decides, the descriptor's width applies only where the block establishes none, and a value is claimed only when a reader consumes exactly the stride.

**A map's entries are the block's records.** The first version re-read them for every map. That duplicated every container inside them in the counts, and a map inside an entry record expanded again on every reach: 1,024 maps sampled from `data/ai/vehiclelayoutsets` produced 115,528 array values between them. The entries are now links to the block's records, so the block holds each value once and the counters count each container once.

**A truncated read is not a complete one.** One document (`data.rpf` row 312, `0x6A2E2D37.zmt`) reported status `decoded` while its own counters said the read was truncated. The status now includes the truncation.

**The second word of a `0x75` map is not established as a bucket count.** It is larger than the entry count in the four maps first examined and smaller in 7,242 of the 50,958 maps of the population, so no bound is established either way. It is not compared to the entry count.

| Counter | Before the review | After |
| ------- | ----------------: | ----: |
| PSIN arrays | 2,731,805 | 1,730,468 |
| PSIN maps | 244,801 | 117,881 |
| PSIN array elements | 9,886,594 | 7,104,459 |
| PSIN elements kept as bytes | 35,413 | 26,622 |
| PSIN undecoded containers | 30 | 14 |
| PSIN unresolved references | 0 | 0 |
| 0DRP arrays | 1,975,579 | 1,072,599 |
| 0DRP maps | 14,508 | 14,508 |
| 0DRP array elements | 29,530,049 | 15,082,369 |
| 0DRP undecoded containers | 0 | 0 |
| Documents decoded / partial / failed | 19,713 / 34 / 0 | 19,713 / 34 / 0 |
| Truncated documents (PSIN) | 4 | 3 |

The array, map and element counts fell because the duplicates are gone; nothing that was read before is unread now, and the two `budget_refused` containers that the duplication caused no longer occur. The still-unread values are 1,571,720 PSIN field values with no established width and 21,146 inline arrays, across 133 and 11 distinct type words; the fourteen undecoded containers are arrays whose element type is `0x30` and whose element width nothing establishes.

**The vehicle layout document reconciles as follows.** Before the fix, a walk that does not enter array element records saw 2,718 containers in `data/ai/vehiclelayoutsets` and read 474 of them (473 hash32 arrays and one structure array); every array that named elements failed its capacity check, so the 173,000 containers inside element records were unreachable and uncountable. After the fix the same document reports 62,144 arrays, 1,026 maps and 62,570 array elements, and every one of them is read. The figures 179,722 and 180,196 that an earlier handoff gave for this document are withdrawn: they counted the same records once per map that reaches them, and 180,196 cannot be reproduced from any stored measurement. The document holds 63,170 containers, counted once each.

## Value pools

| Type word | Contents | Width |
| --------- | -------- | ----- |
| `0x10` | NUL-terminated UTF-8 | variable |
| `0x4a` | 32-bit hashes | 4 |
| `0x07` | 64-bit reference words, not followed | 8 |
| `0x14` | 32-bit words of no established meaning | 4 |
| `0x16` | 64-bit words of no established meaning | 8 |
| `0x30` | eight-byte words of no established meaning | 8 |
| `0x33` | 16-byte words of no established meaning | 16 |

A text pool is NUL-separated parts. Each part is decoded as UTF-8 when it is valid and kept as bytes when it is not. A block that does not end with a NUL is reported as unsupported rather than split on a guess.

## Names

Structure and field names are the **case-sensitive** Jenkins one-at-a-time hash of the name as written. This is not the archive path hash, which folds case.

```python
def metadata_hash(name):
    h = 0
    for c in name.encode():
        h = (h + c) & 0xffffffff
        h = (h + (h << 10)) & 0xffffffff
        h ^= h >> 6
    h = (h + (h << 3)) & 0xffffffff
    h ^= h >> 11
    return (h + (h << 15)) & 0xffffffff

assert metadata_hash("Key") == 0x6098a50e
assert metadata_hash("Item") == 0x063fa3f2
assert metadata_hash("Position") == 0x0c928991
assert metadata_hash("Flags") == 0x4b621302
assert metadata_hash("CMloRoomDef") == 0x0b1811f1
assert metadata_hash("Position") != metadata_hash("position")
```

`Key` and `Item` are the two fields of the map entry structure in the studied `.zmt` population (PSIN-D13); the other three come from the map-format and vehicle specifications and are reproduced here only to show that the algorithm is the same one. A stored hash stays the identity: a name that reproduces it is an addition, and a hash with no name stays unresolved.

The map entry check is independent: the five entry records of `data/effects/focusmodetrailinfo` carry the field hashes `0x6098A50E` and `0x063FA3F2`, a name table holding `Key` and `Item` resolves exactly those two and nothing else, and the references in the `Item` fields bind to whole records of the block the map names. Both the hash and the map entry layout therefore agree with the map-format specification, which was derived without these payloads.

No other structure or field hash in the studied population was resolved by the built-in name tables. The names of most structures and fields are therefore still unknown, and the field semantics that would follow from them are unknown too.

## Blocks no structure defines: pool element types

A block whose type names no structure is a **pool of elements of that type**. The block type is not a field's type code, although the two vocabularies share values and the shared values do not always mean the same width:

| Block type | Element width | Field code of the same value |
| ---------- | ------------- | --------------------------- |
| `0x10` | variable, NUL-terminated text | `i8`, 1 byte |
| `0x16` | 8 | `i32`, 4 bytes |
| `0x4d` | **4** | 64-bit hash, 8 bytes |
| `0x4f` | **8** | identifier, 8 bytes when the qualifier is `5` |
| `0x31` | **16** | not in the type table |

So a block's element width is established from the blocks themselves, not carried over from the field type table (PSIN-D14).

### How the width is established

A width is accepted only when it divides **every** stored block length of that type. Divisibility is necessary, not sufficient: a wrong width can divide every length and then give the wrong element count. Each width therefore carries the grade of its evidence.

| Block type | Blocks observed | Lengths (bytes) | Width | Grade | Evidence |
| ---------- | --------------: | --------------- | ----: | ----- | -------- |
| `0x5c` | 2 | 8,272, 46,320 | 16 | **verified** | the header layout every one of the 3,412 stored elements states consistently, and every reference they carry binds a span inside the block it names |
| `0x01` | 2 | 18, 3,860 | 1 | `fieldWidth` | the field table assigns `0x01` one byte; 2,895 headers of one container form resource tile such a pool at a stride of one byte, which corroborates the width but is not a check the decoder repeats |
| `0x08` | 18 | 16 … 23,240 | 8 | `fieldWidth` | the field table assigns `0x08` eight bytes; every length divides |
| `0x11` | 2 | 2,895, 28,418 | 1 | `fieldWidth` | the field table assigns one byte |
| `0x15` | 6 | 4 … 40,680 | 4 | `fieldWidth` | the field table assigns four bytes |
| `0x21` | 11 | 12 … 40,680 | 4 | `fieldWidth` | the field table assigns four bytes |
| `0x32` | 1 | 393,216 | 12 | `fieldWidth` | the field table assigns twelve bytes |
| `0x34` | 11 | 1,408 … 1,037,232 | 16 | `fieldWidth` | the field table assigns sixteen bytes |
| `0x44` | 3 | 16, 2,800, 5,168 | 16 | `fieldWidth` | the field table assigns sixteen bytes |
| `0x52` | 1 | 192 | 16 | `fieldWidth` | the field table assigns sixteen bytes |
| `0x4d` | 12 | 8, 36, 64, 88, 132, 248, 472, 500, 5,000, 6,548, 49,248, 824 | 4 | `divisor` | the field table assigns eight bytes, and four of these blocks are not divisible by eight |
| `0x4f` | 21 | 8 … 23,896 | 8 | `divisor` | the field table states eight bytes for qualifier `5` and sixteen for `0f`; every stored pool was observed with qualifier `0`, which neither entry covers, so the length decides |
| `0x31` | 5 | 112, 448, 768, 1,104, 34,096 | 16 | `divisor` | every block divides by sixteen; each element is two floats followed by eight bytes that are zero in every observed element |
| `0x17` | 326 | 1,600 … 28,800 | 8 | `divisor` | not in the field table; every block divides by eight and not by sixteen (15,960 is not), and the block examined holds 2,000 identical 8-byte values |
| `0x42` | 2 | 200, 400 | 8 | `divisor` | the reference width the resource form states, taken as the pool's |

Three grades, and what each one means:

- **verified** — the decoder re-checks the layout on every element of every block of that type. Only `0x5c` meets that bar: every stored element is a header whose fields agree with each other and whose reference binds a span inside the block it names. `0x01` was graded verified in an earlier version of this file on the strength of one resource's tiling; at width 1 the alignment test cannot fail and no length can contradict the width, so the grade is the field table's and the tiling is population corroboration, not evidence the decoder produces.
- **`fieldWidth`** — the field type table assigns the same code this width, and no stored length contradicts it. The pool reading is not independently verified; the width is not in doubt for a record's storage, and no counterexample exists for the pool.
- **`divisor`** — the width is whatever divides every stored length, and nothing else supports it. A wrong width cannot misread a block it does not divide, but it can read one it does divide with the wrong element count. The values are preserved at the stated width and no meaning is assigned to them.

What a `0x4d`, `0x4f`, `0x31` or `0x17` element *means* is not established. Its boundaries are, and the bytes are preserved at that width.

**The `0x31` element is 16 bytes**: two `f32` and then eight bytes that are zero in every observed element. An earlier note in this file called the element "three `f32` and a zero word", which accounts for 12 bytes; that wording is superseded. Whether the trailing eight bytes are unused padding, a reserved pair of words or something else is not established.

### Array-header pools (`0x5c`)

A `0x5c` pool is a block of 16-byte **array headers**, each of which describes a run of elements in another block:

| Offset | Type | Contents |
| ------ | ---- | -------- |
| `+0x00` | `u32` | element count |
| `+0x04` | `u32` | capacity, equal to the count in every observed header |
| `+0x08` | `u64` | reference: block number in the low 20 bits, byte offset above them |

The reading is confirmed on both stored blocks, and two independent facts hold for every header:

| Resource | Block | Headers | Count == capacity | References |
| -------- | ----: | ------: | ----------------: | ---------- |
| `data.rpf!0xAFD1D892.zmt` | 94 | 517 | 517 / 517 | 498 non-null, all into block 75 (a `0x4a` hash pool); the 19 null references all state a zero count |
| `data.rpf!0x98531060A2A91C59.rpf!0x803E392C.zmt` | 2 | 2,895 | 2,895 / 2,895 | 2,895, all into block 1 (a `0x01` byte pool) |

Equality of the two length words is a property of every observed header, not a proven format invariant: no header with a count below its capacity was observed, and nothing establishes that such a header is malformed. A reader that meets one has no basis for calling it an error, so it should keep the bytes and report what it saw.

A header's reference has to state a span the target block can hold: the offset alone is not sufficient evidence, because `count` elements of the target's element stride can run past the end of the block the offset names. In the second resource every span fits: the 2,895 headers tile block 1 exactly, with offsets rising 0, 1, 3, 4, 5 … and an implied stride of 1.0 byte over 2,894 steps, which fixes both the header layout and the 1-byte width of a `0x01` pool.

The layout is the header the resource form stores in a `0x5C` field — `u32` length, `u32` capacity, `u64` reference — and not the header this container stores in one, which states its length words as `u16` and ends with a `u32` tail word. A pool element width is therefore not the field width of the same code, and here the two forms agree with each other rather than with their own field layout.

A `0x5c` block is only read as headers when every header validates — counts equal, count within `0x100000`, a null reference only with a zero count, and every non-null reference inside the block it names. A block that fails any of those is kept as stored and its bytes reported.

**Settled (2026-11-29).** The *field* layout of `0x5c` is the same `u32` length, `u32` capacity, `u64` reference the pool element holds. The open finding recorded here earlier - 2,917 array fields of one resource stating a length whose capacity read as zero, 943 naming an element type (`0x54f`) that was not decoded - had two causes. The capacity read as zero because it was taken from the length's high half; the element types were not decoded because no array element type other than structure, reference, hash and enumeration was read. Both are corrected: that resource's arrays now read their elements, and its references bind. The `0x54f` element type is still not interpreted, so its bytes are kept at the stride the target block establishes, and the element values are reported as not established rather than as absent.

### What this closes and what remains

Measured over `data.rpf` entered recursively, every row (23,075 rows, 2,573 `PSIN` payloads):

| | Blocks no structure defines | Documents reported partial |
| - | --------------------------: | ------------------------: |
| before | 97 | 72 |
| after | 31 | 34 |

The partial count rose by three in the compound-value pass, and the reason is stated rather than hidden: reading array and map elements spends the document's value budget, so a document whose values exceed it now reports the blocks that were cut. Four documents report a truncated pool; before, their elements were not read at all, so nothing was cut and nothing was said. The container that holds more than a million values is `data.rpf` row 143.

The 30 blocks besides that one are `0x10` text pools whose bytes are not NUL-terminated printable ASCII. They used to be handed back as empty pools with no reason and no counter, so the container still read as decoded; they are now reported as blocks that were not read, which is why 30 documents sit in the partial column. The other one is a `0x30` block of 64 bytes, stored once. It is not in the field type table, and a single length admits every divisor it has — 64 could be four 16-byte elements or eight 8-byte ones. What would settle it is a second block of the same type whose length shares only one plausible divisor, or a referencing array whose element count divides the length exactly.

**Superseded by `## Field representations (2026-11-29)`.** Twenty-nine of those thirty pools were valid UTF-8 with `\r\n` line endings, so the rule was refusing text, not non-text: the rule now needs a final NUL and keeps a non-UTF-8 part as bytes, and all twenty-nine read. The `0x30` block reads at eight bytes, because 38,291 fields of that type occupy eight bytes and the 578 wider slots are zero past eight. One 55-byte `0x10` pool remains the only unsupported block in `data.rpf`, and the population stands at 19,744 documents decoded, 3 partial, 0 failed.

A bounded scan of `packs.rpf` (30,000 rows, 40 nested archives, truncated by the row budget) holds two further types:

| Type | Blocks in the scanned rows | Lengths | Outcome |
| ---- | -------------------------: | ------- | ------- |
| `0x17` | 326 | 1,600 … 28,800 | read at 8 bytes |
| `0x13` | 254 | 1,536 … 23,552 | **not read** |

`0x13` is the one representation whose bytes do not choose a width. Every length is divisible by 4, and the values repeat in runs: one 14,336-byte block divides into 3,584 four-byte elements whose two `u16` halves are equal in 86.7% of cases, or into 7,168 two-byte elements whose neighbours are equal in 86.0% of cases. The field code of the same value is a `u16` (2 bytes), which agrees with neither reading in particular. Until an array with a `0x13` element descriptor states a count that divides a block's length exactly, these 254 blocks keep their bytes.

The earlier measurement in this file — 116 blocks in 89 containers, taken from 775 containers selected by declared row type — is **superseded**. It undercounted the population and is not comparable with the table above.

## What counts as a decoded container

A container is decoded only when all of the following hold. A container whose outer RPF row inflated is not thereby decoded.

1. The sections tile the payload and end at its last byte.
2. The block table satisfies the descriptor relation, and the blocks end at the `PSIN` section's length.
3. The `CHKS` checksum verifies.
4. The structure and field tables cover the `LSCH` body exactly.
5. The copied resource header's three counts equal the tables that were read.
6. Every block is either a whole number of records of one structure the schema defines, or a pool whose element width is established at any grade, or an array-header pool whose every header validates — where validating a header means the target block exists, the target’s element width is established, and `offset + count × stride` fits inside the target’s length, checked in 64 bits.

Partial means 1 to 5 hold but some block is neither. Unsupported means the container belongs to a family this document does not describe.

A note recorded against a container — alignment padding that is not zero, a header pool kept as stored, a decoded prefix cut by a limit — does not by itself make it partial: the note describes a block that was read whole, and what it says is counted separately. A block that was not read, a decoded pool shorter than its element count, or a header that disagrees with the tables does make it partial.

The status is **structural**: it says what happened to the blocks, not how much of the field schema is established. A container can be `decoded` and still hold values that were reached and not read, so the document counts them beside the status:

| Count | What it says | `data.rpf`, whole population |
| ----- | ------------ | ---------------------------: |
| `opaquePools` | pools whose element values are kept as bytes | 44 |
| `truncatedPools` | pools whose decoded prefix is shorter than their element count | 0 |
| `undecodedContainers` | arrays and maps whose span resolved and whose elements or entries were not read | 30 |
| `unresolvedReferences` | references, text values and container spans that bind nowhere | 0 |
| `containerFaults` | the same containers by stable failure category | 28 `element_type_undecoded`, 2 `budget_refused` |
| `arraysEmptyUnknownType` | empty arrays whose element type no width is established for | 32,383 |
| `arrayElementsKept` | array elements whose stride is established and whose value is not | 35,413 |

Those four figures are measured over `data.rpf` entered recursively on 2026-11-29, after the `0x5c`/`0x75` layout correction and the compound-value reading. The earlier figures - 169,313 undecoded containers and 71,030 unresolved references - are **superseded**; they are the counts of the same population under the reading that took the `0x5c` capacity from the length's high half and could not read a scalar or kept element.

The same run after the field-representation pass on 2026-11-29: 19,744 documents decoded, 3 partial, 0 failed. `undecodedContainers` is 26 (23 arrays whose element type states no width, 2 containers that report a length beyond their capacity and 1 whose offset lies past its block), `arrayElementsKept` is 141,507, `arraysEmptyUnknownType` is 29,134, `opaquePools` is 45, `unsupportedBlocks` is 1, `unresolvedReferences` is 6, `truncatedPools` is 4 and `truncatedDocuments` is 2. The figures in the table are kept as the record of the earlier pass.

Folding those into the status would make a structural verdict depend on how much of the field schema is decoded, and would hide the pools behind it. The rule is one function per form, and the CLI, JSON, XML and the desktop viewer all read it rather than derive their own.

## Unsupported containers

| Variant | Rows | Evidence |
| ------- | ---: | -------- |
| `RBF0` payload | 27 | the payload starts with `RBF0`, not `PSIN` |
| metadata resource form | 1 | `0DRP` and object type `0x7A` at `+0x10`, no `PSIN` magic |

The `PMAP` family is no longer unsupported: it is the second grammar of `PSIN`, and its type table, instance records, value forms and identifier sections are specified in [metadata/pmap](../pmap/README.md).

The metadata resource form carries the same self-describing tables in a resource rather than a `PSIN` container. Its own layout is not decoded here.

## Reproduction

```text
archive search <GAME_ROOT> --extension zmt --limit 100000 --json
archive search <ARCHIVE> --recursive --extension zmt --limit 100000 --json
archive inspect <ARCHIVE> --row <ROW> --json --sample 1
archive inspect <ARCHIVE> --row <ROW> --blocks --metadata-output <FILE> --json
archive inspect <ARCHIVE> --row <ROW> --block-table --metadata-output <FILE> --json
archive inspect <ARCHIVE> --row <ROW> --metadata-output <FILE> --metadata-xml --json
```

The first search yields the 865 rows of the archives that are files on disk. The second yields, for one archive, the rows of the archives stored inside it as well; `--max-archives` bounds how many archives one search opens. The third command reports, per row, whether the container decoded and what its counts are; the last two write the decoded document as JSON or XML. Four archives are nested under `pack/` and must be named by their full path, and a row inside a nested archive is selected with `--enter row:<ROW>`.

No game bytes, table dumps or extracted payloads are stored in this repository.

## Limits

- One build (`scarlett-e95020b2`) and one local installation were examined.
- The findings are confirmed on the 865 rows that were decoded. The other 4,664 rows reachable inside `data.rpf` are the same RPF9 type and one of the same three recognised forms, but they were classified from a head and not decoded: no count below covers them, and only the `LSCH` share of them is likely to have a schema at all.
- The search enters a nested archive only when the row's type declares the archive type. A row whose type is undeclared but whose payload is an archive is not entered, so the 9,365 figure is a floor for a second reason.
- The block-table, schema and header findings are confirmed on the containers that decoded. The `PMAP` family has its own document; the 62 containers of this sample are covered there, with one block in `packs.rpf` row 145 that does not divide into its declared record size.
- The type codes are adopted from a community specification and corroborated only in the weak sense that the values they produce are coherent (floats that look like positions and colours, references that bind to whole records, arrays whose lengths match their blocks). They are not derived from game code.
- The exhaustive measurement stands in `## Field representations (2026-11-29)`: one 55-byte `0x10` pool in `data.rpf` does not end with a NUL, and the `0x13` representations of the wider scan are undecided. The earlier figure of 116 blocks in 89 containers, taken from a partial selection, is superseded.
- The element types `0x14`, `0x17`, `0x30`, `0x31`, `0x35`, `0x36`, `0x4b`, `0x5a`, `0x61`, `0x73`, `0x76` and the `0x4d`/`0x4f` family with a non-zero second byte (`0x0e4d`, `0x054f`, `0x124d`, …) have widths established by the population and no established meaning. Their bytes are kept whole and they are counted as opaque: 1,205,785 values over 65 type words. **The earlier figures of 1,850,868 and 1,571,720 unresolved values are superseded.** Unresolved now means the width itself is not established, and that is 6,023 values: `0x54` (966, whose element storage is not placed), `0x42` and `0x77`. The second byte of a `0x4d`/`0x4f` code is **not** the field-table width: a `0x0e4d` field occupies four bytes in every occurrence, while `type_width` states eight for `0x4d`. What the second byte selects is not established, and a combination never observed is not assumed to share the family's width.
- A bit set keeps every stored byte. **The earlier statement that every observed bit set declares 1 to 32 bits and occupies four bytes is superseded**: bit sets of 205 bits in 28 bytes exist and 79,291 PSIN sets are wider than one 64-bit word. The qualifier is the bit count and the code is the lane.
- No field meaning is established, so no structure is assigned a purpose.
- The `.zmt` rows in this installation hold gameplay, effect, AI, container, UI and level metadata. Nothing in the population was established to be a vehicle, ped or weapon definition; see the note on vehicle names below.

## Open questions

- What do the blocks whose type no structure defines hold? Their type words are field type codes, but the element width does not follow the field width for every code; an array's element count against the block length would decide it.
- What does the second byte of a `0x4d`/`0x4f` type code select? A `0x0e4d` field is four bytes and a `0x054f` field is eight in every occurrence, so the base code's width does not apply to the composite; the selector itself is not identified.
- What does `0x77` hold? 715 of its 720 fields are zero past eight bytes, which an eight-byte value in a sixteen-byte slot and a sixteen-byte value both explain.
- Where do the elements of a `0x53` or `0x54` field start? In the one document whose elements hold containers they read coherently eight bytes into the field, which would put an 8-byte header before them; no observed field of either code fills its extent with a count times a stride, so no header size is established.
- Why does `0x42` name no block in the PSIN occurrences while its `0DRP` counterpart is an eight-byte reference into a `0x10` pool?
- What are the 23 containers whose element descriptor establishes no width? Eleven name a bit set with a qualifier of zero and twelve name `0x53`.
- What do the `PMAP` field kinds that the population does not establish encode?
- What does the structure signature word protect or identify?
- What do the `0x14`, `0x16` and `0x33` pools hold?
- Which fields are pointers into other resources, and how are those resources named?
- Does the `LRSC` root count have a structural rule?

## Note: vehicle names in `data/ai/vehiclelayoutsets`

`data/ai/vehiclelayoutsets` is `data.rpf` row 420 (1,497,144 bytes, 14 structures, 10 blocks). It holds a 3,431-element `0x4a` hash pool in block 9. Nine distinct values in that pool equal the case-sensitive hash of a curated GTA VI vehicle model name, including `manana` (36 occurrences) and `caddy` (8). Whether any field *names* the pool is not established, so **no vehicle-to-record mapping is established**. It is recorded as a lead, not a finding.

The compound-value pass changed what this document gives up, and the change is large enough to record (PSIN-D16):

| | Before 2026-11-29 | After |
| - | ----------------- | ----- |
| Containers read | 474 | 179,722 |
| Containers not read | 178,674 | 0 |
| Array elements read | 0 | 173,398 |
| References binding nowhere | thousands, from misread headers | 0 |
| Status | `decoded` | `decoded` |

The document is built almost entirely out of `0x5c` arrays, which is the type whose field header was read four bytes early: 473 empty arrays were read and every non-empty one failed. What the schema says now, field by field:

| Structure | Field | Type | Descriptor | Reading now |
| --------- | ----- | ---- | ---------- | ----------- |
| `0xE5FB6F57` (56 B) | `0x5EED6F20` | array `0x5c` | structure `0x082D946D` | `count` records linked in the target block |
| `0xE5FB6F57` | `0xEE2CF3AE` | array `0x5c` | structure `0x1C8A2D29` | `count` records linked |
| `0xE5FB6F57` | `0xAB572430` | map `0x75` | key 4, value 5 | entry records, in stored order |
| `0x1C8A2D29` (32 B) | `0x98874C72`, `0x4D48411D` | array `0x5c` | hash `0x4a` | 32-bit hash elements |
| `0x082D946D` (40 B) | `0xB1850017` | structure | `0x1C8A2D29` | an embedded record |
| `0x082D946D` | `0xF869A112` | `u32` | — | a 32-bit value |
| `0xBC203584` (24 B) | `0x4D48411D` | array `0x5c` | hash `0x4a` | 32-bit hash elements |
| `0xBC203584` | `0x4C3A1FBE` | `enum32` | `0x2421ADED` | a value matched against the table |
| `0x00000100` (64 B) | `0x6098A50E`, `0x063FA3F2` | hash, structure | — | the map entry: `Key` and `Item` |
| `0x00000101`, `0x00000103`, `0x00000105` | `0xB8794C89`, `0x93C495AF` | inline array `0x50` | 16 × `u8`, 16 × `0x00000100` | sixteen 16-byte values, each beside sixteen `Key`/`Item` pairs |

Three facts follow, and no more:

1. The document is a set of maps whose entries are `{Key: hash32, Item: structure}`. `Key` and `Item` are established by hash reproduction, and the map-entry check in `## Names` corroborates the entry layout independently.
2. An `Item` holds two arrays of 32-bit hashes and a map from a 32-bit hash to a structure. Which hashes are models, which are colours or layouts, and what the maps associate is **not** established: the field names do not resolve, and a hash equal to a model name is a candidate, never an identity.
3. The generated helper structures `0x101`, `0x103` and `0x105` pair a 16-byte value (an inline array of sixteen `u8`) with sixteen `Key`/`Item` entries. That shape is established; what the 16-byte value is, is not. It is the same pair the `B8794C89`/`93C495AF` investigation named, and it decodes without any new interpretation.
