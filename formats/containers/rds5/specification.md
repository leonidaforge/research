# RDS5 specification

All integers are little-endian. Offsets are absolute from the start of the file.
Values marked **Unknown** are observed fields whose meaning is not established.

Finding IDs such as `RDS5-F23` refer to [evidence/rds5/INDEX.md](../../../evidence/rds5/INDEX.md).
Independent verification of the same claims is recorded in
[evidence/rds5-verification/INDEX.md](../../../evidence/rds5-verification/INDEX.md).

The population is 57 stores, 62,217,061,888 bytes, 1,026,947 8-byte records and
1,026,833 block records. Descriptor counts are texture counts and are not block
counts.

## Header

| Offset | Type | Field | Meaning |
|---|---|---|---|
| `0x00` | 4 bytes | magic | ASCII `RDS5` |
| `0x04` | u32 | `record_count` | Number of 8-byte records. At least 3 |
| `0x08` | u32 | `size_low` | Low 32 bits of the virtual payload size |
| `0x0C` | u32 | `size_high` | Bit 0 is bit 32 of the virtual payload size. Bits 1..31 are `0x16000000` in all 57 stores and are **Unknown** |

The virtual payload size is therefore `size_low | ((size_high & 1) << 32)`.
It equals the end record's virtual position in 57 of 57 stores: 39 stores need
only `size_low`, and 18 raise bit 32 (RDS5-F30). On the two zlib-only stores it
also equals `0x1000 +` the sum of inflated block bytes; the general definition is
the end record's virtual position. The largest observed payload
size is 6,556,999,680 bytes, so the field is exercised above 4 GiB even though
no sampled file reaches 4 GiB.

A reader MUST reject a `size_high` word whose bits 1..31 differ from
`0x16000000`. It MUST NOT treat bit 0 as a version bit: in every sampled store
it is the payload-size bit 32.

The fixed header is 0x10 bytes and the record array starts at 0x10. There is no
separate header area between the records and 0x100. A 0x100-byte "header" appears
only when the record array plus its 0x100 padding ends at 0x100 (RDS5-F02).

The record offset field holds 24 bits of 0x100-byte units under the six-bit class
description, so a container cannot address 0x100000000 bytes or more (RDS5-F16).
The four-bit class description would give a 26-bit offset field; the population
does not distinguish the two descriptions (see the record array).

## Record array

`record_count` records of 8 bytes start at `0x10`. All records have the same
layout. The first word is `lo` and the second word is `hi`.

| Bits of `lo` | Field | Meaning |
|---|---|---|
| `0..23` | `offset24` | Absolute position, `value * 0x100` |
| `0..25` | `offset26` | Equivalent 26-bit reading of the same field |
| `24..29` | `class_six` | Six-bit class reading |
| `26..29` | `class_four` | Four-bit class reading |
| `24..25` | ambiguous | Zero in every sampled record; under the four-bit description these bits belong to the offset |
| `30..31` | `page_term` | Low two bits of the virtual page position |
| `hi[0:19]` | `counter` | 20-bit virtual counter in 0x4000-byte units |
| `hi[20:31]` | `padding` | 12-bit trailing padding count of the stored span |

The two offset rows are alternative readings of the same low bits. They give the
same value while bits 24 and 25 are zero, which holds for every sampled record.

### Class id convention

Unless a sentence says otherwise, a class id in this repository is the six-bit
value of bits 24..29. Under the four-bit reading at bits 26..29 the same class is
that id divided by four. The eight observed classes map as follows:

| Six-bit id (bits 24..29) | Four-bit id (bits 26..29) | Blocks |
|---|---|---:|
| `0x00` | `0x0` | 5 |
| `0x04` | `0x1` | 102,725 |
| `0x0C` | `0x3` | 35 |
| `0x10` | `0x4` | 77 |
| `0x14` | `0x5` | 333 |
| `0x18` | `0x6` | 268 |
| `0x1C` | `0x7` | 5,167 |
| `0x20` | `0x8` | 918,223 |

### Two equivalent class and offset descriptions

Every observed six-bit id is a multiple of 4, and bits 24 and 25 are zero in
every record (RDS5-F23). Two descriptions fit the same bytes:

1. a six-bit class field in bits 24..29 with a 24-bit offset in bits 0..23;
2. a four-bit class field in bits 26..29 with a 26-bit offset in bits 0..25.

The population cannot discriminate the descriptions: every sampled store is
below 4 GiB, so no record needs bit 24 or bit 25 of the offset. The observation
that would discriminate them is a store at or above 4 GiB whose record offsets
set bit 24 or bit 25. Such a store would reject the 24-bit offset reading. No
such store is in the sample.

A record with bit 24 or bit 25 set is accepted. The reader MUST take its class
from bits 26..29 and MUST report the six-bit reading as ambiguous for that
record. It MUST NOT reject the record and MUST NOT silently fold the bits into
the class. The first such record is the first candidate that could discriminate
the two readings (RDS5-F37). It does not by itself decide the question: the
record also has to be consistent with one of the two offset readings.

Record roles:

| Index | Role |
|---|---|
| `0` | Locates the ETPF chunk: `offset` equals the chunk position. `storage_class` is 0 in every sample. `hi` is 0 except for two samples that carry `0x10000000` and `0x20000000` (meaning **Unknown**) |
| `1 .. C-2` | One data block each. `offset` is the block start and `offset` of the next record is its end |
| `C-1` | End marker. `offset` equals the file size; `counter` and `page_term` encode the final virtual position |

