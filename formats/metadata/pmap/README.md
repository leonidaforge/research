# PMAP

`PMAP` is the second grammar of the [PSIN](../../unknown/psin/README.md) container:
a payload whose first section tag is `PMAP` instead of `LSCH`. This document
specifies the decoded document: the type table, the instance records, the value
forms and the identifier sections, which the framing document left open at
PSIN-F17.

The framing itself is not repeated here: the `PSIN` header, the tagged section
walk, the `PMAP` pre-section block table, the block padding rule and the `CHKS`
integrity section are PSIN-F02, F04, F11, F15 and F16.

Identity: ASCII `PSIN` at offset 0, first section `PMAP`, so the tag at
`+0x04` points at `50 4D 41 50`. Row type does not identify the family
(PSIN-F07). Observed in RPF9 type 11 rows.

## Status

| Part | Status |
| ---- | ------ |
| Family identification (`PSIN` then `PMAP`) | Confirmed (56/56 in the value sample, PSIN-M01) |
| Block directory (`PMAP` body) | Confirmed (PSIN-F15, F16) |
| `PSCH` type table framing: count, id/offset pairs, offset rule | Confirmed (56/56, PSIN-M01) |
| Structure type value: size, 12-byte field records, trailer | Confirmed (56/56, PSIN-M01) |
| Enumeration type value: 16-byte member records | Confirmed (56/56, PSIN-M02) |
| Instance block: record size, block length and id | Confirmed (56/56, PSIN-M03) |
| Descriptor field (name hash `0x100`) occupies no storage | Confirmed (56/56, PSIN-M04) |
| Value forms: flag, 32-bit hash, inline string, name reference | Confirmed (56/56, PSIN-M05) |
| `PSIG` body: one `u32` per type in table order | Confirmed (56/56, PSIN-M06) |
| Identifier sections `STDN`, `STFN`, `STNS` | Confirmed (layout, 56/56, PSIN-M07); `STFN`'s leading word is uninterpreted |
| Field-name hash domain | Confirmed (case-sensitive one-at-a-time, PSIN-M08) |
| Field meanings, `PSIG` signature meaning, identifier bytes | Unknown |
| Composite value kinds `0x0C` and `0x0D` | Unknown (kept as bytes) |

## Layout

All integers in the type table, the instance records and the directory are
big-endian unless a field says otherwise. `STNS` is the exception and is
little-endian.

### Directory (`PMAP` section body)

```text
u32  mode            observed 3 in the population
u32  second word     zero in the sample
u16  block count B
u8[6] 0x70           constant
B × { u32 id, u32 offset, u32 zero, u32 length }
```

The blocks sit before the first section, the first at `+0x10`, each padded with
`0x70` to a 16-byte boundary, and the last not padded (PSIN-F15, F16). A block
whose id is `1` is the name table (PSIN-F21). A block whose id equals a
structure type id holds that structure's records. Any other id is kept as
stored.

### Type table (`PSCH` section body)

```text
u32 count P
P × { u32 id, u32 offset }      offset = value start + 8
P × value                       in pair order
```

The pairs are in the same order as the values and the last value ends at the
body length. Each value starts with one word:

```text
bits 31..24  kind          0 structure, 1 enumeration
bits 23..16  subtype       0 for the ordinary form, 2 for a generated helper
bits 15..0   count         field records, or enum member records
```

A structure value continues with:

```text
u32  record size
count × { u32 reference, u32 name, u8 kind, u8 qualifier, u16 offset }
u32  trailer            zero, or a word with no established meaning
```

An enumeration value continues with one 16-byte record per member:

```text
count × { u32 name, u32 zero, u32 zero, u32 value }
```

`name` in a field record is a 32-bit hash of the field name (PSIN-M08), and
`reference` is a type id of the same document, or zero. A field record whose
`name` is `0x100` is a descriptor: it describes an element type and occupies no
storage (PSIN-M04).

### Instance block

A block whose id names a structure type holds records of the declared size, with
no header:

```text
length / size × size bytes
```

The length is a whole multiple of the record size in every observed block
(PSIN-M03). A field's storage is the bytes from its offset to the next stored
field's offset, or to the record size for the last one. Every observed record is
big-endian throughout.

### Name table (block id `1`)

NUL-separated strings, the last terminated (PSIN-F21). A name reference selects
one of them by byte offset, and only at the start of an entry. Only the first
block carrying the name-table id is read as the table; a repeat is kept as bytes.

### Identifier sections

`STDN`:

```text
n × 16-byte identifiers, no header
```

`STFN`:

```text
u32 leading word, then 16-byte identifiers to the end of the body
```

The leading word is **not** the entry count. The one payload carrying this section
stores `0x83060001` (2,198,175,777) against 58 identifiers. No meaning is claimed
for the word; it is kept as stored.

`STNS` (little-endian):

```text
u32 count, u32 version,
count × u32 length, and a u32 id after every table but the last,
then the tables, then zero padding to a 16-byte boundary
```

A body that does not tile into these shapes is reported, not guessed at
(PSIN-M07). The bytes of an identifier are kept as stored: no position, hash or
count inside one is claimed.

### `PSIG`

One big-endian `u32` per type, in `PSCH` order, no header (PSIN-M06). The word
is kept as stored; no meaning is established for it.

## Values

The four observed forms and their coverage across the value sample:

