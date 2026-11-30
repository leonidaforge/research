# PSIN research history

Interpretations that were once used for PSIN and later corrected. The current model is in the [specification](../../formats/unknown/psin/README.md).

## Bytes at `+0x04` read as a `u16`

**Old assumption.** Bytes `+0x04..+0x05` were an independent `u16`, `00 00` in 17 samples and `00 02` in one. A little-endian reading gave 0 and `0x0200`.

**Correction.** Bytes `+0x04..+0x07` are a big-endian `u32` offset to the first tagged section (PSIN-F02). The old `00 00` and `00 02` values are its high half. The low half is the big-endian `u16` at `+0x06` (PSIN-F03). The sample grew from 18 to 103 payloads, and the offset reaches `0x000ED708`, so the high half can be nonzero in more than one sample.

## One header model for every PSIN payload

**Old assumption.** The header at `+0x04` and `+0x08..+0x0F` had one meaning for every payload, and the first-section offset was 16-byte aligned in all samples.

**Correction.** The outer framing is shared, but the pre-section area has two grammars. `LSCH` payloads hold a 16-byte descriptor table at `+0x08`; `PMAP` payloads begin the area with eight `0x70` bytes and have no descriptor solution. All 695 unique `LSCH` payloads are aligned; 10 of 62 `PMAP` payloads are unaligned. The two families are not separate file formats.

## 103 payloads as the PSIN population

**Old assumption.** The recorded sample of 103 unique payloads was treated as the reachable PSIN population.

**Correction.** The 103 figure is the earlier 18 payloads plus 85 additional payloads. The 85 additions combine the deterministic top-level sample and the depth-1 payloads; duplicates are removed by SHA-256 before the total is taken. The 82 expanded-extraction payloads and the 13 depth-1 payloads are the two source sets, not additional components. The full recount in the current scope is 757 unique payloads: 695 `LSCH` and 62 `PMAP`.

## The pre-section area was undecoded

**Old assumption.** The bytes before the first section were not decoded beyond repeated `0xAA` and `0x70` runs.

**Correction.** The `LSCH` area contains a descriptor table whose count satisfies `0x10 + 16 * C + sum(align16(length_i)) == first_section_offset` with a unique solution in 695 of 695 payloads. The `PMAP` area has a stable eight-byte `0x70` marker but no descriptor solution. The `PMAP` record grammar remains undecoded.

## The `CHKS` section was a length-only observation

**Old assumption.** `CHKS` was recorded as a 20-byte section with a 12-byte body.

**Correction.** The body holds a big-endian total-length word, a big-endian checksum and ASCII `zppp`. The total-length word equals the payload size in 757 of 757 payloads. The checksum is a one-at-a-time hash over signed bytes seeded with `0x3FAC7125`, over the payload with the length and checksum words zeroed; it verifies in 757 of 757 payloads. The seed is unexplained.

## `LSCH` body header-word counts

**Old reading.** The `u32` at body `+0x08` was recorded as 512 in 441 payloads, 768 in 35 payloads, and 1024 in 7 payloads.

**Correction.** The pairing was wrong. The correct counts over the same 483 unique top-level `LSCH` payloads are 768 in 441, 512 in 35, and 1024 in 7. The value set and total are unchanged; only the counts assigned to 512 and 768 were swapped. The correction came from `tools/psin/body_probe.py` and `tools/psin/body-record.json`.

## `PMAP` block bodies described as wholly opaque

**Old reading.** PSIN-F15 recorded that block contents are opaque, with no exception.

**Correction.** The id-1 block is a name block (PSIN-F21): its body ends with a NUL and splits into printable ASCII parts. The opacity limit now covers every other block id. The probe keeps only wholly printable parts, so earlier prose that called the whole block body printable ASCII overstated what `tools/psin/body_probe.py` records.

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

## Six unresolved references and three failed containers in `data.rpf` row 167

**Old reading.** The decoder read `0x54` elements from the field's offset, and row 167 (`0x337EDE3D.zmt`) then reported two arrays whose length exceeded a zero second word, one reference to an offset past its block and six references that bind nowhere. They were recorded as values the population reaches and cannot decode.

**Correction.** They were the decoder's own error. The two element records of structure `0x6491710E` in that field read coherently only when they start eight bytes into it: every reference then binds an aligned record of a block the table holds, the two maps state 2 entries against second words 3 and 9, and the float fields hold -1.0 and 360.0. With `0x54` reported unread, the population has no failed container from a length or an offset and the only unresolved references are two words of an `0x53` array in row 189 (`0x39FBA401.zmt`) that encode no block.

## The second word of a `0x75` map was said to be at least the entry count

**Old reading.** The second word is larger than the entry count in the four maps examined (16 against 114, 2 against 24, 64 against 509, 4 against 43), and two properties were stated: it is never smaller than the entry count, and it is not a capacity in the array form's sense.

**Correction.** Over the population it is smaller: 7,242 of the 50,958 `0x75` maps state 2 entries against a second word of 1, and 2,534 state 2 against 2. No bound of any kind is established, and the word is never compared with the length. The first property is withdrawn; the second stands (PSIN-D22).

## The vehicle layout document's maps were said to be `0x73`

**Old reading.** The 1,026 maps of `data/ai/vehiclelayoutsets` are `0x73`, the one map with its length in the second word, and all of them store 32 slots with 1 to 6 used entries, the entry block advancing by the first word times the entry stride.

**Correction.** Those 1,026 maps are `0x75`. The 8,253 `0x73` maps of the population are elsewhere, and in every non-empty one of them the first word is 32 whatever the entry count, so it is not a capacity and nothing observed says the entries are laid out by it. The word's meaning is not established, it is kept as stored and never compared with the length (PSIN-D18).

## `PSCH` values were recorded as undecoded

**Old reading.** The `PSCH` bodies tiled into a count, id/offset pairs and values, and the values themselves were opaque: no fixed record width 1 to 64 divided all of them, and their common divisors were only 1, 2 and 4, so a fixed-width record table was rejected and the internals were left Unknown.

**Correction.** The values are self-describing. Each begins with one word whose high byte is the kind, whose middle byte is a subtype and whose low half is a record count; a structure value then holds a record size, 12-byte field records and a trailer, and an enumeration value holds 16-byte member records. Instance blocks are records of the declared size, and four field representations are established. The 56 `PMAP` payloads of `data.rpf` decode completely (PSIN-M01 to M05), and the six payloads that the wider 62-payload framing sample adds were decoded afterwards: five agree and one reports a block that does not divide into its declared record size. The rejected fixed-width reading and the stream negatives still stand: neither is the encoding the grammar uses.

## The `STFN` leading word was recorded as an entry count

**Old reading.** The `STFN` body was specified as a big-endian `u32` count followed by that many 16-byte identifiers, because its body divides as `u32 + n * 16` and the section carries no other header.

**Correction.** The word is not the count. The one payload that carries the section (`data.rpf`, the `PMAP` document with the `STFN` section) stores `0x83060001`, or 2,198,175,777, against 58 identifiers, while the body still tiles exactly as `u32 + 58 * 16`. A decoder that compared the two and reported a mismatch called a valid body invalid; a real-resource run over the 56 `PMAP` payloads found it. The word is now kept as stored and no meaning is claimed (PSIN-M07).