Confirmed properties across 57 stores (RDS5-F03, RDS5-F04, RDS5-F05):

- `offset` is always a multiple of 0x100 and increases strictly with the record index.
- The last record's offset equals the file size in all 57 files.
- Record 0's offset equals `align_up(0x10 + 8 * record_count, 0x100)` in all 57
  files, and equals the ETPF chunk position.
- Blocks are contiguous: block `i` ends where block `i+1` starts. Trailing
  padding inside a block is counted by the `padding` field.
- Two samples place the ETPF chunk exactly at `0x10 + 8 * record_count`, which
  rules out a record-array start at 0x18 (RDS5-F03).

### Virtual position, padding and stored length

For every record (RDS5-F28, RDS5-F29):

```text
virtual  = (hi & 0xFFFFF) * 0x4000 + ((lo >> 30) & 3) * 0x1000
padding  = hi >> 20
length   = (next_offset - offset) - padding
```

The candidate relation `virtual = 0x1000 + (hi & 0xFFFFF) * 0x4000 + page_term *
0x1000` is **rejected**. The constant 0x1000 is not present in the fields. The
first block of `data/ttdb/ui/platform.ttpf` has counter 0 and page term 1 and
starts at virtual `0x1000`; the candidate would place it at `0x2000`, but the
payload size and the block length agree only with `0x1000`.

Validation:

- For 6,357 sampled zlib blocks, `virtual[next] - virtual[this]` equals the
  inflated byte count in 6,357 of 6,357.
- For the five class-`0x00` blocks, `span - padding` equals the same virtual
  difference in 5 of 5.
- The 20-bit `counter` takes 283,007 distinct values from 0 to 400,199. It does
  not wrap in the sample. Its top bit, `hi[19]`, is zero in every block, so the
  sample exercises only 19 counter bits; `hi[16:19]` takes the seven values 0..6.
- The 12-bit `padding` takes all 4,096 values from 0 to 4,095. It is a stored
  count, not a 0x100 alignment remainder: the sampled zlib blocks include padding
  counts well above 0xFF.
- The last `padding` bytes of every sampled stored span are zero: 5,754 blocks
  sampled across all eight classes and 0 non-zero. For zlib the stream ends
  exactly at `span - padding`, so those bytes are padding and not stream data.
- The 6,357 full zlib inflations agree with `consumed = span - padding` in every
  case.

These relations are validated for the zlib and stored classes only. They are
untested for the six undecoded classes, where the same fields can be read but
the payload length is not independently known.

The earlier reading of `hi[16:32]` as one 16-bit value with 19,174 distinct
values is superseded: `hi[16:19]` are counter bits and `hi[20:31]` are the
padding count. No unexplained bits remain in the second word for the validated
classes.

## Storage classes

The class id is the six-bit value of bits 24..29; equivalently, it is the
four-bit value of bits 26..29 multiplied by four. It is not a two-bit selector:
the old mask `(high_byte >> 2) & 3` covered only bits 26 and 27 and could not
separate ids that differ in bits 28 and 29 (RDS5-F24, RDS5-F26).

| Class id | Blocks | State | Evidence |
|---|---:|---|---|
| `0x00` | 5 | Stored bytes | `span - padding` equals the virtual length in 5 of 5; padding is zero |
| `0x04` | 102,725 | Storage class, payload not decoded | No zlib header; content **Unknown** |
| `0x0C` | 35 | Storage class, payload not decoded | No zlib header; content **Unknown** |
| `0x10` | 77 | Storage class, payload not decoded | No zlib header; content **Unknown** |
| `0x14` | 333 | Storage class, payload not decoded | No zlib header; content **Unknown** |
| `0x18` | 268 | Storage class, payload not decoded | No zlib header; content **Unknown** |
| `0x1C` | 5,167 | Storage class, payload not decoded | No zlib header; content **Unknown** |
| `0x20` | 918,223 | Complete zlib stream | First two bytes `78 DA` in 918,223 of 918,223; 6,357 full inflations, 0 failures |

Class `0x20` is validated only as zlib. Inflating the whole stored stream
reaches end-of-stream, the checksum is verified by the zlib decoder, and the
consumed length equals `span - padding`. The inflated sizes are multiples of
0x1000 in every measured case.

Class `0x00` is validated only as stored bytes. The five blocks are 4,096 or
16,384 bytes of content followed by zero padding; `span - padding` equals the
virtual length of each block. A decoder MUST return the first `span - padding`
bytes verbatim and MUST report a stored block whose length differs from the
declared virtual length (RDS5-F25).

The six remaining classes are storage classes distinguished by id. This
document does not name their payload format, does not assert a pixel format for
them, and does not claim that they are compressed. Their payloads are not
decoded in this iteration.

### The block-decompression classes

Six class ids select a platform block-decompression stream: `0x04`, `0x0C`,
`0x10`, `0x14`, `0x18` and `0x1C`. Class `0x04` occurs on BC1 and BC1_SRGB
descriptors and class `0x1C` on BC7 and BC7_SRGB descriptors; the other four are
correlated the same way. Their stored content is smaller than the block extent,
so the class does transform the block bytes; it is not a second name for the BCn
layout. The transform is not zlib, raw DEFLATE, gzip, LZ4 or Brotli on the
sampled blocks.

