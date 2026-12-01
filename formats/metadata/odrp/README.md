# 0DRP metadata resources

`0DRP` is the four bytes some RAGE metadata resources carry at system `+0x10`. It identifies a resource that stores the same self-describing tables a `PSIN` container holds — a structure schema, an enumeration table and blocks of typed records — as a resource with a system and a graphics segment instead of a container with sections.

The tag is a signature. Nothing here claims the bytes spell a format name, and no executable code path was traced.

## Status

| Part | Status |
| ---- | ------ |
| Tag and object type | Confirmed (ODRP-F01) |
| Header | Confirmed (ODRP-F02) |
| Structure table and its member pointer | Confirmed (ODRP-F03) |
| Field records and type word | Confirmed (ODRP-F04) |
| Enumeration table | Confirmed (ODRP-F05) |
| Block table and segment pointers | Confirmed (ODRP-F06) |
| Reference encoding | Confirmed (ODRP-F07) |
| Array, map and inline-array layouts | Confirmed (ODRP-F08) |
| Array elements and map entries | Confirmed: every array and map of `data.rpf` is read (ODRP-F23) |
| Text references into a text block | Confirmed (ODRP-F09) |
| Root block | Confirmed (ODRP-F13) |
| Block type words | Confirmed for structure-typed record blocks and pools (ODRP-F14) |
| Pool element widths | Graded per block type; `0x5C` verified, `0x31`/`0x4D`/`0x4F` from the population (ODRP-F22, ODRP-D17) |
| Block of array headers (`0x5C`) | Verified on the one stored block: 517 headers, every span inside its target (ODRP-F22) |
| Bit sets | Confirmed: `0x63`, `0x64`, `0x65`, `0x68` are 1, 2, 4 and 8-byte lanes, every byte kept (ODRP-D17) |
| Inline arrays | Confirmed: `0x50`, `0x53`, `0x54` share one encoding (ODRP-D17) |
| Opaque widths | Established by the population for 8 type words; no value claimed (ODRP-D17) |
| 16-byte text slot | Unknown (ODRP-F16) |
| Population | Confirmed, exhaustive for one archive (ODRP-F11) |
| Document family | Partial: label and dialogue tables, and one large object graph (ODRP-F19) |
| Field semantics | Unknown |

## Population

A recursive walk of `<GAME_ROOT>/data.rpf` found every row whose resource head carries the tag and decoded all of them:

| Measure | Value |
| ------- | ----- |
| Root archives walked | 1 |
| Nested archives entered | 41 |
| Entries walked | 23,075 |
| Resources carrying the tag | 15,768 |
| Decoded to full extent | 15,768 |
| Partial | 0 |
| Distinct payloads by SHA-256 | 15,672 |
| Row types | 1,286 type 11, 14,482 type 111 (ODRP-F18) |
| Sizes | 848 to 14,876,672 bytes |
| Structures per resource | 2 to 182 |
| Blocks per resource | 2 to 186 |
| Records per resource | 3 to 192,488 |
| Resolved text values | 4,215,226 |
| Deepest embedded structure | 3 levels |
| Resources carrying enumerations | 1,310, with 2,780 values in total (ODRP-F20) |
| Object type byte | `0x7A` in all 15,768 |

The 15,768 rows come from 16 distinct nested archives: `data.rpf` itself and 15 rows inside it. One nested archive holds 1,247 of them and the rest are spread over the others, up to 1,114 each.

The status is **structural**: `decoded` means every block was read to its full extent, not that every field's meaning is established. What was reached and not read is counted beside it, over the same population:

| Count | Value |
| ----- | ----: |
| `opaquePools` | 3 |
| `truncatedPools` | 0 |
| `undecodedContainers` | 0 |
| `unresolvedReferences` | 0 |
| `opaqueFields` | 264,051 |
| `bitsetsWide` | 0 |
| `mapEntriesUnavailable` | 0 |
| `arrays` / `arraysDecoded` | 1,072,613 / 1,072,613 |
| `maps` / `mapsDecoded` | 14,508 / 14,508 |
| `arrayElements` | 15,082,453 |
| `arrayElementsKept` | 725 |
| `arraysEmptyUnknownType` | 4,199 |

The `undecodedContainers` figure of 4,745 is **superseded**: it counted arrays whose element type this form did not read and empty arrays of an element type no width is established for. The first kind is read now, and the second is reported apart, because an array that states no elements holds no value to miss.

