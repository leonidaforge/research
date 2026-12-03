# ZMAP placement map

A world placement document stored as a `0DRP` metadata resource. One map
places static entities, LOD instances and batches inside a world cell.

This page records the placement semantics. The enclosing `0DRP` serialization
is documented in [metadata/odrp](../odrp/README.md); field, block and reference
grammar are not repeated here.

## Identification

| Property | Value | Confidence |
| --- | --- | --- |
| RPF9 row type | 73 in every sampled row | Confirmed |
| Payload signature | `0DRP` at system `+0x10` | Confirmed |
| `0DRP` object type | 122 | Confirmed (sample) |
| Root structure | `0xD3593FA6`, size 1120, name candidate `CMapData` | Confirmed (layout); Probable (name) |
| Root block | 3 in the café sample; block index is not fixed | Confirmed (sample) |

Type 73 is a row label. A type-73 row in another build need not carry a
placement map, and a placement map need not be labelled 73. Identify the
payload from the root structure, not the type.

The café sample (`sb1` metadata, row 5, `sb_01_hd_10_45_62`) decodes 25
structures, 11 enums and 17 blocks. The root block holds one `CMapData`
record. The entity block holds 129 `CEntityDef` records.

## Root record

Offsets are byte offsets in the 1120-byte root record. The stored field names
are hashes; the candidate names below come from the `0DRP` name table and are
interpretations. Layout and stored widths are Confirmed; every name is
Probable.

| Offset | Shape | Candidate name | Meaning |
| --- | --- | --- | --- |
| 8 | 8 bytes | `name` | Map name hash |
| 24 | reference array | `parents64` | 64-bit parent map references |
| 40 | reference | `parent64` | 64-bit parent map reference |
| 72 | 8 bytes | `setName64` | Entity-set name hash |
| 80 | 4 bytes | `regionCode` | Region code |
| 88 | reference array | `parents` | 32-bit parent map references |
| 104 | reference | `parent` | 32-bit parent map reference |
| 120 | 8 bytes | `override` | Override name hash |
| 124 | 4 bytes | `setName` | Entity-set name hash |
| 128 | 4 bytes | `flags` | Map flags |
| 132 | 4 bytes | `contentFlags` | Content flags |
| 144 | vec3 | `streamingExtentsMin` | Streaming box minimum |
| 160 | vec3 | `streamingExtentsMax` | Streaming box maximum |
| 176 | vec3 | `entitiesExtentsMin` | Entity box minimum |
| 192 | vec3 | `entitiesExtentsMax` | Entity box maximum |
| 208 | array | `entities` | Entity records |
| 224 | array | `entitySets` | Entity-set records |
| 240 | array | `defaultEntitySets` | Default entity-set records |

