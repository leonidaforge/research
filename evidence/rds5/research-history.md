# RDS5 research history

## 2026-11-25: transfer from `research/textures-rds5`

The RDS5 container material was transferred from `research/textures-rds5` at branch
tip `5a54ae8`. The source branch was read with `git show` and was not rebased,
checked out or integrated. Each item below was classified before transfer.

| Source item | Subject | Classification | Current location |
|---|---|---|---|
| RDS5-F01 | Magic | Already on main as RDS5V-F02 | RDS5-F01 |
| RDS5-F02 | Fixed header | Already on main as RDS5V-F02 | RDS5-F02 |
| RDS5-F03 | Record array start and alignment; the two exact `0x10 + 8*C` samples | Confirmed-unintegrated detail; the aligned relation is already RDS5V-F02 | RDS5-F03 |
| RDS5-F04 | Record decode formula | Confirmed-unintegrated | RDS5-F04 |
| RDS5-F05 | Record roles and contiguity | Already on main as RDS5V-F02 and RDS5V-F03 | RDS5-F05 |
| RDS5-F06 | Version values and split | Already on main as RDS5V-F04 | RDS5-F06 |
| RDS5-F07 | ETPF chunk position and header fields | Positions already on main as RDS5V-F02 and RDS5V-F03; the field table is confirmed-unintegrated | RDS5-F07 |
| RDS5-F08 | ETPF entry table | Already on main as RDS5V-F03 | RDS5-F08 |
| RDS5-F09 | ETPF content end and region length | Already on main as RDS5V-F03; region length stays Probable | RDS5-F09 |
| RDS5-F10 | zlib first bytes and inflation | Already on main as RDS5V-F07 and RDS5V-F09 | RDS5-F10 |
| RDS5-F11 | Storage selector and negative codec results | Supported-with-limitations; the source omitted selector 2 and is superseded by the corrected table | RDS5-F11 |
| RDS5-F12 | Block-record counter and `uncompressed_total` | Supported-with-limitations; the counter is confirmed on two complete samples only | RDS5-F12 |
| RDS5-F13 | Upper 16 bits of the second word | Already on main as RDS5V-F11 | RDS5-F13 |
| RDS5-F14 | ETPF entry page counter | Supported-with-limitations; direct size correspondence on one sample | RDS5-F14 |
| RDS5-F15 | ETPF entry value sets | Already on main as RDS5V-F14 | RDS5-F15 |
| RDS5-F16 | 24-bit offset limit | Confirmed-unintegrated | RDS5-F16 |
| RDS5-F17 | First-block relation | Supported-with-limitations; relation confirmed, flag meaning Unknown | RDS5-F17 |
| RDS5-F18 | 82 selector-0 exceptions | Already on main as RDS5V-F09 | RDS5-F18 |
| RDS5-F19 | ETPF entry `+0x00` low-16 pattern | Already on main as RDS5V-F14 | RDS5-F19 |
| `tools/rds5/rds5.py` | Structural parser | Confirmed-unintegrated | [tools/rds5/rds5.py](../../tools/rds5/rds5.py) |
| `tools/rds5/test_rds5.py` | Synthetic parser tests, 33 cases | Confirmed-unintegrated; the suite passes under Python 3.15.0 | [tools/rds5/test_rds5.py](../../tools/rds5/test_rds5.py) |
| `tools/rds5/README.md` | Tool usage | Confirmed-unintegrated | [tools/rds5/README.md](../../tools/rds5/README.md) |
| `formats/containers/rds5/README.md` | Container overview | Confirmed-unintegrated | [formats/containers/rds5/README.md](../../formats/containers/rds5/README.md) |
| `formats/containers/rds5/specification.md` | Container specification | Confirmed-unintegrated | [formats/containers/rds5/specification.md](../../formats/containers/rds5/specification.md) |
| Per-file sample inventory | 57 paths, sizes and counts | Not transferred: a path list, and the aggregate counts are already on main | RDS5V-F01, RDS5V-F06 |
| LZ4 negative decoding | Non-zlib block test | Unsupported: independent verification could not reproduce it because no LZ4 module was available | Not carried |
| 0x100-byte header model | Small-file header impression | Superseded before transfer by the 0x10-byte header and record array | RDS5-F01, RDS5-F02 |

`RDS5-F01` to `RDS5-F19` keep the source order. The local application checks are
`RDS5-F20` to `RDS5-F22`.

## Disproved readings