## Stored layout

All words are little-endian. Offsets are in the reconstructed system segment.

| Offset | Type | Value | Meaning |
| ------ | ---- | ----- | ------- |
| `+0x00` | `u64` | 0 | Zero |
| `+0x08` | `u64` | system pointer | Address of the page map |
| `+0x10` | 4 bytes | `30 44 52 50`, ASCII `0DRP` | Tag |
| `+0x14` | `u8` | `0x7A` | Object type. Meaning **Unknown** |
| `+0x18` | `u64` | 0 | Zero |
| `+0x20` | `u32` | 1 to 89 | Root block, counted from one (ODRP-F13) |
| `+0x28` | `u64` | system pointer | Structure table |
| `+0x30` | `u64` | system pointer, 0 when absent | Enumeration table |
| `+0x38` | `u64` | system pointer | Block table |
| `+0x40` | `u64` | system pointer | Target not established (ODRP-F02) |
| `+0x48` | `u16` | — | Structure count |
| `+0x4A` | `u16` | — | Enumeration count |
| `+0x4C` | `u16` | — | Block count |
| `+0x4E` | `u16` | 0 to 8, mostly 0 | Meaning **Unknown** (ODRP-F02) |

A page map at `+0x08` follows the resource conventions: the resource states how many system pages and how many graphics pages it has, and the map stores each page's stream bytes. Every observed resource has one or two system pages and no graphics page (ODRP-F12).

## Schema tables

A bit set keeps every stored byte and is sized by its declared bit count and its lane: `0x63` one byte, `0x64` two, `0x65` four, `0x68` eight. **An earlier version of this file stated that a bit set is eight bytes here and that every observed set declares 1 to 32 bits in four bytes; both are superseded.** The population has no bit set wider than one 64-bit word in this form, but the rule is the same rule the container form uses, and it keeps what it reads.

A structure record is 32 bytes:

| Offset | Type | Meaning |
| ------ | ---- | ------- |
| `+0x00` | `u32` | Structure name hash |
| `+0x04` | `u32` | Signature, a second hash beside the name |
| `+0x08` | `u32` | Flags |
| `+0x0C` | `u32` | Zero |
| `+0x10` | `u64` | System pointer to this structure's field records |
| `+0x18` | `u32` | Record size in bytes |
| `+0x1C` | `u16` | Zero |
| `+0x1E` | `u16` | Field count |

Where a `PSIN` container stores eight `0xAA` bytes in that record, the resource stores a pointer to the structure's fields (ODRP-F03). That one substitution is what separates the two forms: the schema record is otherwise the same 32 bytes.

A field record is the same 16 bytes `PSIN` stores (ODRP-F04): `{u32 name, u32 offset, u32 type word, u32 auxiliary}`. The type word is a low-16 type code and a high-16 qualifier, the same split `PSIN` uses, and the observed codes are the `PSIN` vocabulary. One width differs, because a resource stores a pointer where a container stores a marker (ODRP-F10): a `0x42` text reference is 8 bytes. A `0x65` bit set is not one of the differing widths; it is sized by its declared bit count, as in the container form.

An enumeration record is 24 bytes: `{u32 name, u32 signature, u64 system pointer to values, u32 count, u32 zero}`, followed by `count` records of `{u64 value, u32 name, u32 zero}` (ODRP-F05).

## Blocks and references

A block record is 16 bytes: `{u32 type word, u32 byte length, u64 pointer}`. The pointer names the segment and the offset of the block's bytes, so the block table addresses both segments (ODRP-F06).

A reference is a `u64` of `(byte offset << 20) | block`, the block counted from one, zero for null (ODRP-F07). Because the block names the segment, one reference word reaches either segment and no pointer value appears inside instance data. A decoder that reads the offset alone, or shifts by 16 rather than 20, misplaces every target.

The type word says what the block holds (ODRP-F14):

| Type word | Contents | Observations in `data.rpf` |
| --------- | -------- | -------------------------- |
| A structure's name hash | `length / size` whole records of that structure | 174 of 186 blocks in the largest resource |
| `0x10` | NUL-terminated text pool | 14,520 |
| `0x101` | One-byte boolean elements | 14,482 |
| `0x4A`, `0x14`, `0x16`, `0x33`, `7` | Hash, word and reference pools | 5 blocks in the largest resource |
| A field code with an established width | Elements of that type | 7 blocks in the largest resource |

