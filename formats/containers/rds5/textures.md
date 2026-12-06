# RDS5 texture candidates

This document covers the decoded bytes of an RDS5 descriptor's virtual range.
It does not name a codec and does not treat a storage class as a pixel format.
Storage classes and the virtual mapping are defined in
[specification.md](specification.md); the byte-level control chain is
RDS5-F35 and the measurements here are RDS5-F38 to RDS5-F44.

Population: 57 local stores and 357,115 descriptors, as in the committed `scan`
summary. A **clean descriptor** here means every block in its virtual range has
storage class `0x00` or `0x20`, so its bytes can be decoded. A **clean simple-2D
descriptor** additionally has kind 2 and array size 1. Counts of the clean
subsets depend on a scratch driver and are not cited. The input set is private
evidence; the tool and the synthetic tests are public.

## Method

A descriptor's range is `[first_page * 0x1000, next first_page * 0x1000)` and
the last descriptor ends at the payload size. Every block whose virtual position
falls in the range is decoded through its storage class, so only classes `0x00`
and `0x20` contribute. The decoded bytes are one stream.

Two checks are used and reported separately:

- **Size check**: the decoded extent equals the reverse-order level model in
  [Level stream model](#level-stream-model) for a level count. If more than one
  count matches, the result is ambiguous and no count is claimed.
- **Mip check**: levels are peeled from the end of the stream while each level's
  start is an observed block start. Consecutive peeled levels are decoded with a
  stated candidate decoder and compared by mean absolute error between
  `box_down(level i)` and `level i+1`. The check passes only when at least two
  levels are peeled and every pair is below 25.0. The stop reason is recorded.

The level count is never guessed. A texture with fewer than two block-aligned
levels is reported as not checked. Levels whose start is not a block boundary
are excluded and do not silently enlarge the check.

## Level stream model

For a level count `k`, level sizes are

```text
size(i) = blocks_x(width >> i) * blocks_y(height >> i) * unit_bytes
slot(i) = max(size(i), 0x100)
total   = align_up(sum(slot(i)), 0x1000)
```

Levels are stored smallest mip first. Each level starts at the end of the
previous slot; the stream is right-aligned in `total` with a zero-length or
positive prelude. The model was checked on the tail of one 512 x 512 format-71
texture, where levels 4, 3 and 2 start at 1,536, 2,048 and 4,096 and the
16 x 16 level starts at 1,280 inside its 256-byte slot (RDS5-F43). The model is
**Probable**, not Confirmed: it explains the observed starts but the 0x100
minimum slot and the prelude rule are not established for every format.

The descriptor `mip` field is not the recovered level count in this model. For
the samples where the check is unambiguous, the recovered count can equal `mip`
or `mip + 1`, and the size model can admit more than one count when the smallest
slots stay inside the same 0x1000 page. The field relation remains **Unknown**
(RDS5-F44).

## Storage-unit fits by format id

A unit is the number of bytes each level needs per element. The table records
**the unit sizes that reproduce the observed allocation extents in this sample**.
It is a fit. It is not a codec name, not a pixel-format identification, and not
independently confirmed for any format id.

The last column states whether any consequence independent of the extent fit was
tested. A mip check is independent of the fit only in the sense that it compares
neighbouring levels; it uses the same unit to size them. Formats 28, 54 and 99
have no such consequence in this iteration.

| Format id | Unit | Bytes | Extent fit | Independent consequence |
|---|---|---|---|---|
| 28 | L4 | 4 per texel | single-level rows fit; multi-level tile-0 rows do not all fit and are excluded | **none**; no independent test was run |
| 65 | L1 | 1 per texel | 119 simple-2D descriptors in the 46-store census, 4 × 4 to 1,024 × 1,024; every first block is class `0x20`; the linear reading is coherent | DXGI 65 (`A8_UNORM`) and the one-byte extent agree; the tile-mode field does not change the reading on the sampled rows |
| 54 | L2 | 2 per texel | sampled rows fit | **none**; no multi-level sample was tested |
| 71 | B8 | 8 per 4 x 4 tile | total fits | BC1 candidate mip check passes on a private sample; BC4 single-channel and nibble candidates rejected |
| 72 | B8 | 8 per 4 x 4 tile | total fits | BC1 candidate mip check passes on a private sample |
| 77 | B16 | 16 per 4 x 4 tile | total fits | single-plane BC4 candidate mip check passes on a few tile-mode 2 and 3 samples |
| 80 | B8 | 8 per 4 x 4 tile | total fits | single-plane BC4 candidate mip check passes on a private sample |
| 83 | B16 | 16 per 4 x 4 tile | total fits | two-plane BC4 candidate mip check passes on a private sample |
| 98 | B16 | 16 per 4 x 4 tile | total fits; degenerate with 1 byte per texel on dimensions divisible by 4 | linear 8-bit rejected at tile mode 3 by the F42 mip comparison |
| 99 | B16 | 16 per 4 x 4 tile | total fits; degenerate with 1 byte per texel on dimensions divisible by 4 | **none**; no equivalent tile-mode-3 linear test was run |

For formats 98 and 99 the total alone cannot separate 16 bytes per 4 x 4 tile
from 1 byte per texel: with dimensions divisible by 4 both give the same level
sizes. The size fit therefore selects neither reading. At format 98 tile mode 3
the separate F42 mip comparison rejects the linear reading; no equivalent test
exists for format 99.

## Mip-check population

Selection rule: for each `(format id, tile mode)` pair, up to 40 clean simple-2D
descriptors with a decoded extent at most 1 MiB, decoded through the table above.
Candidate decoders: BC1 for formats 71 and 72; single-plane BC4 for formats 77
and 80; two-plane BC4 for format 83.

Passing checks were observed for every class in this measured coverage:

| Format id | Tile modes tested | Block candidate |
|---|---|---|
| 71 | 1, 2, 3 | 8 bytes |
| 72 | 1, 2, 3 | 8 bytes |
| 77 | 2, 3 | 16 bytes |
| 80 | 1, 2, 3 | 8 bytes |
| 83 | 2, 3 | 16 bytes |

The exact counts and the selection driver are scratch-only and are not
committed, so they are not cited. The per-class rate is not uniform across tile
modes and formats. A mixed rate means the candidate decoder is incomplete for
that class, not that the texture has no mip relation. Rejected pairs stay
rejected.

The claim is private-evidence supported and is not reproducible from this
repository alone.

The check covers only levels that are whole storage blocks. The mip tail below
those levels is not part of the pass count.

## Rejected candidates

| Candidate | Format / sample | Observation | Status |
|---|---|---|---|
| BC4, single channel | 71 | A scratch comparison of local spatial differences gave a larger error than the BC1 candidate; the exact scratch values are not committed | Rejected (scratch measurement, private evidence) |
| Nibbles, 4 bits per texel | 71 | The same scratch comparison gave an error at the random level; the exact scratch values are not committed | Rejected (scratch measurement) |
| BC1, BC3 and linear 8-bit | 98, tile 3 | A scratch mip comparison stayed far above the 25.0 threshold; the exact scratch values are not committed | Rejected (scratch measurement) |
| 16 bytes per 4 x 4 tile identifies a codec | all | A block size is not a mode format; BC1, BC4, BC5-class and BC7-class candidates share byte ratios | Rejected as a claim |

Linear 1 byte per texel is **rejected for format 98 at tile mode 3** by the
mip comparison in RDS5-F42, and is **untested in every other class**. The
separate block-first-byte argument is withdrawn (RDS5-F41): it did not
discriminate the two layouts.

## Image-consistency observations

The following readings decode the sampled `data/ttdb/graphics/ttdb_graphics.ttpf`
store into coherent images. The store holds 912 descriptors; the decoded ranges
sampled here use storage class `0x20`. The observation is a consistency check on
the decoded bytes; it does not identify a codec from engine evidence.

| Format id | Descriptors | Reading | Observation |
|---|---:|---|---|
| 28 | 765 | linear RGBA8, four bytes per texel, row-major | the first `width * height * 4` bytes form one level; terrain, water and foliage surfaces decode to coherent images. Byte order R, G, B, A gives warm ground and blue-green water; reversed byte order does not. The remaining bytes in the page are not part of the first level. |
| 65 | 119 | linear A8_UNORM, one byte per texel, row-major | every sampled descriptor is simple 2D and starts with a class-`0x20` block. A 1,024 × 1,024 interiors level and a 1,024 × 512 terrain level decode to coherent single-channel detail; the 4 KiB element reorder fragments both, so the sampled rows are **linear** even when the tile-mode field is 2. The reading is one byte per texel from the extent and matches DXGI format 65. |
| 71, 72 | 46, 10 | BC1, 8-byte 4 x 4 blocks, row-major | a 256 × 256 format-72 descriptor decodes a coherent rock surface; a 1024 × 1024 format-71 descriptor decodes a normal-map-like surface. The F40 mip check already supports a BC1 row-major candidate. |
| 80 | 41 | BC4, 8-byte 4 x 4 blocks, row-major | single-channel detail masks decode to coherent images. |
| 83 | 4 | two-plane BC4, 16-byte 4 x 4 blocks, row-major | the sampled descriptors are kind 10 arrays, not simple 2D images; no image was validated. |
| 54 | 1 | two bytes per texel | neither RGB565 nor RGBA4444 produced a coherent image in the single sampled descriptor, which is kind 6. R16_FLOAT is a candidate reading with no simple-2D sample. Unsupported/candidate. |
| 77 | 2 | 16 bytes per 4 x 4 block | one of the two descriptors is a simple 2D 32 x 64 texture; decoding it as BC3 gives a white glyph on a transparent alpha background. The other is not simple 2D. Probable, not Confirmed. |
| 98, 99 | 23, 8 | 16 bytes per 4 x 4 block | format 99 decodes 8/8 decodable descriptors; at the time of measurement format 98 decoded 12/23, with 11 blocked by the storage classes that were then undecoded or by a non-2D kind. The single `data/ttdb/ui/platform.ttpf` format-98 descriptor decodes to a UI strip. Probable, not Confirmed. |

The sampled UI and map stores use storage classes `0x04`, `0x0c`, `0x1C` and
others. The lane framing of all six BCPack classes is confirmed on native bodies
(RDS5-F59), but no class is reconstructed: the third-party rules and tables are
not independently established and the product refuses them (RDS5-F57, RDS5-F58,
RDS5-F60). A descriptor that uses any BCPack class is reported as unsupported
before any pixel interpretation. Format coverage in a store is therefore not the
same as decode coverage.

These readings were checked by decoding sampled stores with an application-side decoder used as a measurement tool. They are observations about the format, not a claim about engine behavior.
They remain **Probable**, not Confirmed: one store, no engine code traced, and
a coherent image does not by itself prove the codec identity. They are not
registered as a numbered finding; the counts and the image checks are the
evidence.

Reading level 0 at the right-aligned offset (`total - size(0)`) makes short
format-28 rows with a page prelude decode as coherent UI elements. Reading at
offset 0 decodes the prelude instead. This supports the right-aligned level
model on the sampled rows; it does not establish the level count or the
descriptor `mip` field.

## Control sample

The **control sample** is the single-descriptor file
`data/ttdb/ui/platform.ttpf` (RDS5-F38). Its byte chain was reproduced with the
committed tools and with a separate scratch parser:

| Component | Measured | Confidence |
|---|---|---|
| Descriptor | 1,024 x 512, mip 0, flags 1, format 98, kind 2, tile 0, page 1 | Confirmed (private-evidence supported) |
| Stored blocks | one block, class `0x20`, stored span 218,624, padding 213, stream 218,411 | Confirmed (private-evidence supported) |
| Decompression | zlib to end-of-stream, 524,288 bytes, consumed 218,411 | Confirmed (private-evidence supported) |
| Virtual range | 0x1000 to 0x81000, 524,288 bytes; end record equals payload size | Confirmed (private-evidence supported) |
| Size check | one level of 524,288 bytes; unit B16 and unit L1 are degenerate | Fit only; no unit selected |
| Pixel interpretation | 16 bytes per 4 x 4 tile or 1 byte per texel; neither selected | Unknown |
| Element ordering | order of the elements inside a 16-byte block | Unknown |
| Mip selection | one level; the mip check is not applicable and tile mode 0 is not covered | Not established |
| Output dimensions | descriptor 1,024 x 512; decoded 524,288 = width x height | Probable (private-evidence supported); arrangement unknown |

The block-first-byte statistics that the committed tool prints are descriptive.
They do not discriminate a linear layout from a blocked layout: the stride-16
sample and the all-byte baseline are not independent, and a low-bit histogram
cannot show a mode field. No layout is selected for this sample.

## Eight components of a validated image

| Component | Status | Basis |
|---|---|---|
| Descriptor interpretation | Established | RDS5-F31, RDS5-F35, RDS5-F38 |
| Stored block selection | Established | RDS5-F33, RDS5-F38 |
| Decompression | Established | RDS5-F24, RDS5-F38 |
| Virtual reconstruction | Established | RDS5-F28, RDS5-F38 |
| Pixel-format interpretation | Fit only; codec unidentified; candidate layouts pass mip checks for 71, 72, 77, 80 and 83; linear rejected for 98 at tile 3 | RDS5-F39, RDS5-F40, RDS5-F42 |
| Element ordering | Unknown; BC1 row-major candidates exist for 71 and 72 | RDS5-F40 |
| Mip selection | Not established for the control sample; level-count recovery unresolved | RDS5-F44 |
| Output dimensions and arrangement | Dimensions probable; arrangement unknown | RDS5-F38 |

No complete image is claimed: the element ordering and the 16-byte block
encoding remain speculative.

## Limits

- The storage units are extent fits. No unit is individually confirmed, and
  formats 28, 54 and 99 have no consequence independent of the fit.
- The candidate decoders are standard specifications used as hypotheses. A
  passing mip check supports the element ordering and level layout, not a codec
  identity or a pixel format.
- Linear is rejected for format 98 at tile mode 3 by the F42 mip comparison and
  is untested elsewhere. The block-first-byte argument is withdrawn because it
  did not discriminate the two layouts.
- Format 83 is only tested as two independent 8-byte single-channel planes.
  Other partitionings were not tested.
- Tile mode 0 is not covered by the mip check: its block starts do not coincide
  with level starts in the sampled descriptors, so no level is peeled.
- Only storage classes `0x00` and `0x20` contribute. Descriptors with any other
  class in their range are excluded from every count.
- The 0x100 minimum slot and the prelude rule are Probable and may differ for
  formats not tested here.
- Format 65 is read as one linear byte per texel. The tile-mode field is 0 or 2
  on the sampled rows and does not change that reading; tile modes 1 and 3 were
  not sampled for this format.