Interpretations that were tested and failed. They are kept so the same reading is
not retried without new evidence. Each was disproved by the source branch's
measurements, which the verification on `main` re-read.

| Reading | Why it fails |
| --- | --- |
| The header is `0x100` bytes in every file | True only when the record array plus padding fits in `0x100` bytes. One sample places its ETPF chunk at `0x3100`, another at `0x24F00` |
| The record array starts at `0x18` | Two samples place ETPF exactly at `0x10 + 8*C`; a `0x18` start would overlap the chunk by 8 bytes |
| The record offset field is 16 bits | Files above 16 MiB need the offset's high bits; reading the low 16 bits alone gives positions far below the file size in every large sample |
| The high 16 bits of the ETPF entry `+0x08` are an uncompressed size | They do not track the page-counter differences or the block sizes |
| Block records' `hi[16:32]` is `crc32` or `adler32` of the stored or unpacked block | Checked on 5 blocks; no match |
| Non-zlib blocks are stored uncompressed | Their stored range is smaller than the uncompressed size derived from the counter |
| The first block follows the ETPF content at the next `0x100` boundary | The first block sits at a `0x1000` boundary measured from the chunk start in 55 samples, and two carry an extra `0x100` or `0x200` |
| Block storage is a two-bit selector `(high_byte >> 2) & 3` | The mask covers bits 26..27 only. Class ids also use bits 28..29; the eight observed ids are `0x00`, `0x04`, `0x0C`, `0x10`, `0x14`, `0x18`, `0x1C` and `0x20` |
| The 82 selector-0 blocks without a zlib header are an unexplained storage form | They are 77 class-`0x10` and 5 class-`0x00` blocks. The five class-`0x00` blocks satisfy the stored length identity |
| `virtual = 0x1000 + counter*0x4000 + page_term*0x1000` | The `+0x1000` constant is not present. In the platform sample the first block has counter 0 and page term 1 and starts at `0x1000`, not `0x2000` |
| The word at `+0x0C` is a version | Bit 0 equals bit 32 of the virtual payload size in 57 of 57 stores. The upper bits are constant at `0x16000000`, but their meaning is unknown |
| Block records' `hi[16:32]` is one unknown 16-bit hash | Bits 16..19 are counter bits and bits 20..31 are the padding count, which explains the observed value set |
| A record with bit 24 or bit 25 set is out of the documented model | Under the four-bit description those bits belong to the offset. The record is accepted, its class is taken from bits 26..29, and the six-bit reading is reported as ambiguous. The first such record is the discrimination candidate RDS5-F37 |

## 2026-11-25: selector 2 added

The source text named selectors 1 and 3 as the unidentified codec and omitted selector
2, although its own low-nibble table listed the `0x8` group. The corrected selector
table now names value 0 as zlib with 82 exceptions, and values 1, 2 and 3 as
unidentified. Selector 2 covers 268 blocks, all with `high_byte` `0x18`. This is a
documentation gap, not a contradiction of the counts.

## 2026-11-25: confidence reduced where the sample is narrow

Three claims were narrowed during transfer:

- the block-record second-word counter is confirmed on two complete samples and
  **Probable** elsewhere;
- the ETPF entry page counter is confirmed on one five-entry sample and **Probable**
  generally;
- the ETPF region length stays **Probable** because a longer region followed by zero
  padding cannot be excluded.

The first-block relation is confirmed as a relation in 57 of 57 samples. The meaning of
its flag term remains **Unknown**, and a reader MUST NOT enforce the relation.

## 2026-11-25: local application check

Two representative claims were checked with the application CLI and the transferred
parser. The CLI reports `lforge 0.1.0`; its RDS5 parser and inspection path are
unchanged from `leonidaforge/leonida-forge` app commit `92af6e2`, and the local binary
was built from a later commit with no diff in that module or path.

- First-block relation with a nonzero flag term: the 238,897,664-byte vfx sample puts
  ETPF at `0x8E00`, content end at `0x23B70`, the 0x1000-aligned end at `0x23E00`,
  the flag term at `0x200` and the first block at `0x24000`. Both implementations
  agree.
- Entry page counter: the 38,656-byte five-entry sample holds pages
  `1, 0x11, 0x21, 0x31, 0x41`, five zlib blocks decode to 327,680 bytes, and
  `uncompressed_total` is 331,776. Both implementations agree.

No counterexample was found. The vfx application report shows 751,046,656 decoded zlib
bytes against the declared 766,107,648; the difference comes from 193 blocks with
unidentified selectors that are not decoded. That limits the `uncompressed_total`
check on that file but does not contradict the layout relation.

