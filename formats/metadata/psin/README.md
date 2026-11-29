# PSIN, `LSCH` family (decoded metadata)

A GTA VI `.zmt` row holds a `PSIN` container whose first section is `LSCH`. Inside it is a complete, self-describing document: a schema of structures and fields, optional enumerations, an instance block table, and a copy of the metadata resource header. This document records what was established by decoding those containers from a local game installation.

The framing — the section walk, the `LSCH` descriptor table, the `PMAP` family and the `CHKS` checksum — is documented separately in [unknown/psin](../../unknown/psin/README.md). Findings there keep their `PSIN-F` numbers; the findings here use `PSIN-D` numbers.

Numbers as of 2026-11-28. Confidence is **confirmed**, **inferred** or **unknown**, in the sense the rest of this repository uses.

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
| Type codes and their widths | Inferred from an external specification, corroborated by decoding (PSIN-D11) |
| Pool element widths | Graded per block type: `0x01`/`0x5c` verified, six types from the field table, five from the divisor alone (PSIN-D14) |
| Array-header pools (`0x5c`) | Confirmed on both stored blocks: 3,412 headers, every span inside its target (PSIN-D14) |
| Field semantics | Unknown |
| Every structure block decodable | **No**: one `0x30` block in `data.rpf`, and the `0x13` pools of `packs.rpf` |
| `PMAP` family decoded | **No**: 62 containers stop at the framing |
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
| Not decoded: the `PMAP` family | 62 |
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
| `0x4d` | 64-bit hash | 8 | Inferred |
| `0x4f` | identifier, qualifier 5 | 8 | Inferred |
| `0x50` | inline array: `auxiliary` elements of the descriptor | count × element | Inferred |
| `0x52` / `0x5c` | array | 16 | Confirmed |
| `0x60` / `0x62` | enumeration value | 1 / 4 | Inferred |
| `0x65` | bit set | 16 | Inferred |
| `0x71` / `0x75` | map | 24 / 16 | Confirmed |

The width of a field is also available from the schema itself: the next named field's offset, or the structure's size for the last field. That extent is reported for every field, so a field whose type is not in the table still has a known byte range.

Type codes not in this table are not read. Their bytes are kept and the field is reported as unresolved.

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

| Form | Header |
| ---- | ------ |
| array `0x52` | `u64` reference, `u16` length, `u16` capacity, `u32` zero |
| array `0x5c` | `u16` length, `u16` capacity, `u64` reference, `u32` zero |
| map `0x71` | `u64` one, `u64` reference, `u16` length, `u16` capacity, `u32` zero |
| map `0x75` | `u16` length, `u16` capacity, `u64` reference, `u32` zero |

In every observed header the length and capacity words are equal and the trailing word is zero. The reference names the block that holds the elements, and the element descriptor's index in the owning structure's field list is the type word's qualifier for an array and the low and high halves of the auxiliary word for a map.

An array's element descriptor may name:

- a structure: the block holds that structure's records, and each element is a whole record;
- a reference: the block is a reference pool and the array selects 8-byte words;
- a 32-bit hash: the block is a hash pool and the array selects 4-byte words;
- an enumeration: the block is a 32-bit value pool.

A map's reference names a block of entry structures; each entry is a record of that structure, and its fields are the stored key and value.

## Value pools

| Type word | Contents | Width |
| --------- | -------- | ----- |
| `0x10` | NUL-terminated printable ASCII | variable |
| `0x4a` | 32-bit hashes | 4 |
| `0x07` | 64-bit reference words, not followed | 8 |
| `0x14` | 32-bit words of no established meaning | 4 |
| `0x16` | 64-bit words of no established meaning | 8 |
| `0x33` | 16-byte words of no established meaning | 16 |

A text pool's bytes must be printable ASCII with NUL separators and a final NUL; otherwise the block is reported as unsupported rather than split on a guess.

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

