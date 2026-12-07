# Drawable research history

Interpretations that were checked against the samples and not adopted. New
observations are recorded in the format document and evidence index, not here.
The current model is in the [format document](../../formats/resources/drawables/README.md).

## Two header fields were expected in one sample only

**Candidate.** The four `f32` at `+0x70` and the list pointer at `+0xB0` were
expected to appear in one sample and not the other, so a parser would treat them
as optional or version-dependent.

**Correction.** Both fields are present in both samples (DRAW-F07, DRAW-F08).
The `+0x70` block in sample A holds the sentinel `9998` four times; sample B
holds three distances and `9998`. The `+0xB0` pointer targets the same five
record shape in both. The genuine optional field found in this pair is the
shader-group `+0x08` pointer, which is nonzero in A and zero in B. A parser MUST
still treat every pointer slot as nullable, but it MUST NOT drop `+0x70` or
`+0xB0` on the assumption that one sample lacks them.

## The packed vertex count was expected to end in 1

**Candidate.** The layout's packed word was read as `vertex_count << 10 | 1`.

**Correction.** The high bits give the vertex count, but the low ten bits are
`0x51` in A geometry 1 and `0x61` in the other nine geometries (DRAW-F13). The
low bits are uninterpreted flags. A parser MUST mask off the high bits for the
count and MUST NOT require `1` in the low bits.

## The material counts were read as one drawable-wide set

**Candidate.** Sample A was reported as six texture parameters, 55 total
parameters, five bound slots, one declared-but-unbound slot and five distinct
keys.

**Correction.** Those values match A shader 0. A shader 1 separately declares
six texture parameters and 54 total, binds four slots, leaves two unbound and
has four distinct keys (DRAW-F18). The union of the two shaders has six distinct
keys. The counts are per shader; the drawable does not have a single declared
and bound count.

## The model AABB was read as one box

**Candidate.** The model `+0x18` pointer target was read as the model minimum
and maximum: the first six `f32` values, with the remaining words uninterpreted.

**Correction.** The target is an array of eight-`f32` records. Record 0 is the
aggregate and records 1..N are the per-geometry AABBs; a one-geometry model
stores only the aggregate. The aggregate equals the union of the per-geometry
records in 2,006 of 2,006 sampled models: 1,337 models with at least two
geometries, plus 669 single-geometry models whose check is trivial. The union of
all models equals the header AABB in 1,932 of 1,990 drawables. The earlier
reading described record 0 of a multi-geometry model and did not identify the
per-geometry records (DRAW-F22).

## The index descriptor `+0x0C` was read as an opaque word

**Candidate.** The `u32` at index descriptor `+0x0C` was reported as
uninterpreted.

**Correction.** Its bits 8..23 equal the index-buffer count B, and its low byte
is zero in all ten samples. The index buffer begins with
`0x80000000 | cluster_count`, count A and count B, and all three agree with the
descriptor (DRAW-F25). The index body is clustered; its ascending `u16` run is
not a flat triangle list (DRAW-F26). The reader MUST mask both the low byte and
the high byte: `(value >> 8) & 0xFFFF` (DRAW-F25).

## The position experiment was read as excluding every linear map

**Candidate.** The lane-span mismatch in A-2 was described as ruling out a
per-axis linear map.

**Correction.** It rules out a **uniform scalar across the two lanes**, not a
per-axis map. A-2's lanes span 288 and 256 units against AABB long axes of
`0.996094` and `0.995606`; a per-axis affine can fit each lane separately and
was not tested. The claim is narrowed to the tested families: `f32`, `f16`, a
uniform scalar and `4.0/2^k` (DRAW-F24).

## The graphics pointer was expected to start with packed descriptors

**Candidate.** The first 16 `u32` words at the graphics pointer were read as
attribute descriptors of the form `format | size << 3 | offset << 7`.

**Correction.** Each vertex-buffer graphics target begins with a 0x80-byte
prefix whose first four bytes are `42 40 00 00`. The attribute offsets, sizes and
format codes are in the layout reached from the vertex buffer's `+0x40` pointer,
as separate 52-entry arrays (DRAW-F12, DRAW-F21). The first 16 words were not
parsed as descriptors and the packed descriptor form was not observed.

## The sRGB tag was read as identifying the diffuse slot

**Candidate.** In the shader family whose materials bind no regular diffuse, the
texture whose resource format is an sRGB variant was read as the diffuse input.
The reasoning was that the engine tags colour data as sRGB and the auxiliary
maps as linear.

**Correction.** Three slots of that family are tagged sRGB: `0x7485DAFB`
(`dirtdiffusetex`, 54 of 93 bindings above 64 pixels), `0x346394EA` (92 of 93)
and `0x7D4F12E2` (92 of 93). All 227 `diffusetex` bindings in the same census
are sRGB, so the tag separates colour data from auxiliary maps, but it does not
select one colour slot among three (DRAW-F31). `dirtdiffusetex` is used as a
preview colour source because its candidate preimage names a diffuse; the other
two slots stay unnamed and unused.