## 2026-11-25: storage classes replace the two-bit selector

The specification treated the block storage form as a two-bit selector
`(high_byte >> 2) & 3`, with value 0 selecting zlib and 82 blocks as an unexplained
exception. That model cannot separate the observed classes: the mask covers bits
26..27 and ignores bits 28 and 29, which are part of the class id.

The current measurement over the same 57 stores reads bits 24..29 of the first
record word and obtains eight ids: `0x20` 918,223; `0x04` 102,725; `0x0C` 35;
`0x10` 77; `0x14` 333; `0x18` 268; `0x1C` 5,167; `0x00` 5. Bits 24 and 25 are
zero in all 1,026,947 records, so a six-bit class field in bits 24..29 with a
24-bit offset and a four-bit class field in bits 26..29 with a 26-bit offset
describe the same bytes. The population cannot discriminate them because no
store reaches 4 GiB. A store at or above 4 GiB would.

The ids quoted in this repository are the six-bit values. Under the four-bit
reading the same class is that id divided by four. The earlier text treated bits
24 and 25 as reserved and rejected them. That is wrong because under the
four-bit description those bits may belong to the offset. A record with either
bit set is now accepted: its class is taken from bits 26..29 and the six-bit
reading is reported as ambiguous. No such record is in the sample. The first one
is the discrimination candidate RDS5-F37.

The 82 former exceptions are 77 class-`0x10` and 5 class-`0x00` blocks. The five
class-`0x00` blocks satisfy `span - padding = virtual length`. The anomaly class
is deleted from the specification.

Class `0x20` remains zlib: all 918,223 class-`0x20` blocks start `0x78 0xDA`, and
6,357 sampled blocks inflate to end-of-stream with the checksum verified and
`consumed = span - padding`. Class `0x00` is stored bytes. The six remaining
classes are storage classes whose payloads are not decoded.

## 2026-11-25: virtual position, padding and the payload size

The candidate relation `virtual = 0x1000 + (hi & 0xFFFFF) * 0x4000 +
page_term * 0x1000` does not fit. The `+0x1000` constant is absent: the platform
sample's first block has counter 0 and page term 1 and starts at `0x1000`, while
the candidate places it at `0x2000`. The validated relation is

```text
virtual = (hi & 0xFFFFF) * 0x4000 + ((lo >> 30) & 3) * 0x1000
padding = hi >> 20
length  = span - padding
```

For 6,357 sampled zlib blocks, `virtual[next] - virtual[this]` equals the inflated
byte count. For the five class-`0x00` blocks, `span - padding` equals the same
difference. The padding field takes all 4,096 values, and the trailing padding
bytes were zero in 5,754 blocks sampled across all eight classes.

The `hi[0:16]` counter reading is extended to 20 bits. Bits 16..19 are counter
bits, not part of an unknown hash. The earlier `hi[16:32]` value set is explained
by the counter and padding fields.

The word at `+0x0C` was called a version. Its bit 0 equals bit 32 of the virtual
payload size in all 57 stores: 39 stores need only `size_low`, and 18 set bit 32.
The end record's virtual position equals the payload size in 57 of 57. The upper
bits stay `0x16000000` and their meaning is unknown. The version reading is
superseded.

## 2026-11-25: descriptor model and the first byte-level texture

The 16-byte ETPF items are descriptors: `w0` holds `width - 1`, `height - 1` and
a mip field; `w1` holds flags, format id, an array field, kind and tile mode; a
64-bit locator's low 21 bits are the first 4 KiB page. Across 357,115 descriptors
the observed field ranges are recorded in RDS5-F31. Descriptor count is a texture
count, not a block count.

The first `8N` bytes after the descriptor table are sorted little-endian 64-bit
keys in all 56 stores with at least two descriptors. The remaining `8N + M` bytes
are opaque. Key values are not published.

Every locator page is a block start in 357,115 of 357,115 descriptors, and
descriptor 0 matches the first block in 57 of 57. This gives an observational
descriptor-to-block-range map.

One byte-level chain is established for the single descriptor of the platform
sample: 1,024 x 512, format id 98, mip 0, kind 2, tile mode 0, one class-`0x20`
block from virtual `0x1000` to `0x81000`, 524,288 inflated bytes, and
`inflated = width * height * 1`. The block encoding, the tile-mode meaning and
the element order are not established. A pixel attempt under a documented 16-byte
4 x 4 endpoint layout is recorded as **Speculative**; no lower mip exists, so the
box-downsample check is not applicable.

