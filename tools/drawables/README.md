# drawable_inspect

Inspects a decoded drawable resource. It walks the header, LOD slots, model and
geometry records, vertex-buffer and index records, and the shader/material
chain. It reports offsets, counts, pointer resolutions, attribute descriptors
and key counts; it does not interpret vertex semantics, format codes, parameter
names or texture keys.

The input is a reconstructed RAGE resource: the system segment followed by the
graphics segment. The system length is required because the page map records
page counts, not byte lengths. Use the
[resource parser](../resources/README.md) to reconstruct a stored row, then pass
the decoded bytes and the system length here. The layout is documented in
[formats/resources/drawables](../../formats/resources/drawables/README.md).

## Requirements

- Python 3.10 or later. Tested with CPython 3.15 on Windows.
- Standard library only: `argparse`, `dataclasses`, `json`, `struct`, `sys`.
- No network access and no game files for the tests.

## Usage

```text
python drawable_inspect.py inspect --file <DECODED> --system-length <BYTES> [--json]
```

- `--file` is the decoded resource, not the stored archive row and not one
  segment on its own.
- `--system-length` is the byte length of the system segment. It must end where
  the graphics segment starts. A reader obtains it structurally, as described
  in the format document; the page map alone does not give it.
- `--json` prints the full report.

Exit code is 0 when the report status is `complete`, 1 when it is `partial` or
`unverified`, and 2 for invalid usage.

## Census

```text
python aabb_census.py --manifest <MANIFEST.jsonl> [--json]
```

The manifest is JSON Lines with `{"id", "file", "system_length"}` per decoded
resource. The tool runs the inspector on every file and aggregates the
per-model AABB union and the header AABB union. It reports the model and
drawable counts, pass/fail counts, and the header-exception causes by null LOD
slot count. It reads only. The manifest and files are local inputs.

## Material census

```text
python material_census.py --manifest <MANIFEST.jsonl> [--json]
```

The manifest format is the same. The tool counts drawables with a material
chain, shaders, declared texture slots, bound and unbound slots, null keys, and
the occurrence of every shader hash and parameter hash. It attempts no store
join and reports no resolved count. It reads only.

## Output

The text report lists the segment sizes, the page-map counts, the header bounds,
the LOD distances, every populated LOD slot with its models and geometries,
each vertex buffer with its declared size, vertex count, attribute count and
graphics offset, the graphics base, and the material counts.

The JSON report has the same values. The main fields are:

| Field            | Content                                                                    |
| ---------------- | -------------------------------------------------------------------------- |
| `status`         | `complete`, `partial` or `unverified`                                      |
| `page_map`       | Offset and the two page counts, when the header page-map pointer resolves  |
| `header`         | Header fields, bounds, LOD slots, distances, flags and unresolved values   |
| `header_aabb_union` | Union of the walked model aggregates against the header AABB, its delta, model count and null LOD slots |
| `lod_slots`      | One entry per populated LOD slot: model array, counts, shader indices, models |
| `materials`      | Shader group, shader records, parameter counts, bound slots and key counts |
| `graphics_base`  | Base derived from at least two vertex-buffer graphics pointers             |
| `issues`         | Codes and details                                                          |

Per geometry, `vertex_buffer_record` holds the element count, element unit,
declared bytes, graphics pointer, layout pointer, the parsed layout and the
declaration table. The declaration table is read from the graphics prefix: each
`u32` is a `u8` format byte and an `offset / 2`, and a zero word ends the table.
The layout holds `vertex_count`, `flags`, `attribute_stride`, `attribute_end` and
an `attributes` list of `{semantic, offset, size, format}`. `semantic` is the
zero-based index in the 52-entry table; it is not a recovered name.

Each model reports `aabb_record_count`, `aabb_aggregate`, `aabb_records` and
`aabb_union_matches`. The records are eight `f32` values each: `minimum.xyz`,
`minimum.x`, `maximum.xyz`, `maximum.x`. Record 0 is the aggregate, and a
one-geometry model stores only that record. The tool checks the union within
`2e-3` and adds `aabb_union` when it fails. The drawable-level
`header_aabb_union` reports the union of the walked model aggregates against the
header AABB; a mismatch there is a diagnostic, not a `partial` status.

Each index buffer reports its first three `u32` as `header`, whether they match
the descriptor as `header_matches_descriptor`, and the longest ascending `u16`
run starting at zero as `sequential_run_length`. The run is cluster-local; it
is not a triangle list. The tool measures and bounds the index bytes; it does
not reconstruct triangles.

Each shader reports `shader_hash` (the `u32` at `+0x00`). Each parameter table
reports `keys` with `declared`, `bound`, `unbound`, `null_key`, `bound_with_key`,
`join_attempted` and `resolved`. Every unbound slot is reported with key
`0x0000000000000000` and status `unbound`. No store join is attempted, so
`resolved` is `null` rather than zero.