All six are reconstructed by the application (RDS5-F61). The lane framing is
confirmed on native bodies for all six classes (RDS5-F59). The reconstruction
rules are derived from experiments and isolated comparison. The fixed constants
are authorized magic values under the project BCPack exception (RDS5-F57,
RDS5-F58); they are not independently verified. A bounded static pass over the Scarlett
executable located the RDS5 store constructor at RVA `0xF435F0` and the ETPF
chunk reader around RVA `0x3BDD4E4`; both parse the header, records, descriptors
and keys. The pass did not establish a CPU storage-class decode routine. A reader MUST report a class it does not decode
and MUST NOT guess pixels from the associated BCn format.

#### The class id is four times a family index

On the whole 46-store corpus, every class other than `0x00` and `0x20` occurs
with one format family only. Counts are block records that fall inside a
descriptor's virtual range (RDS5-F47):

| Class id | Family index | Formats | Blocks |
|---|---:|---|---:|
| `0x00` | 0 | 83, 98, 99 | 5 |
| `0x04` | 1 | 71, 72 (BC1) | 100,020 |
| `0x0C` | 3 | 77, 78 (BC3) | 35 |
| `0x10` | 4 | 80 (BC4) | 77 |
| `0x14` | 5 | 83 (two-plane BC4) | 325 |
| `0x18` | 6 | 95, 96 | 268 |
| `0x1C` | 7 | 98, 99 (BC7) | 5,120 |
| `0x20` | 8 | every observed format | 908,603 |

Family index 2 is unobserved. The numbering is consistent with a BCn family
enumeration in which 2 is unused, but no field of the container names the
enumeration, so this reading is **Probable**, not Confirmed. The correlation
constrains any codec identification: a candidate that does not distinguish the
families cannot explain why the class changes with the pixel format.

#### Payload size against the declared extent

For class `0x20` the inflated length equals the block's declared virtual extent.
Four measured controls gave 12,288, 32,768, 131,072 and 262,144 bytes. For every
other non-zero class the stored payload is a *data-dependent* fraction of that
extent and is not aligned to 4, 8 or 16 bytes (RDS5-F47):

| Class id | Blocks sampled | `virtual / payload` min | median | max |
|---|---:|---:|---:|---:|
| `0x04` | 3,000 | 1.118 | 1.505 | 3.028 |
| `0x1C` | 3,000 | 1.010 | 1.105 | 2.052 |

The variation rules out a fixed-size representation such as a nibble or
half-block packing, and the absence of any container magic rules out the
container codecs already rejected. On the sampled blocks the payload is a
byte-granular stream whose length is not derivable from the extent. A reader
MUST NOT assume that the payload is smaller than the extent; the same relation
is not established for the other classes.

#### Sampled payload prefixes

Two signatures are reproducible and are recorded as constraints, not as codec
identities. In 3,000 sampled class-`0x04` blocks the second payload byte is
`0xDE` in every block; the first byte is one of a few small values between `0x1F`
and `0x5F`. In 3,000 sampled class-`0x1C` blocks the first byte is `0x30`, `0x31`
or `0x32` in 2,750 blocks and the second byte is one of the same three values in
2,809 blocks. A candidate decoder MUST explain these leading bytes; a stream that
starts at an arbitrary offset would not produce them.
#### Entropy framing

A published description of this class of entropy codec exists: a sequence of
fragments, each a 2- or 3-byte header followed by coded bytes, carrying a
long-header flag, a state-reset flag, a 4-bit probability-model selector, a 2-bit
symbol-width narrowing and an 8- or 16-bit fragment length, decoded from a 32-bit
state that merges one byte whenever it falls below a fixed lower limit. Its
per-(width, model) probability tables are not published. That description was
used as a hypothesis only. It is not evidence about this container.

Reading the class-`0x04` body of block 6528 of `ttdb_terrain_6_7.ttpf` (343,982
bytes after padding) as one sequential fragment chain does not reproduce it
(RDS5-F51):

| Test | Combinations | Outcome |
|---|---:|---|
| Fragment chain, both bit orders, both length readings, headers counted or not, start offsets 0 to 64 | 520 walks | No walk consumes the body; the longest stop after 23 to 42 fragments |
| Deinterleaved lane streams, 2 to 16 lanes, round sizes 1, 8, 16 and 32 | 224 layouts | One exact hit, on one lane of twelve, which matches the rate of chance |

Two measurements contradict reading the body as a fragment chain. A per-fragment
length cannot be constant, yet the second payload byte is `0xDE` in every sampled
class-`0x04` block, and the second byte of class `0x1C` is one of `0x30` to `0x32`
in about 94% of them. Bodies also end without a footer and with uniform length
residues modulo 8, 12 and 16.

The scope of that negative is narrow. It covers one body, start offsets 0 to 64,
the field readings listed above, and lane arrangements of those shapes. It does
not exclude fragment framing in general, another lane arrangement, another state
initialisation or another model mapping. A pass that keeps the stored bytes and
varies initial state, refill timing and per-lane input assignment is not covered
by it, and is the case tested next.

An independent implementation of the published transition rules now reproduces
an external decode of class-`0x04` bodies (RDS5-F52). It runs one clock as two
phases: phase 0 advances the held symbol, feeds at most eight requesting lanes in
lane order and hands symbols to a per-lane vector; phase 1 runs the fragment state
machine for every lane that did not stall. Three implementation defects caused the
earlier divergence: one phase per clock instead of both, a lockstep hold of every
symbol instead of per-lane handoff with a feed in the handoff clock, and a
forward-state segment taken from the highest set bit instead of the symbol's bit
length. After correction it consumes the stored stream exactly and matches the
external decode's per-lane symbols, byte counts and clock count on 24 native
bodies (343,982 bytes and 76,924 clocks on the anchor). A later native check
extended the framing to all six classes: 48 bodies consumed every stored byte,
produced the declared symbol count and ended in a legal state with no reference
decoder involved (RDS5-F59). The transition rules remain an external model.