A reference64 pool (`7`) is a list of references that no record field names; its entries still count as inbound when roots are derived.

The element width of a pool is the pool's own, not the field width of the same code (ODRP-F22): `0x31` holds 16-byte elements, `0x4D` holds 4-byte elements although a `0x4D` field is 8 bytes, `0x4F` holds 8-byte elements, and `0x5C` holds the 16-byte array header this form also stores in a `0x5C` field. The container form uses the same widths, which is why one reader serves both.

Each width carries the grade of its evidence, because dividing every stored length is necessary and not sufficient: a wrong width divides too, and then counts the wrong number of elements. `0x5C` is **verified**: the header's four fields agree with each other across all 517 elements, and the references they carry tile the target block. `0x31`, `0x4D` and `0x4F` now carry the **population** grade: each width is the extent the fields of that type occupy across every metadata document in `data.rpf`, and where a field's extent is wider the bytes past the width are zero, so the wider slot is the value plus padding. A `0x31` element is 16 bytes, and the upper eight bytes are nonzero in most of the 38,892 `0x31` fields of the population, so the second half holds stored data rather than padding.

The four blocks of the largest resource that used to be unsupported are now read: `0x31` as 48 elements of 16 bytes, `0x4D` as 17 elements of 4 bytes, `0x4F` as 31 elements of 8 bytes, and `0x5C` as 517 array headers (ODRP-F22). Every one of the 517 states the same count and capacity — a property of every observed header, not a proven invariant — and all 498 non-null references bind to the resource's `0x4A` hash pool; the 19 null references all state a zero count. Each binding is checked against the whole span rather than the offset alone: `offset + count × stride` has to fit inside the target block's length, and all 498 do. The resource therefore decodes whole: 186 blocks, no unsupported block, status `decoded`.

A pool's element layout is not the container's field layout for the same type word. A `0x5C` pool element is `{u32 count, u32 capacity, u64 reference}`; this form reads the same three words in a `0x5C` field, and the container form does too - the two earlier statements that the container's `0x5C` field used `u16` length words and ended with a `u32` tail are **superseded** (see the `PSIN` note, PSIN-D15). The verified grade covers the pool element; the field reading is corroborated by the same bytes and by the container form agreeing with it.

## Values

Container layouts are the ones `PSIN` stores, with one divergent pair (ODRP-F08):

| Code | Form | Layout |
| ---- | ---- | ------ |
| `0x52` | Array | `{u64 reference, u16 length, u16 capacity, u32 zero}` |
| `0x5C` | Array | `{u32 length, u32 capacity, u64 reference}`; a length within the capacity is read, a length beyond it is reported |
| `0x75` | Map | `{u32 length, u32 second count, u64 reference}`; the second word is larger than the length in every observed map, its meaning is not established, and the two are never compared |
| `0x50` | Inline array | The elements themselves, inside the record |
| `0x53` | Inline array | The elements at the field's offset, then one word that repeats the count; in row 476 every sample is six floats and `06 00 00 00` |
| `0x54` | Inline array, element storage not placed | The field keeps its bytes (ODRP-D17) |

The element representation is the container form's rule (PSIN-D16): the target block's own element width decides, because the block is the storage; the element descriptor's field-table width applies only where the block establishes none, and the block's typed-pool stride only where neither does. A value is read when a reader consumes exactly that stride and the bytes are kept otherwise. Every array and map in `data.rpf` is read: 1,072,613 arrays and 14,508 maps, holding 15,082,453 elements, of which 725 are kept at an established stride with no established value. 4,199 empty arrays name an element type no width is established for and are counted apart.

A field whose stored width the population establishes and whose meaning it does not is `opaque`, with the width recorded and every byte kept. This form has 264,051 opaque field values over 8 type words: `0x14` (218,297), `0x30` (26), `0x31` (2), `0x36` (2,763), `0x014f` (4), `0x024f` (23,422), `0x0e4d` (6,341) and `0x0f4d` (13,196). The bytes were kept before this pass too, but nothing said which width they occupied, so a reader could not tell a value it had not read from one it had. None of them is claimed as a value.

The earlier figure of 1,975,579 arrays and 29,530,049 elements counted a map's entries a second time: an entry block is also a block of records, so every container inside it was counted once as block content and once per map that reaches it. The entries of a map are those block records, not copies, and they are now links. No value was lost by the change: every non-empty map in the sample examined points at a block this form decodes as whole records, which is why no 0DRP block is unsupported.