**Open finding, outside the pool reading.** The *field* layout is not established, and in the population it does not decode at all. In `data.rpf!0x98531060A2A91C59.rpf!0x803E392C.zmt` all 3,861 array fields are type `0x5C` and every one of them holds an error: 2,917 state a length whose capacity word is zero under the container's field layout, and 943 name an element descriptor type (`0x54f`) the schema does not decode. The document still reads as `decoded`, because every block was read to its full extent, and it states `undecodedContainers: 3884` and `unresolvedReferences: 2921` beside that verdict. Whether the field layout's capacity word means what the reader assumes, or the array elements are simply not read yet, is not settled here. Reading array and map elements is a separate piece of work.

### What this closes and what remains

Measured over `data.rpf` entered recursively, every row (23,075 rows, 2,573 `PSIN` payloads):

| | Blocks no structure defines | Documents reported partial |
| - | --------------------------: | ------------------------: |
| before | 97 | 72 |
| after | 31 | 31 |

The 30 blocks besides that one are `0x10` text pools whose bytes are not NUL-terminated printable ASCII. They used to be handed back as empty pools with no reason and no counter, so the container still read as decoded; they are now reported as blocks that were not read, which is why 30 documents sit in the partial column. The other one is a `0x30` block of 64 bytes, stored once. It is not in the field type table, and a single length admits every divisor it has — 64 could be four 16-byte elements or eight 8-byte ones. What would settle it is a second block of the same type whose length shares only one plausible divisor, or a referencing array whose element count divides the length exactly.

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
| `undecodedContainers` | arrays and maps whose span resolved and whose elements or entries were not read | 169,313 |
| `unresolvedReferences` | references, text values and container spans that bind nowhere | 71,030 |

Folding those into the status would make a structural verdict depend on how much of the field schema is decoded, and would hide the pools behind it. The rule is one function per form, and the CLI, JSON, XML and the desktop viewer all read it rather than derive their own.

## Unsupported containers

| Variant | Rows | Evidence |
| ------- | ---: | -------- |
| `PMAP` family | 62 | the first section tag is `PMAP`; the pre-section area is a block directory, not a descriptor table |
| `RBF0` payload | 27 | the payload starts with `RBF0`, not `PSIN` |
| metadata resource form | 1 | `0DRP` and object type `0x7A` at `+0x10`, no `PSIN` magic |

The `PMAP` family is the older GTA V layout: sections `PMAP`, `PSCH`, `PSIG`, optionally `STDN` or `STFN`, then `STNS` and `CHKS`, with the block directory inside `PMAP`. Its instance data is not decoded here.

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
- The block-table, schema and header findings are confirmed on the containers that decoded. The 62 `PMAP` containers are outside everything here except their section tags.
- The type codes are adopted from a community specification and corroborated only in the weak sense that the values they produce are coherent (floats that look like positions and colours, references that bind to whole records, arrays whose lengths match their blocks). They are not derived from game code.
- The exhaustive measurement stands in `### What this closes and what remains`: one `0x30` block in `data.rpf`, and the `0x13` and `0x30` representations the wider scan found. The earlier figure of 116 blocks in 89 containers, taken from a partial selection, is superseded.
- No field meaning is established, so no structure is assigned a purpose.
- The `.zmt` rows in this installation hold gameplay, effect, AI, container, UI and level metadata. Nothing in the population was established to be a vehicle, ped or weapon definition; see the note on vehicle names below.

## Open questions

- What do the 116 blocks whose type no structure defines hold? Their type words are field type codes, but the element width does not follow the field width for every code; an array's element count against the block length would decide it.
- What is the `PMAP` family's instance layout?
- What does the structure signature word protect or identify?
- What do the `0x14`, `0x16` and `0x33` pools hold?
- Which fields are pointers into other resources, and how are those resources named?
- Does the `LRSC` root count have a structural rule?

## Note: vehicle names in `data/ai/vehiclelayoutsets`

`data/ai/vehiclelayoutsets` (1,497,144 bytes, 14 structures, 10 blocks) holds a 3,431-element `0x4a` hash pool. Nine distinct values in the decoded document equal the case-sensitive hash of a curated GTA VI vehicle model name, including `manana` (36 occurrences) and `caddy` (8). The values sit in 32-bit hash arrays whose owning field and element descriptor are not named, and the structures' names do not resolve, so **no vehicle-to-record mapping is established**. It is recorded as a lead, not a finding.