The leading bytes are not a class prefix. The twelve lanes read the body from
offset 0, so the first bytes are the first fragment headers of lanes 0 to 11,
followed by each lane's length or payload bytes. The constant `0xDE` second byte
is lane 1's first fragment header in the sampled blocks. This corrects the prefix
inference in RDS5-F51.

A reader MUST NOT treat agreement with an external decoder as native proof. The
probability tables come from the published RTL. The lane roles and the block
reconstruction constants are implemented from a public third-party decoder
(MIT OR Apache-2.0). Exact byte agreement with that decoder only shows that two
copies of the same fitted constants agree. It does not establish the constants.

The lane framing is a separate question, and it is verified on native data. The
hypothesized lane counts, symbol widths and one-symbol-per-eight-unpacked-bytes
rule either reproduce each stored body exactly or they do not. On 48 native
bodies, eight for each of the six classes, from three stores and 1,024 to
262,144 target symbols, the independent Python model consumed every stored byte,
produced the declared symbol count on every lane and ended every lane in state
`2^24`, `2^16` or `2^8`. No reference decoder output is involved in that check. It establishes the framing as **Confirmed** for the
sampled bodies. The probability tables remain specification constants, not
independently derived values.

#### Classes `0x0C`, `0x10` and `0x14` reconstruction

BC3, BC4 and BC5 share one prediction model. Twelve lanes emit one symbol per
eight unpacked bytes, so BC4 emits one symbol per block and BC3 and BC5 emit two
(E then O). Lane 0 carries an endpoint-distance code and lane 1 an index
reference; for the two-symbol families each reference byte is the bit
interleaving of that lane's E and O nibbles. The endpoint reference is
`(x + unzigzag(lane 0)) mod 256` and the index reference is the lane-1 value.

A reference of 0 predicts the zero state, a reference at most the block index
predicts block `i - reference` in a 256-slot ring, and a larger reference reads
authorized preset entry `reference - block - 1`.

Endpoints add zigzag residuals modulo their width. Alpha endpoints are 8 bits
and are stored XOR `0x80`, so the zero state is the flat value 128. BC4 and BC5
index residuals come from a 64-entry rank table that maps a six-bit symbol to
two 3-bit position residuals. The positions run along the BC4 line: position 0
is endpoint 0, position 7 is endpoint 1, and the stored codes are 0, 2, 3, 4, 5,
6, 7, 1. BC3 alpha uses the same table and line. BC3 colour endpoints are 5, 6
and 5 bits per channel, and its colour index residuals come from a 256-entry
quadrant table of 2-bit positions in TL, TR, BL, BR order, using stored codes 0,
2, 3, 1.

Lane roles:

| Family | Endpoint lanes | Index lanes |
|---|---|---|
| BC4 | 2 = e0, 3 = e1 | 4 + k = pixels 2k, 2k + 1 |
| BC5 | 2 = red e0/e1, 3 = green e0/e1 | 4-7 red, 8-11 green |
| BC3 | 2 = alpha e0/e1, 7-9 = R, G, B of both colour endpoints | 3-6 alpha, 10-11 colour quadrants |

BC4 stores its single alpha half as endpoints plus sixteen 3-bit codes. BC5
stores two such halves. BC3 stores an alpha half followed by a BC1-layout colour
half: RGB565 endpoints and sixteen 2-bit codes.

#### Class `0x18` BC6H reconstruction

BC6H uses sixteen lanes and two symbols per block. Lane 15 selects the mode
(`E & 31`) and partition (`O & 31`); modes 0 to 13 are defined and modes 10 to
13 require partition 0. Lane 0 and lane 1 provide the endpoint and index
references after bit interleaving. Lanes 2-10 carry endpoint residuals, lanes
11-14 carry index position residuals for the four pixel rows.

Endpoint predictors are four left-aligned 16-bit fields per channel. Modes 0 to
9 add four residuals; modes 10 to 13 derive the third and fourth fields from the
first two. Index predictors are signed, left-aligned four-bit positions. Both
predictors resolve through the same zero, block and preset references. The
stored block uses the fourteen public BC6H layouts: mode and partition fields,
endpoint fields with their mode-dependent widths, and index codes with one
fewer bit at each partition anchor.

The 705 observed native records of the four classes were decoded and matched the
isolated comparison decoder byte for byte in stored order (RDS5-F61). Matching
is a comparison, not an independent SDK oracle. The fixed constants are
authorized magic values and their independent derivation remains open.

#### Class `0x04` BC1 reconstruction

The rule below is implemented. Its fixed constants are authorized magic values
and are not independently verified.

The twelve lanes map to BC1 as follows. Lane 0 is a folded endpoint-distance
code, lane 1 is an index reference (zero in every block observed on this
installation), lanes 2-7 are zigzag residuals for R0 G0 B0 R1 G1 B1 with widths
5, 6, 5, 5, 6 and 5, and lanes 8-11 are 8-bit codebook symbols for the TL, TR,
BL and BR 2 x 2 quadrants. Nominal symbol widths are 8 bits for lanes 0, 1 and
8-11 and the listed widths for lanes 2-7. The entropy model reports
`alphabet_bits` as one less than the nominal width, and each fragment header can
select a smaller alphabet for its own fragment.