Issue codes include `input_cap`, `size`, `truncated_header`, `header_zero`,
`missing_pointer`, `pointer_outside`, `pointer_segment`, `pointer_undecodable`,
`pointer_read`, `array_outside`, `lod_group`, `lod_count`, `model`,
`model_count`, `aabb`, `aabb_union`, `geometry`, `vertex_buffer`, `buffer_size`,
`buffer_outside_graphics`, `declaration`, `layout`, `index_descriptor`,
`index_buffer`, `index_outside_graphics`, `index_header`, `shader_group`,
`shader`, `shader_constant`, `shader_count`, `parameter_table`,
`parameter_count` and `page_map`.

Status vocabulary:

- `complete`: every walked record resolved and the attribute ranges fit the
  declared buffer sizes.
- `partial`: a pointer or array could not be resolved, but the header and at
  least one chain element were read.
- `unverified`: the header is truncated or its zero word is nonzero.

## Graphics base

The graphics base is not stored. The tool derives it from at least two distinct
vertex-buffer graphics offsets whose targets land on the four-byte marker
`42 40 00 00`. Two geometries that share one graphics offset count once. For each
marker occurrence the tool subtracts a pointer offset; a base supported by both
distinct offsets is a candidate. If the candidate set contains the supplied
system length, that base is reported; a single other candidate is also reported;
several unrelated candidates are reported as ambiguous. The marker is an
observation, not a format signature.

## What it refuses

- A system length that is zero, negative or larger than the input.
- A record that would cross its segment boundary.
- A nonzero pointer that is not a decodable system or graphics value.
- A pointer whose upper 32 bits are nonzero, whose selector is not `5` or `6`,
  or whose offset is outside its segment.
- A pointer array that overruns the system segment; the report is partial and
  says how many entries fit.
- A shader whose `+0x04` word is not `0x6D657461`.
- A vertex-buffer attribute range that does not match the declared buffer
  bytes.

## Tests

```text
python -m unittest discover -s tools/drawables -p "test_*.py"
```

The tests build the system and graphics segments with `struct` and `bytearray`.
They cover a one-LOD drawable with two geometries, a four-LOD drawable, a null
LOD slot, overrunning model, geometry, shader and texture-slot arrays,
undecodable and segment-mismatched pointers, a page-map read across the system
boundary, a shared graphics pointer, a single shifted base and an ambiguous
base. They also cover the AABB record array and its union, the header AABB union, the
declaration table and its layout offsets, the index header and ascending run,
the masked count B, and the key counts. Negative cases include a truncated
header, a nonzero header zero word, an out-of-range geometry pointer, an
out-of-range graphics pointer, a declared buffer-size mismatch, a truncated
index buffer, a declaration entry that names no layout attribute and an AABB
union mismatch. Separate tests cover the AABB and material census aggregations
and manifest validation. They do not use game files. A model, shader and
parameter count above the former parser caps is covered too: the declared count
is reported and the read stops at the segment boundary.

## Limits

- The tool does not verify the RPF9 metadata, inflate the stored chunks or
  reconstruct the segments. It expects the decoded bytes and the system length.
  The input is capped at 512 MiB.
- Vertex attribute semantics and format codes are reported as indices, codes and
  declaration bytes, not names. The tool does not read the attribute payload as
  values; it reports no positions. The dequantization scale and origin are not
  established, so the eight bytes at the first attribute stay undecoded. The
  `0x80`-byte prefix is read only as the declaration table and as raw bytes.
- Material parameter hashes and 64-bit keys are opaque values. The tool does not
  read the name string a key record points to and does not resolve a key to a
  texture. It reports the bound and unbound slot counts and the null-key count;
  it attempts no store join, so it reports no resolved count.
- The index buffer is measured, bounded and scanned for an ascending run; the
  cluster grammar is not resolved and no triangles are reconstructed.
- No engine code path was traced. Pointer validation, record allocation and
  runtime meanings remain unknown.

## skeleton_inspect

Inspects the skeleton a drawable references. It walks the fragment root or the
resource-level drawable header to the drawable, resolves the skeleton pointer and
reports the header, bone records, hierarchy, composed local transforms, stored
inverse-bind validation and geometry influence associations.

```text
python skeleton_inspect.py inspect --file <DECODED> --system-length <BYTES> [--drawable <OFFSET>] [--json]
python skeleton_inspect.py census --manifest <MANIFEST.jsonl> [--json]
```

`--drawable` overrides the drawable offset; without it the reader follows the
fragment root's `+0x18` member pointer, and falls back to zero when the root is a
resource-level drawable. The census manifest is JSON Lines with
`{"id", "file", "system_length"}` and an optional `"drawable"`.

The report separates what the record states from what it does not. The bone
records supply quaternion, translation, scale, name, parent and two identifiers.
The `+0x38` array must equal transpose(local rotation) plus local translation,
and the `+0x30` array must equal the model-space rotation plus
`-R_model^T * t_model`; a mismatch is an issue, not a repair. Geometry
associations are accepted only when every vertex has a non-zero weight, every
weighted lane names a bone inside the skeleton, and the index stream is absent
only for a one-bone skeleton.

Exit code is 0 when every inspected skeleton is complete or absent, 1 when a
skeleton is partial or unsupported, and 2 for invalid usage.

The synthetic tests are in `tests/test_skeleton_inspect.py` and run with the
other drawable tests.
