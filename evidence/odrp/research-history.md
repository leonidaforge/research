# 0DRP research history

Corrections to the reading of the resource form, with what displaced each one. The findings they belong to are in [INDEX.md](INDEX.md).

## Another resource form, not another format

The form was first treated as an independent serialization: a header, a table of blocks and a reference scheme of its own. Comparing its schema records with a `PSIN` container's showed the same 32-byte structure record, the same 16-byte field record and the same type-word split, with one substitution — a pointer to the field records where the container stores eight `0xAA` bytes. The `0xAA` and `0xEE` markers in the container stand where a resource stores pointers.

So this is the same self-describing metadata in a different container, and the two forms must be read with one vocabulary. The reading of the type codes therefore comes from the container's width table, with the two exceptions a pointer-sized field forces (`0x42` and `0x65` are 8 bytes here).

## The reference shift

The first reading of a reference was `(offset << 16) | block`. Resolving text references against the string pool showed the offset must be a byte offset, which only works with a 20-bit shift: `(offset << 20) | block`, the low 20 bits holding the block number. With the 16-bit shift every target lands in the wrong place, and a payload large enough to expose it fails loudly on block numbers above 16.

## Arrays that look like the container's and arrays that do not

`0x52` arrays store `{u64 reference, u16 length, u16 capacity, u32 zero}`, exactly as the container form does, which suggested all arrays did. They do not: `0x5C` arrays and `0x75` maps store `{u32 length, u32 capacity, u64 reference}` — the words reversed and widened. Reading a `0x5C` array as the container shape yields a length taken from the reference's low half.

## Block type words that are structure names

A first pass treated every block type word as a type code and reported the mass of blocks it could not classify. Most of them are not codes at all: a block whose type word equals one structure's name holds that structure's records, and its length divides by the structure's record size. With that rule the population's block table is almost entirely accounted for, and 194 distinct type words appear instead of a handful of codes and thousands of failures.

A related correction: a block typed by a field code is a legitimate pool of that type's elements, not an unreadable block. Reading such blocks as pools of scalars removed the array-element failures an early model reported.

## The header word at +0x20

The `u32` at `+0x20` was recorded as a count of roots, and later as a word of unknown meaning, because it does not match the number of roots a reference walk derives — most resources derive one root and store 2. It is neither a count nor unknown: it is the block number of the root, counted from one, and the reference walk reaches exactly that block in 15,768 of 15,768 resources. The mismatch that made it look like a count was against the number of roots, not against the root's block number.

## The census count of 1,286

The earlier census reported 1,286 resources of this form and a later recursive walk reported 15,768. Neither is wrong. The census classified rows from their head in the archives on disk and counted type 11 rows only; the walk enters nested archives and counts every row that carries the tag, which adds 14,482 type 111 rows. The number to quote depends on the population being described, and the difference is document type, not a decoding success.

## Bit sets were described as 1 to 32 bits in four bytes

**Old reading.** The `0x65` bit set was recorded as four bytes per 32 declared bits, with the note that every observed set declares 1 to 32 bits and occupies four bytes, and that a larger count was sized by a rule no observed value exercises.

**Correction.** The population contains bit sets of 205 bits in 28 bytes, and 79,291 PSIN sets are wider than one 64-bit word. The qualifier is the bit count and the code is the lane (`0x63` one byte, `0x64` two, `0x65` four, `0x68` eight); the stored width is the count rounded up to whole lanes. Every stored byte is kept. A reader that kept eight bytes per set lost data on every wide set (PSIN-D17).

## Unresolved field values were counted as one number

**Old reading.** 1,850,868, then 1,571,720 PSIN field values were reported unresolved, and 264,051 0DRP field values were reported with no width at all.

**Correction.** A value whose stored width the population establishes and whose meaning it does not is now reported as `opaque`, with that width and with every byte kept; unresolved is reserved for a value whose width itself is not established, or whose storage is narrower than its type. The PSIN counts are 1,205,785 opaque values over 65 type words and 5,057 unresolved values over 2 (`0x42`, 4,337 and `0x77`, 720); `0DRP` has 264,051 opaque values over 8 type words and 0 unresolved. Opaque is not interpreted: no meaning is claimed and none is counted as read (PSIN-D17).

## Text pools were printable ASCII only

**Old reading.** A `0x10` pool had to be printable ASCII with NUL separators and a final NUL, and 30 pools in `data.rpf` were reported unsupported for failing that.

**Correction.** 29 of those 30 are valid UTF-8 with `\r\n` line endings, so the rule refused text rather than non-text. The rule now requires a final NUL and decodes each part as UTF-8 where it is UTF-8, keeping a non-UTF-8 part as bytes. One 55-byte pool does not end with a NUL and remains the only unsupported block of the population (PSIN-D20).

## The `0x4d` field width was read from the type table

**Old reading.** A `0x4d` field is eight bytes, so an array of `0x4d` elements was read at eight bytes.

**Correction.** A `0x4d` field occupies eight bytes in a record and four in a pool, and composite codes whose low byte is `0x4d` occupy four bytes in every occurrence. The block decides the element stride; the field-table width applies only where the block establishes none (PSIN-D14, PSIN-D17).

## A `0x30` block was the last unsupported structure

**Old reading.** One 64-byte `0x30` block in `data.rpf` had no established element width, and 23 arrays of that element type were not read.

**Correction.** 38,291 `0x30` fields occupy eight bytes and the 578 wider slots are zero past eight, so the width is eight. The block reads; the 23 arrays that remain unread name an element type with no established width of any kind (PSIN-D17).

## The inline-array codes were said to share one encoding

**Old reading.** `0x50`, `0x53` and `0x54` are inline arrays with one encoding: the qualifier is the element descriptor's index, the auxiliary word the element count, and the elements sit at the field's offset.

**Correction.** `0x50` and `0x53` do; `0x54` does not. Every `0x53` field leaves at least four bytes past its elements, and that word repeats the count: in `data.rpf` row 476 every 28-byte `0x53` field is six single-precision floats followed by `06 00 00 00`, and the first element of the one `0x53` array of references binds a record while the array's stored words are read at the field's offset. The one observed `0x54` field leaves eight bytes it cannot account for, and its element records read coherently only when they start eight bytes in, so its element offset is not established and the field keeps its bytes (PSIN-D21).