For block `i`, let `x` be the lane-1 symbol and `u` the lane-0 symbol. The index
reference is `x`; the endpoint reference is `d = (x + unzigzag(u)) mod 256`,
where `unzigzag` maps 0, 1, 2, 3 to 0, -1, 1, -2. `d = 0` predicts zero endpoint
fields; `d <= i` predicts block `i - d`; `d > i` reads preset window slot
`(i - d) mod 256`. Slot 0 is unreachable (the read requires `d > i` and
`d <= 255`), so the window has 255 entries for virtual blocks -1 to -255. Each
field adds its zigzag residual modulo 32 for R and B and 64 for G and packs as
RGB565 `c0` and `c1`.

The selector layer is a residual layer. Each index lane symbol selects one entry
of a 256-entry codebook, four 2-bit selectors in the order TL, TR, BL, BR of its
2 x 2 quadrant. Each pixel selector is the selector of the same pixel of block
`i - x`, plus the codebook selector modulo 4. The base is zero when `x = 0`;
when `x > i` it is preset index-history slot `(i - x) mod 256`, which has sixteen
row-major selectors. The result is packed with pixel `(px, py)` at bit `2 * (4 * py + px)`.

The three constants are the 255 endpoint-window entries, the 256-entry codebook
and the 256 index-history slots. They are authorized magic values. The payload
cannot identify them: any codebook bijection and any window values yield a
syntactically valid stream. Native next-mip data cannot pin them either. The next
mip gives one mean colour per 2 x 2 quadrant, so selector patterns with the same
mean are indistinguishable. A prior native fit reproduced the reference codebook
on 87 of 256 entries, which is evidence against identifiability, not for the fit.

The earlier fitted tables are disproved: they reach only 2.8 to 9.7 dB against
native next mip levels and differ from the reference tables on most codebook
entries. Comparison agreement with the old decoder measured agreement with that
defective model, not correctness.

Lane 1 is zero in every block observed on this installation, so the block-index
chain and the preset index history are not exercised by the sampled native
bodies. Synthetic tests cover both paths, but their native use remains
**Unknown**.

#### Class `0x1C` BC7 reconstruction

The rule below is implemented. Its fixed constants are authorized magic values
and are not independently verified.

BC7 uses sixteen lanes and two symbols per lane per 16-byte block. Lane 0 and
lane 1 carry the endpoint and index reference codes, lanes 2-10 the endpoint
residuals, lanes 11-14 the two index sets and lane 15 the control code. The
control code is `(O & 15) << 5 | (E & 31)`, where E and O are the lane's two
symbols; the reference table marks 285 of the 512 codes valid.

The index reference is `x = interleave(lane1 E, lane1 O)`; the endpoint
reference is `(x + unzigzag(interleave(lane0 E, lane0 O))) mod 256`. A reference
0 is the zero state, a reference at most the block index is block
`i - reference`, and a larger reference is dictionary entry
`reference - block - 1` (255 entries).

The control selects the mode, partition, rotation and index selection. Endpoint
fields use the mode's precision; modes 0, 1, 3, 6 and 7 carry p-bits, mode 1
shares one p-bit per subset, and a rotation swaps alpha's precision and channel
order with the rotated channel. Index residuals are added to the referenced
block's index set modulo `2^index_bits`, with anchor pixels one bit narrower.
Modes 4 and 5 carry a second index set. The resulting state is packed into the
BC7 block in the order the format defines.

The 285 control codes and 255 dictionary entries are authorized magic values.
The tables were fitted externally; their independent derivation is not
established. The application reconstructs the class, and byte agreement with
the comparison decoder covers three native chunks of 16,384 blocks each across
all eight modes.

The analyzed executable is the Xbox Series build of the game. It imports
`d3d12_xs.dll`, `xg_xs.dll`, `XCRDAPI.dll` and `xapu.dll`, its build metadata
records GRDK/GXDK April 2025 Update 2, and its CodeView path records the
`Gaming.Xbox.Scarlett.x64` target. It imports `DStorageGetFactory`,
`XGCreateTextureComputer` and `XGSuggestSwizzleMode` and contains no `BCPack` or
`XBTC` string. A bounded search of exact candidate encodings (packed 2-bit
codes, expanded code bytes, 32-bit and 64-bit index words, packed endpoint
fields and history lines) found no table; the only 4-byte packed hit did not
continue. The imported platform modules are not installed beside the game. The
local GDKX documentation places BCPack decoding in the Memory Decompression Unit
and documents `XBTCDecompressStream` and `XBTCDecompressTexture` as Xbox One and
Xbox Series APIs; no implementation is installed on this host. These are bounded
negative results, not proof of absence from hardware or firmware. Imports and
build metadata show that the installation is a console build that routes texture
creation through the platform interfaces; they do not show that the class
payloads are decoded by the decompression unit, which remains an inference from
the class-to-family mapping and the documentation. The preset window, quadrant
codebook, index history, BC7 control table and BC7 dictionary are not
established for this installation (RDS5-F57, RDS5-F58, RDS5-F59).

#### Level partition inside a descriptor

A BC1 descriptor's stream area is one block or several blocks, and the split is
deterministic for the sampled descriptors (RDS5-F53). Levels smaller than 16 KiB
are packed into one tail block stored first, that tail is aligned up to 4 KiB,
and every larger level is its own block, stored smallest first. Descriptor 2402 of
`ttdb_terrain_6_7.ttpf` (1024 x 1024, seven levels) is the worked case:

| Offset from descriptor base | Extent | Contents | Class |
|---:|---:|---|---|
| 0 | 12,288 | levels 3 to 6 packed (10,880 bytes) and aligned | `0x04` |
| 12,288 | 32,768 | level 2 | `0x04` |
| 45,056 | 131,072 | level 1 | `0x04` |
| 176,128 | 524,288 | level 0 | `0x04` |

The four extents sum to 700,416 bytes, which is
`align_up(sum(max(level_size, 0x100)), 0x1000)` over the seven levels. The same
rule reproduced the block extents of 302 of 400 sampled BC1 descriptors. The
remaining 98 deviate, and every one of them is a small texture (the largest is
128 x 256); their partition is **Unknown** and is not predicted by this rule.

#### Block order inside a level

A decoded level is not in raster order. The blocks follow the tiled placement of
the platform, so reading a level as consecutive 4 x 4 blocks produces an
unrelated image (RDS5-F54). Two controls establish this without involving any
block-decompression decoder:

- A class-`0x20` level of the same descriptor family, inflated by zlib and read
  as raster BC1, renders as unstructured noise.
- The same bytes, reordered by the sampled descriptor's tile mode, render a
  legible glyph atlas.

The control proves the block permutation, because the zlib bytes are correct by
construction, and it proves that the shared 1024 x 1024 BC1 reader is correct. It
does not prove anything about class `0x04` content beyond the ordering rule. A
reader that displays a class-`0x04` level MUST apply the descriptor's tile mode
before interpreting blocks.

#### Class to block unit

For single-level blocks the declared virtual extent fits one block unit per
family (RDS5-F49):

| Class | Blocks at 8 bytes per tile (BC1/BC4 unit) | Blocks at 16 bytes per tile (BC3/BC5/BC6H/BC7 unit) |
|---|---:|---:|
| `0x04` | 33,293 | 6 |
| `0x0C` | 0 | 17 |
| `0x10` | 40 | 0 |
| `0x14` | 0 | 184 |
| `0x18` | 0 | 98 |
| `0x1C` | 0 | 1,857 |

Blocks that are partial levels or cover several levels are excluded from these
counts. The class therefore selects a block layout, not a pixel interpretation
of its own.

#### Mixed classes inside one descriptor

24,525 descriptors use more than one storage class, and in every measured case
the per-block virtual extents sum exactly to the descriptor's declared extent
(RDS5-F49). For example `ttdb_graphics.ttpf` descriptor 425 is format 71 with
`0x20:8192 0x04:16384` across 24,576 declared bytes. Because the zlib blocks in
the same descriptor inflate to their extents, the layout proves that the declared
extent of a block is its decompressed size for every class, including the
undecoded ones.

#### Native boundary

The constructor disassembly shows metadata work only: it allocates
`8 * record_count` bytes, reads `align_up(8 * record_count + 0x101F, 0x1000)`
bytes, compares the first dword with `RDS5`, takes the payload size from `+0x08`
with a 40-bit mask, and copies the 0x10-byte store header and the 0x10-byte ETPF
header. No branch in it reads a record's class field. The executable holds
exactly one parser for each magic: two `ETPF` comparisons and one `RDS5`
comparison (RDS5-F48).

The sampled executable imports `DStorageGetFactory` from `XCRDAPI.dll` through a
single import thunk with one caller at RVA `0x1D8E4F0`, and
`XGCreateTextureComputer` from `xg_xs.dll` with four callers (RVA `0x344235`,
`0x979C75`, `0x16F7141`, `0x5121A5E`). No rip-relative reference to either thunk
exists outside the thunks themselves. The title therefore has a storage and a GPU
texture path, but this pass did not trace a request structure from a block record
into it.

#### Identification

The class value is four times a small index: `1, 3, 4, 5, 6, 7` for the six
compressed classes and `8` for zlib. The observed families and block units match
the platform's hardware block-decompression mode enumeration in that order —
BC1, BC2, BC3, BC4, BC5, BC6H, BC7 — with index 2 (BC2) unobserved. The payload
is therefore a platform block-decompression stream, not a codec the container
defines. Two native supports: the family membership and block units above, and
the lack of any CPU path found to read a class field.

The naming above is an identification from the platform interface, not a field of
the container. The lane framing is confirmed for all six classes (RDS5-F59). All
six are reconstructed by the application using authorized constants; the rules
are recorded above. Independent verification of the constants remains open
(RDS5-F61).
### The former 82-block anomaly

The previous text treated 82 blocks that carried the old selector value 0 without
a zlib header as an unexplained exception. With the class field extended to bits
26..29, those 82 blocks split into 77 class-`0x10` blocks and 5 class-`0x00`
blocks (RDS5-F27). The five class-`0x00` blocks are the stored blocks above and
satisfy the length identity. There is no anomaly class: the exception was an
artefact of the mask, which dropped bits 28 and 29.

### Observed format correlation

Some descriptors whose first block is not class `0x20` correlate with a format
id. The counts are over the 357,115 descriptors whose locator page is a block
start (RDS5-F34):