A map's buckets and entries are records of a structure the schema defines: the bucket records carry the key hash and a reference to the entry records. Both are read as records of their structures, not as raw words. The entries a map names are the records of the block its reference points at, read in stored order, so a duplicate key survives as a separate entry.

A `0x42` field is an 8-byte reference into a `0x10` text block. The referenced string runs to the next NUL; the block as a whole is a run of NUL-terminated UTF-8 strings (ODRP-F09). 4,215,226 text values resolve across the population, every one of them valid UTF-8 (ODRP-F21). A block whose last string carries no terminator holds bytes the format does not divide; the population has none.

A `0x44` field is a 16-byte slot in the record itself. The observed bytes hold a length, a capacity and a reference-shaped word, but no string can be read from them at the offsets the container form uses, so the layout stays **Unknown** (ODRP-F16). The bytes are kept.

### Review corrections (2026-11-29)

A second pass changed three things here. The element stride is the target block's own width first, not the element descriptor's, because the block is the storage (the same correction the `PSIN` note records). A map's entries are the block's records rather than copies read per map, which removes the duplication that made the counters report 1,975,579 arrays and 29,530,049 elements where the resources hold 1,072,599 and 15,082,369. And a field whose storage is narrower than its type, or which lies past its record, now reports that reason instead of the general one: this form used to have only the one category, so its counter of values whose storage is narrower than their type read zero while the container form's read the same population apart.

## Roots

The header names one root block, and the derivation from the decoded references — every structure block no reference reaches — agrees with it in 15,768 of 15,768 resources (ODRP-F13). The two readings are independent: one is a stored word, the other a walk of every reference, so the agreement is evidence that the word is a root block rather than a count.

That agreement also explains the word's small range. It is 2 in 14,485 resources, 1 in 1,247, 3 in 35 and 89 in one; those are block numbers, not document counts.

## Document family

Partial, at family level (ODRP-F19).

- The type 111 rows arrive with a native extension. The one opened by hand is a `zldbmt` file inside the nested archive `data.rpf!2`: 4 structures, 4 blocks, 19 records and 16 resolved text values, and every record holds one sentence as a `0x42` text reference — one label per record. The first row of that archive holds 23 records and 20 text values, and the second 410 records and 377 text values, so the archive is a label table of a few dozen to a few hundred sentences per resource.
- The type 11 row `data.rpf` 476 is 14,876,672 bytes with 182 structures, 38 enumerations, 186 blocks and 290,795 records, and no text values. It is an object graph whose blocks reference each other through single references; its structure names stay unknown hashes.

So the observed population is display text and the tables that organise it, not asset geometry, vehicles, weapons or textures. Nothing in the decoded values names a mesh, a texture or a model.

## Unknowns

- The object type byte `0x7A`, the `u16` at `+0x4E` and the pointer at `+0x40`.
- The layout of a `0x44` 16-byte slot.
- The four blocks of ODRP-F17 are read (ODRP-F22): three are element pools of an established width and one is a block of 517 array headers. Their element *meanings* remain unknown, as every field's do.
- The 725 array elements kept as bytes: their stride is established and their value is not.
- The element types of the 4,199 empty arrays. The count is zero, so no value is missing; the type is simply not interpreted.
- Whether the 4-byte `0x4D` elements are hashes, indices or something else: the width is established, the value is not.
- Every field's meaning. The decoder reports storage, not semantics.
- Whether a resource may carry a graphics-segment block: none was observed, because no resource had a graphics page.

## Reproduction

The walk was produced with the application's 0DRP decoder, used as a measurement tool. It splits each payload from the row's page table and the page map and then reads the tables:

```text
cargo run -p lforge-rage9 --release --example odrp_population -- \
    "<GAME_ROOT>/data.rpf" --executable "<EXECUTABLE>" --recursive --types
lforge archive inspect "<GAME_ROOT>/data.rpf" --row 476 --metadata-output doc.json
lforge archive inspect "<GAME_ROOT>/data.rpf" --enter row:2 --row 0 --metadata-output doc.xml --metadata-xml
```

No tool in this repository decodes the form. The archive and resource conventions it builds on are in [RPF9](../../containers/rpf9/README.md) and [resources](../../resources/README.md).

## Limits

- One build and one local installation were examined.
- The graphics segment is untested against real data.
- Text and names are game content. Only counts, layouts and structure are recorded here.
- No executable code path was traced, so no claim rests on engine code.