The later fields of the root are not assigned a meaning. Parent references
exist in both 32-bit and 64-bit forms; their composition is not established
(see [World state](#world-state)).

## Entity record

The entity block has stride 144 and structure `0xCE501483`, name candidate
`CEntityDef`. This is the record used for the transform, bounds and LOD
fields below. An earlier note in the Leonida Forge investigation gave the
stride as 368; that figure is wrong. The decoded block reports 144, and the
field offsets end inside 144 bytes.

| Offset | Shape | Candidate name | Status |
| --- | --- | --- | --- |
| 8 | `u64` | `id` | Layout Confirmed; name Probable |
| 16 | vec4 | `rotation` | Layout and convention Confirmed; name Probable |
| 32 | `u64` | `archetypeName64` | Layout Confirmed; name Probable |
| 40 | reference | `extensions` | Layout Confirmed; name Probable |
| 56 | vec3 | `position` | Layout and use Confirmed; name Probable |
| 68 | `u32` | `archetypeName` | Layout Confirmed; name Probable |
| 72 | flags | `flags` | Layout Confirmed; name Probable |
| 76 | `u32` | `lightingLoadout` | Layout Confirmed; name Probable |
| 84 | `f32` | `scaleXY` | Layout Confirmed; scale use Probable |
| 88 | `f32` | `scaleZ` | Layout Confirmed; scale use Probable |
| 92 | `i16` | `parentIndex` | Layout Confirmed; semantics Unknown |
| 94 | `i16` | `parentInstance` | Layout Confirmed; semantics Unknown |
| 96 | `f32` | `lodDist` | Layout Confirmed; name Probable |
| 100 | `f32` | `childLodDist` | Layout Confirmed; name Probable |
| 104 | `u32` | `numChildren` | Layout Confirmed; name Probable |
| 108 | `u32` | `modelVariationHash` | Layout Confirmed; name Probable |
| 112 | `u32` | `tintValue` | Layout Confirmed; name Probable |
| 116 | `u32` | `powerGridId` | Layout Confirmed; name Probable |
| 126 | `u8` enum | `lodLevel` | Layout and enum names Confirmed; meaning Probable |
| 127 | `i8` | `parentDep` | Layout Confirmed; semantics Unknown |

The same offsets and widths appear on 263 entity records across five sampled
maps: 129 in the café map, 4 in an `n05` instance map, 64 in an `n03` HD
terrain map, 64 in the matching `n03` LOD map, and 2 in a `lo_spl` map. No
sampled record contradicts the layout.

### Transform

`rotation` is stored as `(x, y, z, w)`. Its norm is 1.0 on every oriented
entity in the sample. The stored quaternion is the **inverse** of the entity's
render orientation: conjugate it before rotating the model.

The convention was established from geometry, not from a field name:

1. The chair asset's local back direction was derived from its decoded
   vertices and bounds. It is +Y, with a unit vector of approximately
   `(-0.0088, 1.0000, 0)` in the chair's local frame.
2. Four candidate conventions were applied to all 36 café chairs:
   `xyzw` with conjugation, `xyzw` without, `wxyz` with, and `wxyz` without.
3. Only `xyzw` with conjugation makes the chair back point at its table on
   all 36 chairs: mean back-dot 1.0, 34 of 36 boxes overlapping their table,
   mean penetration depth 0.097 m. The alternatives give mean back-dot 0.014
   or -0.507 and 36 or fewer overlaps with larger gaps.

The test covers one asset family and 36 rotated placements. Other asset
families and animated or skinned placements are not covered.

A zero quaternion appears on six records: one `n05` entity, three batch
headers, and two `lo_spl` entities. Treating zero as identity reproduces the
surrounding placements; that reading is Probable, not Confirmed.

`position` is absolute in the world frame. Terrain and prop maps in the same
cell use the same frame; no per-map offset was observed.

`scaleXY` and `scaleZ` are 1.0 on the café records. Other sampled maps hold
0.0 and 1.04668. Zero reproduces the surrounding placement when read as the
default scale; that reading is Probable. Scale composition with parent
transforms is not established.

### Parent fields and entity sets

`parentIndex`, `parentInstance` and `parentDep` are stored, but they do not
form a simple tree in the sample:

- an `n03` HD terrain record points at its own index;
- LOD records repeat a parent index rather than naming a unique parent;
- café chairs carry 55 and tables 74, values that do not identify the
  containing building in the sampled map.

Entity-set membership is stored in the root and in extension records. The
selection and activation rules are Unknown. A world viewer MUST NOT infer a
parent transform from these fields until a sample proves the semantics.

## LOD records

`lodLevel` decodes to the enum names `HD`, `LOD` and `ORPHANHD` on the sampled
records. HD terrain maps hold `HD`; matching LOD maps hold `LOD`; a small
number of orphan records hold `ORPHANHD`.

Sampled LOD maps carry 64 entities that pair one-to-one with 64 HD terrain
entities. The LOD records repeat the HD positions and use larger
`lodDist`/`childLodDist` values:

| Tier | Sampled `lodDist` | Sampled `childLodDist` |
| --- | --- | --- |
| HD terrain | 171 | 171 |
| LOD terrain | 450 | 450 |

These values are per map, not global constants. They establish that a tier
pair exists; they do not establish the engine's switch distance or the
screen-space error rule.

The LOD archetype binding is recorded in the
[ZTYP archetype page](../ztyp/README.md#drawable-dictionary-and-lod-binding). A
LOD map's ztyp holds a drawable-dictionary archetype, and the dictionary
members are the LOD models.

## Instanced data

The root has an `instancedData` structure in addition to `entities`. Two
forms appear:

- `PropInstanceList`: full entity records, decoded with the same 144-byte
  layout as `entities`.
- `GrassInstanceList`: 416-byte batch headers followed by 16-byte instance
  records.

The 416-byte header holds counts, bounds and an archetype reference. The
16-byte records hold a position and packed orientation/scale data. The
quantization, the packed component order and the per-batch instance count
are Unknown. No grass instance was rendered in the investigation.

## Terrain maps

A terrain cell is a directory of maps. Its HD map holds one entity per 64 m
tile. The tile count is a property of the cell, not a constant:

| Cell | HD tile entities | Other entities |
| --- | --- | --- |
| `n02_e03` | 64 | 0 |
| `n03_e04` | 64 | 0 |
| `n05_w09` | 64 | 52 `_waterveg` placements |

The `n05_w09` map therefore has 116 entity records, not 64. A viewer MUST
read the entity count, not assume 64.

Cell origins follow the directory name. For cell `nNN_eMM` / `nNN_wMM`:

```text
x = (MM - 1) * 512      for east cells
x = -MM * 512           for west cells
y = (NN - 1) * 512      for north cells
y = -NN * 512           for south cells
```

The formula reproduces the sampled origins: `e01` = 0, `e04` = 1536,
`w09` = -4608, `n01` = 0, `n03` = 1024, `n05` = 2048.

Each tile's terrain geometry has local bounds of -32..32 on X and Y, covering
64 m. Entity positions are already absolute; the tile origin is used to place
the terrain mesh, not to offset the entities. A negative-coordinate cell
(`n05_w09_001_hd`) has the same local bounds and an absolute Z range of
-2.33..2.41.

The terrain geometry itself is a drawable resource, not a zmap record. The
map supplies the entity's archetype and transform; the geometry comes from
the resolved drawable.

## Nested discovery

Placement maps are not top-level rows. In the café sample the zmap is inside
`levels.rpf` → nested row 79 (`sb1_metadata.rpf`) → row 5. A non-recursive
type-73 search at the top level returns nothing. The rows exist one or more
levels down.

Bounded nested discovery MUST follow the archive entries from the selected
root, with an explicit depth cap and an explicit archive budget. The
investigation did not run an unbounded scan.

## World state

A zmap is a sample of a world state, not the active world of a running game.
The installation stores parent map references, override names, entity sets,
`contentFlags` and a separate update/changeset graph. The following are
Unknown:

- how changesets select and replace maps;
- how `parents`/`parent64` compose;
- how entity sets are activated at runtime;
- whether a map is loaded by the game at a given position.

A viewer may load a named set of maps and present the result as a **sample
world state**. It MUST NOT call that set the game's active world.

## What this page does not establish

- grass instance quantization, packed orientation or scale;
- parent/child transform composition;
- entity-set activation;
- changeset and update-graph semantics;
- the engine's LOD switch rule;
- lighting, shader or material semantics of an entity;
- timecycle binding to a map or position;
- behaviour on a build other than the sampled one.

## Generation comparison

GTA V community schemas describe `CMapData` and `CEntityDef` with broadly
similar roles, and RDR2 uses related placement resources. Those descriptions
are hypotheses about VI, not evidence:

- they suggested the field roles checked here: rotation, position, archetype
  hash, scale, LOD distances and parent fields;
- they do not establish VI's stored quaternion convention, record size,
  parent semantics or LOD rule;
- the VI sample contradicts a simple parent tree, so the earlier-generation
  parent model MUST NOT be assumed.

The hypotheses that survived contact with VI data are recorded in
[ZMAP-F04](#findings) and [ZMAP-F08](#findings). The ones that did not are in
the research history.

## Findings

| ID | Finding | Confidence | Evidence |
| --- | --- | --- | --- |
| ZMAP-F01 | Type-73 payloads with `0DRP` object type 122 and root structure `0xD3593FA6` are placement maps | Confirmed (sample) | Café map; root block decode |
| ZMAP-F02 | The root record is 1120 bytes and holds entity, entity-set, parent and extent fields | Confirmed (layout) | Café map block 3 |
| ZMAP-F03 | `CEntityDef` is 144 bytes and the same offsets and widths appear on 263 sampled records | Confirmed (sample) | Five maps, cross-sample comparison |
| ZMAP-F04 | Rotation is `(x,y,z,w)`, unit, and the inverse of the render orientation | Confirmed (sample) | 36-chair geometry test |
| ZMAP-F05 | A zero quaternion acts as identity | Probable | Six records; placement continuity |
| ZMAP-F06 | `scaleXY`/`scaleZ` compose at the entity; zero acts as default | Probable | Sampled scales 0, 1, 1.04668 |
| ZMAP-F07 | `parentIndex`/`parentInstance`/`parentDep` do not form a simple tree | Confirmed (sample) | HD self-index, repeated LOD values, café values |
| ZMAP-F08 | `lodLevel` values decode to `HD`, `LOD`, `ORPHANHD` | Confirmed (sample) | Enum table; HD/LOD maps |
| ZMAP-F09 | HD and LOD maps pair one-to-one in the sampled cell | Confirmed (sample) | 64 HD and 64 LOD entities |
| ZMAP-F10 | `PropInstanceList` uses the full entity record; `GrassInstanceList` uses 416-byte batches and 16-byte instances | Confirmed (layout); Unknown (quantization) | Instance maps |
| ZMAP-F11 | Terrain cells use 512 m origins and 64 m tiles; tile count varies by cell | Confirmed (sample) | `n02_e03`, `n03_e04`, `n05_w09` |
| ZMAP-F12 | Entity positions are absolute; terrain geometry is local to the tile | Confirmed (sample) | Tile bounds and placements |
| ZMAP-F13 | `n05_w09` holds 64 HD tiles plus 52 `_waterveg` placements | Confirmed (sample) | Entity enumeration |
| ZMAP-F14 | LOD dictionary binding is carried by the ztyp archetype, not the zmap | Confirmed (sample) | See ZTYP-F11 |
| ZMAP-F15 | Changeset and update-graph composition is not decoded | Unknown | No decoded changeset |
| ZMAP-F16 | Placement maps live inside nested metadata archives | Confirmed (sample) | `row:79` → row 5 |