| Format id | First block `0x20` | First block another class |
|---|---:|---|
| 71 | 144,082 | `0x04` 30,592 |
| 72 | 81,748 | `0x04` 429 |
| 80 | 4,619 | `0x10` 37 |
| 83 | 6,882 | `0x14` 22 |
| 95 | 995 | `0x18` 5 |
| 96 | 18 | `0x18` 7 |
| 98 | 51,609 | `0x1C` 1,002; `0x00` 1 |
| 99 | 24,873 | `0x1C` 350; `0x00` 3 |
| 77 | 3,044 | `0x0C` 1 |

All 1,774 format-28 descriptors start with class `0x20`. This is a correlation
between a descriptor field and the first block's class. It is not a decode and
does not establish what the six undecoded classes contain.

## ETPF chunk

| Offset | Type | Field | Meaning |
|---|---|---|---|
| `+0x00` | 4 bytes | magic | ASCII `ETPF` |
| `+0x04` | u32 | `type` | `0x27A` in all 57 stores. A reader MUST reject a different value |
| `+0x08` | u32 | `descriptor_count` | Number of 16-byte descriptors and of 8-byte keys |
| `+0x0C` | u32 | `field_m` | Multiple of 16. Adds to the length of the region after the key table |
| `+0x10` | `N * 16` | descriptors | One 16-byte descriptor per texture |
| `+0x10 + 16N` | `N * 8` | keys | One 8-byte key per descriptor |
| `+0x10 + 24N` | `8N + M` | opaque | The rest of the nonzero region; content **Unknown** |

The nonzero region ends at `chunk_pos + 0x10 + 0x20*N + M` (RDS5-F09). The chunk
position is `align_up(0x10 + 8 * record_count, 0x100)` and equals record 0's
offset (RDS5-F03, RDS5-F07).

The first block does not follow immediately. This relation holds in 57 of 57
stores (RDS5-F17):

```text
first_block = pos + align_up(0x10 + 0x20*N + M, 0x1000)
                  + 0x100 * (record0.second_word >> 28)
```

The last term is 0 in 55 stores, `0x100` in one and `0x200` in another. Reading
it as a count of 0x100-byte units is unproven. A reader MUST NOT depend on the
relation. It MAY check it and report a mismatch.

All bytes from the content end to the first block are zero (57/57). Because both
the aligned boundary and the extra term fall inside that zero range, the split
between chunk content, chunk padding and block padding is not observable.

### Descriptor model

Each 16-byte descriptor is two 32-bit words and a 64-bit locator (RDS5-F31):

| Bits | Field | Observed |
|---|---|---|
| `w0[0:13]` | `width - 1` | Width 4 to 4,096; 11 distinct values |
| `w0[14:27]` | `height - 1` | Height 2 to 4,096; 12 distinct values |
| `w0[28:31]` | `mip` | 0 to 9; 10 distinct values |
| `w1[0:2]` | `flags` | 0 to 3 |
| `w1[3:9]` | `format_id` | 20 distinct values, 10 to 99 |
| `w1[10:19]` | `array_minus_one` | 0 to 63; 9 distinct values |
| `w1[20:23]` | `kind` | 2, 4, 6 and 10 |
| `w1[24:27]` | `tile_mode` | 0 to 3 and 9 to 12 |
| `w1[28:31]` | **Unknown** | 0 in 356,982 descriptors, 1 in 133 |
| `locator[0:20]` | first 4 KiB page | 1 to 1,600,782; every value is a block start |
| `locator[21:63]` | **Unknown** | Nonzero in 267,867 descriptors |

The descriptor count is a texture count: 357,115 descriptors across 57 stores,
against 1,026,833 block records. No descriptor had a width or height below 1,
and no field exceeded its declared bit width, so there is no range violation in
the sample.

Observed distributions (RDS5-F31):

| Field | Most frequent values |
|---|---|
| width | 1,024 (115,152); 512 (102,063); 256 (72,226); 128 (44,961) |
| height | 1,024 (108,577); 512 (99,455); 256 (76,333); 128 (47,562) |
| mip | 6 (162,424); 5 (101,648); 0 (52,676); 4 (12,851) |
| format id | 71 (174,674); 72 (82,177); 98 (52,612); 99 (25,226) |
| array size | 1 (356,418); 6 (567); 3 (99); 2 (19) |
| kind | 2 (356,402); 4 (567); 10 (143); 6 (3) |
| tile mode | 2 (195,957); 1 (70,497); 3 (50,811); 0 (39,283) |
| flags | 3 (206,882); 1 (99,947); 0 (50,056); 2 (230) |

Kind 4 occurs only with array value 5 (array size 6) in all 567 cases. Kind 10
takes array values 0, 1, 2, 7, 15, 31, 47 and 63; kind 6 takes 7 and 31. The
array and kind fields are not shown to describe cube or 3D resources.

### Key table

The first `8N` bytes after the descriptor table are `N` little-endian 64-bit
keys. In every store with at least two descriptors (56 of 57; one store has a
single descriptor) the keys are strictly increasing (RDS5-F32). Key values are
not named here and MUST NOT be published.

The remaining `8N + M` bytes of the region are opaque. They do not form a second
sorted key table in the sample.

### Descriptor first-page relation

The low 21 bits of every locator equal the first virtual page of a block. In all
357,115 descriptors the page is a block start, with no counterexample (RDS5-F33).
Descriptor 0's page equals the first block's page in 57 of 57 stores, and the
locator pages increase with descriptor order in every store with at least two
descriptors.

The relation is observational. A reader MAY use it to associate a descriptor
with a block range, and MUST report a descriptor whose page is not a block
start instead of repairing it.

## Block storage