## 2026-11-25: iteration 11 texture candidates and corrections

The texture candidate document and `tools/rds5/textures.py` added size fits,
block-aligned mip checks and candidate decoders. Several readings published in
this iteration were then narrowed or withdrawn. They are recorded here rather
than silently dropped.

- **Fitted unit table.** The first version of the unit table marked formats 54,
  71 and 72 as Confirmed and spoke of an "established" unit. That was a fit
  presented as an established identity. The table now records only the unit
  sizes that reproduce the observed allocation extents, no format id is marked
  Confirmed, and each format states whether an independent consequence exists.
  Formats 28, 54 and 99 have none; format 98 has the F42 result below.
- **Block-first-byte layout argument.** The claim that linear 1 byte per texel
  was rejected by block-first-byte statistics is withdrawn (RDS5-F41). The
  comparison of a stride-16 subsample with all bytes has no within-block control,
  and a lowest-set-bit histogram of byte values is tautological under either
  layout. The tool still prints the statistics as description only.
- **Linear-layout scope.** The surviving F42 mip comparison rejects linear 8-bit
  for format 98 at tile mode 3 only. Linear is untested in every other class.
  The earlier text treated linear as rejected globally; that was too broad.
- **Tile-mode coverage.** The earlier text said formats 71, 72, 77, 80 and 83
  were tested at tile modes 1, 2 and 3. The measured coverage is 71 at 1, 2, 3;
  72 at 1, 2, 3; 77 at 2, 3; 80 at 1, 2, 3; 83 at 2, 3. The overstated coverage
  is corrected in the texture document and in RDS5-F40.

The container README's note that 16 bytes per 4 x 4 tile applied to one format
id was also corrected: the fits cover formats 77, 83, 98 and 99. The control
sample's dimensions are recorded as Probable because the arrangement inside a
16-byte block is unknown, and mip selection is not established for its tile
mode 0.

## Entropy framing of the block-decompression classes

The pass that identified the classes as platform block-decompression modes left
the stream layout Unknown. This pass tested the framing published for that stream
against stored bodies. The result is RDS5-F51.

- The framing was taken from the platform patent US11234023B2 and the vendor
  reference RTL, as an attributed external
  comparison. No third-party code or table is used, and the comparison is not
  evidence about the container.
- No fragment chain and no deinterleaved lane layout consumes the sampled body.
  A per-fragment length field is contradicted by a constant second payload byte,
  and the bodies carry neither a footer nor a length alignment.
- This is a negative result about a hypothesis, not a description of the payload.
  The class prefix that does exist stays Unknown. The probability tables of the
  published model are withheld, so even a framing match would not make these
  classes decodable from public descriptions alone.
- The pass reproduced the zlib extent identity on 16,053 class-`0x20` blocks with
  a stock zlib. It is recorded inside RDS5-F51 and is not a new claim about zlib.

## 2026-12-06: BCPack provenance review and withdrawal

A review of the class-`0x04` and `0x1C` implementation found that the shipped BC1
and BC7 constants came from a third-party decoder whose tables were fitted
against a private oracle. That is not independent validation, and the project
rules do not allow importing external data tables. The BC1 and BC7
reconstruction was removed from the product, and the six BCPack classes are
refused again.

The lane framing was checked separately on native data. Forty bodies across the
five classes other than BC1, eight each, consumed every stored byte, produced the
declared symbol count and ended every lane in a legal state. That is RDS5-F59,
and it uses no reference decoder output.

RDS5-F57 and RDS5-F58 keep their comparison facts but no longer claim the
constants are the format's. RDS5-F60 records the removal and the fixture effect.
The reconstruction gate stays open because no independent oracle is available
on this host.
## 2026-12-07: authorized constants, restoration and the four remaining families

The project owner approved a narrow exception for externally derived BCPack
format constants. The application policy and this repository's external-reference
policy now record it. The constants are authorized magic values; independent
derivation and native bit-exact validation remain open.

BC1 and BC7 were restored, and BC3, BC4, BC5 and BC6H were implemented from the
same independently written entropy and prediction machinery. The complete native
sweep of 705 records decoded every record and matched the isolated comparison
decoder in stored order. The preserved BC1 corpus of 72 bodies and the three BC7
chunks match as well. The cafe fixture reports 908 resolved and 0 failed.

RDS5-F60 stays as the historical removal record. RDS5-F61 records the restored
support and the comparison coverage. Matching the comparison decoder is not an
SDK oracle and is not presented as one.