| Field storage | Value | Fields |
| ------------- | ----- | -----: |
| `kind` 0, qualifier 0, one byte, 0 or 1 | Boolean flag | 1,256 |
| `kind` 0x0B, qualifier 7, four bytes (eight with a zero tail) | 32-bit hash | 5,164 |
| `kind` 0x0B, qualifier 3, sixteen bytes, last byte `0x80 \| length` | UTF-8 string of up to 15 bytes | 520 |
| `kind` 0x0B, qualifier 2, eight bytes, `(offset << 20) \| block` | name-table reference | 7,115 |
| any other kind or qualifier | stored bytes | 33,528 |

A name reference binds only into block `1`, and only at an offset that starts an
entry. A reference into another block, a block number past the directory, an
offset that starts no entry and bytes that are not a terminated string are
distinct faults; a faulted reference is reported, not followed (PSIN-M05). Every
name reference in the sample binds.

The remaining 33,528 values have an established extent and no established
representation. Composite kinds `0x0C` and `0x0D` are the largest group among
them; their internal framing is not established and none is decoded.

## Field-name hashes

Field names, enum member names and type ids are hashes in the case-sensitive
one-at-a-time domain the metadata formats share (../identifiers.md).
The sample's field-name hashes include values that a dictionary preimage
reproduces, which is what places them in that domain rather than in a second
hash function; a preimage is a candidate, not an established identity
(PSIN-M08). No name is claimed for a hash that has no preimage, and a stored
hash stays the identity in every serialized document.

## Status rule

A document is reported as whole when the type table tiled, the block table
followed the `0x10`/16-byte chain, every block that names a structure divided
into its records, every identifier body tiled and no read limit stopped a walk.
A block table that leaves that chain, a block that does not divide, a field
placed outside its record, an identifier body that does not tile and a read limit
are all reported as partial. A block id below `0x100` that names no type is not a
fault: its bytes stay in the payload and it is counted as a block with no grammar.

## Population

The 56 `PMAP` payloads of `data.rpf`, all distinct, 216 to 240,940 bytes,
1,694,984 bytes in total, all with a verified `CHKS`:

| Measure | Value |
| ------- | ----- |
| Payloads | 56 |
| Types | 911 |
| Structures / enumerations | 739 / 172 |
| Field records | 3,885 |
| Enumeration member records | 850 |
| Instance blocks | 257 |
| Records | 12,289 |
| Interpreted values | 14,055 |
| Opaque values | 33,528 |
| Name references, bound / faulted | 7,115 / 0 |

Section orders: 52 × `PMAP, PSCH, PSIG, STNS, CHKS`; three insert `STDN` before
`STNS`; one inserts `STFN`. No payload carries an unknown section.

The grammar is confirmed on this sample. The wider framing sample of 62 unique
`PMAP` payloads (PSIN-F15) draws from several top-level archives. The six payloads
it adds beyond `data.rpf` were recovered from that record (`packs.rpf` rows 67, 80
and 145; `anim.rpf` rows 247, 248 and 260) and decoded one at a time through the
archive workflow:

| Resource | Logical size | Sections | Outcome |
| -------- | -----------: | -------- | ------- |
| `packs.rpf` row 67 | 248 | `PMAP PSCH PSIG STNS CHKS` | decoded: 1 type, 1 block, 1 record |
| `packs.rpf` row 80 | 462,852 | `PMAP PSCH PSIG STDN STNS CHKS` | decoded: 224 types, 178 blocks, 10,806 records |
| `packs.rpf` row 145 | 1,292 | `PMAP PSCH PSIG STNS CHKS` | partial: block id `0x100`, 800 bytes against a declared 24-byte record |
| `anim.rpf` row 247 | 309,376 | `PMAP PSCH PSIG STDN STNS CHKS` | decoded: 11 types, 7 blocks, 7 records |
| `anim.rpf` row 248 | 976,116 | `PMAP PSCH PSIG STDN STNS CHKS` | decoded: 17 types, 12 blocks, 9,709 records |
| `anim.rpf` row 260 | 1,852 | `PMAP PSCH PSIG STNS CHKS` | decoded: 3 types, 1 block, 1 record |

So 61 of the 62 decode. The exception is recorded rather than explained away:
in `packs.rpf` row 145 the block whose id is `0x00000100` is 800 bytes while the
type table declares a 24-byte record for that id, and the block's content is
sparse (16 `\x80` bytes, then zeros, then a cluster around offset 400). Whether
the block holds records with a header, another structure's records, or no
records at all is not established (PSIN-M03).

## Reproduction

The payloads were enumerated and dumped from `data.rpf` with a temporary probe
around `lforge_core::access` and `lforge_rage9::psin`, then decoded with
`lforge_rage9::psin::pmap::decode`. The committed form of the same walk is

```text
lforge debug names metadata inventory <ARCHIVE> --exe <EXECUTABLE> --recursive --storage --json
```

which decodes every metadata payload it meets, counts the `PMAP` instance blocks
in its storage report, and collects the type ids, field names and member names
into the identifier inventory. It reported 19,803 recognized documents over 42
archives and 23,075 rows: 19,800 decoded, three partial, none undecodable, with
the four forms counted separately (2,517 `LSCH`, 56 `PMAP`, 1,462 `RBF0` and
15,768 `0DRP`).

## Limits

- One build and one local archive set. The value grammar rests on the 56
  payloads of `data.rpf`, and the six payloads of the wider framing sample were
  decoded afterwards: five agree and one reports a block that does not divide
  into the record size its type declares.
- The field and member counts are those of the documents, not a survey of every
  name a document could carry.
- No field meaning, `PSIG` signature meaning or identifier-byte meaning is
  established.
- A value kept as bytes is not "unknown data in a known field" for every kind;
  it is a field whose extent is known and whose representation was not verified.