Each block is a byte range `[offset_i, offset_{i+1})`. The `padding` field gives
the number of trailing zero bytes. The stored stream or content is the first
`span - padding` bytes.

Class `0x20`: the stored stream is one complete zlib stream (RDS5-F24). All
918,223 class-`0x20` blocks start `0x78 0xDA`. A sample of 6,357 blocks (up to 150
per store, evenly spaced) was inflated to end-of-stream with the checksum
verified; all 6,357 succeeded, `consumed` equaled `span - padding`, and the
padding bytes were zero.

Class `0x00`: the first `span - padding` bytes are stored content (RDS5-F25).
The five blocks are 4,096 or 16,384 bytes; `span - padding` equals the virtual
length of the block, and the padding is zero.

Classes `0x04`, `0x0C`, `0x10`, `0x14`, `0x18` and `0x1C`: not decoded. Their
first bytes are not `0x78` in any of the 108,605 blocks, and this iteration does
not establish what they contain.

## Texture reconstruction

The byte-level chain is established for one texture, the single descriptor of
`data/ttdb/ui/platform.ttpf` (RDS5-F35). The store is 222,976 bytes.

| Step | Observation |
|---|---|
| Descriptor | `w0 = 0x007FC3FF` gives 1,024 x 512, mip 0. `w1 = 0x00200311` gives flags 1, format id 98, array size 1, kind 2, tile mode 0. Locator page 1 |
| Referenced range | Virtual `0x1000` to `0x81000`; descriptor 0 is the only descriptor |
| Blocks | One block record, class `0x20`, stored span 218,624 bytes |
| Decompression | zlib inflates to 524,288 bytes; consumed 218,411; padding 213 zero bytes |
| Virtual space | The end record's virtual position is `0x81000`, equal to the payload size |
| Dimensions | 1,024 x 512 = 524,288 texels |
| Format interpretation | 524,288 inflated bytes / 524,288 texels = 1 byte per texel, or 16 bytes per 4 x 4 tile |
| Mip boundaries | The inflated size equals exactly one level at 1 byte per texel, so one level is present; the mip field is 0 and no lower mip is in the range |
| Layout | Tile mode 0. The meaning of the tile mode and the element order is **Unknown** |
| Block decode | Attempted under a documented 16-byte 4 x 4 endpoint layout (8-byte colour endpoints and indices, 8-byte alpha endpoints and indices); see below |
| Independent check | No lower mip exists, so the prescribed box-downsample comparison is not applicable |

Established: the descriptor fields, the referenced virtual range, the single
class-`0x20` block, the full zlib stream, the 524,288-byte output, the identity
`inflated = width * height * 1`, and the single-level boundary. The block
boundary coincides with the whole referenced range.

Not established: that format id 98 is the endpoint layout used for the pixel
attempt, the meaning of tile mode 0, the element order inside a tile, and any
pixel format name. Because the tile-mode meaning is unknown, the byte level is
the stopping point for the established reconstruction; the pixel attempt is a
consistency observation, not a reconstruction (RDS5-F36). Under the 8+8 endpoint
layout every colour endpoint is a 16-bit RGB565 value and every alpha endpoint is
an 8-bit value, so no endpoint is out of range by construction. The decoded image
has a smaller mean adjacent-pixel
difference (44.6) than a raw 16-byte-per-tile reading (77.8), 12,719 of 32,768
tiles use the three-colour branch and 13,989 use the six-alpha branch, and the
decoded alpha correlates with luminance at -0.12. Those are consistency
observations only. No game image is stored in this repository; decoded output
stays in scratch.

## Reader requirements

A reader MUST:

- reject a file shorter than 0x10 bytes, a wrong magic, a `size_high` word whose
  bits 1..31 differ from `0x16000000`, and a `record_count` below 3;
- accept a record whose bits 24 or 25 are set, classify it by bits 26..29, and
  report the six-bit reading as ambiguous; it MUST NOT fold those bits into the
  class or silently drop them;
- bound `record_count`, `descriptor_count`, `field_m`, a block index, a
  descriptor index, the block span and the file size before allocating or
  reading a block;
- reject a record array that exceeds the file, an out-of-order record, a record
  offset outside the file, record 0 not pointing at the ETPF chunk, and a last
  record not equal to the file size;
- reject a wrong ETPF magic or type, a `field_m` that is not a multiple of 16, a
  descriptor or key table that overruns the file, content that overruns the
  first block, and a non-zero byte between the content end and the first block;
- reject a `padding` value larger than the stored span, a non-zero padding byte,
  and a zlib stream whose consumed length is not `span - padding`;
- reject a zlib stream that does not reach end-of-stream, and cap decompression
  output;
- dispatch blocks by class id and refuse to guess an undecoded class. It MUST
  report the class id and MUST NOT fall back to another decoder.

A reader MUST NOT load the whole gap between the ETPF content and the first
block into memory. It SHOULD stream a zlib block and inspect only the padding
tail when it needs the decoded size. The reference tool scans the gap in 1 MiB
pieces.

A reader SHOULD NOT enforce the observed first-block relation (RDS5-F17). Its
flag term is not understood. Reporting a mismatch is appropriate; rejecting the
file is not.

A reader SHOULD compare the end record's virtual position with the payload size
and report a mismatch. The relation holds in 57 of 57 sampled stores but is not a
substitute for bounds checks.

A reader MUST NOT use the old two-bit selector `(high_byte >> 2) & 3`. The class
id is four or six bits wide as described above, and the two-bit mask merges
distinct classes.
