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
| 24 | array | `parents64` | 64-bit parent map name hashes |
| 40 | 8 bytes | `parent64` | 64-bit parent map name hash |
| 48 | 8 bytes | — | first of three 64-bit light-map hashes |
| 56 | 8 bytes | — | second |
| 64 | 8 bytes | — | third |
| 72 | 8 bytes | `setName64` | 64-bit form of `setName` |
| 80 | 4 bytes | `regionCode` | Area name hash |
| 88 | array | `parents` | 32-bit parent map name hashes |
| 104 | 4 bytes | `parent` | 32-bit parent map name hash |
| 108 | 4 bytes | — | first of three 32-bit light-map hashes |
| 112 | 4 bytes | — | second |
| 116 | 4 bytes | — | third |
| 120 | 4 bytes | `override` | Override name hash; zero in every sampled map |
| 124 | 4 bytes | `setName` | Content-set name hash; zero for streamed content |
| 128 | 4 bytes | `flags` | Map flags; bit 0 marks conditional content |
| 132 | 4 bytes | `contentFlags` | Content classification flags |
| 144 | vec3 | `streamingExtentsMin` | Streaming box minimum |
| 160 | vec3 | `streamingExtentsMax` | Streaming box maximum |
| 176 | vec3 | `entitiesExtentsMin` | Entity box minimum |
| 192 | vec3 | `entitiesExtentsMax` | Entity box maximum |
| 208 | array | `entities` | Entity records |
| 224 | array | `entitySets` | Entity-set records |
| 240 | array | `defaultEntitySets` | Default entity-set name hashes |

The later fields of the root are not assigned a meaning. Parent hashes exist
in both 32-bit and 64-bit forms; they are references to LOD and light maps, and
their composition is not established (see [World state](#world-state-and-content-sets)).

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
selection and activation rules are Unknown; the record layout and the sampled
membership are in [World state and content sets](#entity-sets). A world viewer
MUST NOT infer a parent transform from these fields until a sample proves the
semantics.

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

Tile positions are tile centres: the local -32..32 geometry means a tile whose
entity sits at `x` covers `x - 32 .. x + 32`. The positions in the sampled
chain are centred on the 64 m lattice, so a tile never shares a corner with an
unrelated tile.

A metadata archive covers a group of cells: `n01_e01_n04_e04_metadata.rpf`
holds the maps of `e01..e04` x `n01..n04` and holds 102 entries, while
`n01_e05_n04_e08_metadata.rpf` holds 77. The group boundary is therefore an
archive boundary, and a bounded area that crosses it needs both archives.
Sampled across the `e04`/`e05` boundary at `x = 2048` with a 200 m radius at
`2040, 1160, 4.8`, the two archives contribute 16 HD tiles each, and the
world-space geometry meets exactly: the largest X of the left tiles is 2048
and the smallest X of the right tiles is 2048. No stitch, offset or synthesized
geometry is involved.

## Nested discovery

Placement maps are not top-level rows. In the café sample the zmap is inside
`levels.rpf` → nested row 79 (`sb1_metadata.rpf`) → row 5. A non-recursive
type-73 search at the top level returns nothing. The rows exist one or more
levels down.

Bounded nested discovery MUST follow the archive entries from the selected
root, with an explicit depth cap and an explicit archive budget. The
investigation did not run an unbounded scan.

## World state and content sets

A zmap is a fragment of a world state, not the active world of a running game.
Placement maps are grouped by a stored content-set name, and the installation
does not record which set a save game has active.

The sample for flag and set-name counts is all 3,132 type-73 maps of
`sb1_metadata.rpf`. A further 500 metadata archives reached by bounded nested
traversal were scanned for entity sets and default set names.

### Conditional content

`flags` bit 0 (`0x1`) marks conditional content. On all 3,132 maps, bit 0 is
set exactly when `setName` is non-zero: 114 maps set both (flags values 1 and
3) and 3,018 set neither. No map carries a set name without the flag.

The conditional maps name variants of one place, and maps sharing a set name
are the HD, LOD, SLOD, instance and light resources of that one variant:

| Variant family | `setName` | Maps | Members |
| --- | --- | --- | --- |
| Ayoka clean | `0x1F4A8613` | 7 | `sb_15_ayoka_clean`, `_lod`, `_slod`; `sb1_ayoka_clean_windowemissives`; two light maps |
| Ayoka damaged | `0xA13709B7` | 5 | `sb_15_ayoka_damaged`, `_lod`, `_slod`; `sb1_ayoka_damaged_windowemissives` |
| Crime scene shooting | `0xB2AEA8E7` | 3 | `sb_23_ec_crime_scene_sidewalk_shooting`, `_lod`, `_slod` |
| Crime scene before | `0xB11120EF` | 3 | `..._shooting_before`, `_lod`, `_slod` |
| Crime scene 02 | `0x24E67D39` | 1 | `..._shooting02` |
| Beach popups | five names | 1 each | `sb_24_sb_24_beach_popup_01` to `_05` |
| Pool cabana | `0x7D4F9F24` | 6 | `sb_01_3ampoolcabana`, `_lod`, `_slod`, `_instances_0` to `_2` |
| Alley chase | four names | 3-4 each | `sb_06`, `sb_10`, `sb_16`, `sb_50` with `_lod` and `_slod` |

The clean and damaged families have the same streaming box
(1058..2258 by 742..1942 m) and nearly the same entity box; the crime-scene
variants occupy the same sidewalk cell. Different variants store different set
names, so the data names each load unit but does not state that two sets are
alternatives of one slot, nor which set is active. That reading is Probable
(ZMAP-F20). A set name is not the name hash of any decoded placement map:
`joaat` of all 3,132 map names matches none of the 31 set names, so a set name
belongs to another namespace. No default set name, activation condition or
map-state template exists in the installation (ZMAP-F23), and none of the 31
set-name hashes appears as a 32-bit value anywhere in the executable.

The script corpus does not supply the missing input either. Placement maps are
named by scripts directly — seven map-name hashes occur 24 times across ten
payloads — while no script payload stores an entity-set name hash, and two
content-set name hashes occur once each, inside the sorted word tables of one
payload and nowhere near an identifiable operand
([ZSCR-F07](../../containers/zscript/README.md#world-state-references)). No
script can therefore be shown to select, mount or stream a content set in this
build, so the script-driven reading stays Unknown rather than established
(ZMAP-F26). These are absences of stored bytes: a reference the payload
encodes or compresses would not have appeared, and the instruction stream is
not decoded. The activation input is absent from every source the sample
decodes.

A viewer MUST NOT silently present the conditional maps as unconditional
content. A base preview that omits them is the streamed content; a caller may
compose one named set for comparison, but that combination is a selected
composition, not the game's saved world.

### Entity sets

The `entitySets` array holds 24-byte records:

| Offset | Shape | Meaning |
| --- | --- | --- |
| 0 | `u32` hash | Set-name hash |
| 4 | `u32` | Zero |
| 8 | array | Member references |

Four `sb1` maps declare 54 set records over 27 distinct names and 123 member
references. The declaration is split: `sb1_metadata_hd_0_0_0` lists all 27
names with no members, and three `sb_05_hd_*` tile maps attach the members to
subsets of those names (1, 87 and 35 members). A set name is therefore
area-scoped metadata, not a per-entity flag.

Every member reference names a `CEntityDef` record the map stores outside its
`entities` array. All 123 records decode as placements: each yields an
archetype hash, a position, a rotation and a scale, and none of those positions
matches a placement of the map's own entity array. No member record is shared
between two sets. Membership is thus established for every sampled member;
how a set is activated, and whether activation adds the members to the array
or replaces part of it, is not encoded in the map.

`defaultEntitySets` is empty on every sampled map and on every map of the
additional 500 metadata archives. `data/mapstatetemplates.meta` exists but its
`MapState__Data__Templates` body is empty, and no other map-state or set-name
document exists in the installation. No native default activates a set in this
build. A consumer MUST NOT hide set members: their activation is unknown.
Applying a set would be an explicit selection, not a game state.

### Parent and light-map fields

The café map's `parents` and `parents64` resolve to four `sb_01_lod_*` maps
and three `sb1_metadata_lodlights_*` maps. The three unnamed hashes at offsets
108-116 resolve to `sb1_metadata_distlodlights_small`, `_medium` and `_large`.
`parent`/`parent64` are zero on the café map and on the sampled `sb1` maps.
The direction is child to parent: the array names the LOD and light maps the
map belongs to.

On all 3,132 maps of the sample the stored references resolve, and each
reference is a map-name hash in the map's own namespace: the 32-bit values are
`joaat` of the target map name and the entries of `parents64`/`parent64` are
the 64-bit path hash (`hash64`) of the same name. 5,156 parent references all
name a decoded map; no map names itself, no parent cycle exists, and no two
decoded maps share a name hash. The 1,344 light-map references also all name a
decoded map. Loading a parent adds LOD geometry or lights; no entity override,
replace or transform composition was observed, and the stored entity
transforms are already absolute (ZMAP-F12). A parent hash is a reference, not
evidence that the child is active.

### Changesets

The installation stores 98 XML documents of object type
`CDataFileMgr__ContentChangeSetDef`: 29 in `common.rpf` and 69 across the pack
archives. The root elements are `id`, `registrationGroup`, `associatedMap`,
`fileList` (items with `filename`, `fileType`, `flags` and `contents`),
`flags`, `executionConditions`, `changesetIncludeFlags`, `mapAddAtPhase` and
`mapRemoveAtPhase`.

Across all 98 documents `associatedMap` and `registrationGroup` are empty or
absent, `changesetIncludeFlags` is empty, and both `mapAddAtPhase` and
`mapRemoveAtPhase` are 0. The root `flags` value is `Default` on 86 documents
and `MapChange` on 11; one document omits it. The 72 documents that carry
`executionConditions` hold only build-time expressions over `$buildvariant`,
`$script` and configuration values such as `%NoScriptSplitRPFs`; every
`activeChangesetConditions` element is empty. The file lists hold 1 to 536
items of types such as `RPF_FILE`, `BINK_FILE`, `METAPED_ASSETS` and
`TILED_TEXTURE_FILE`, with `Persistent` and `NoFileReplacement` flags.

The `MapChange` sets mount level content archives: environment, terrain,
props and gameshape RPFs for a level or mini-game. No document adds, removes,
replaces or overrides a map or an entity, no document selects a content set or
an entity set, and no runtime world-state condition appears. Mounting a level
archive makes its maps available to the streaming system; selection among
those maps is not expressed here. In this build a content change set is a
file-mount definition, not an entity-level world-state operation.

A viewer may load a named set of maps and present the result as a **sample
world state**. It MUST NOT call that set the game's active world.

## What this page does not establish

- grass instance quantization, packed orientation or scale;
- parent/child transform composition;
- which content set a save game has active, and the conditions that select it;
- whether any script selects a content set, and by which call (ZMAP-F26);
- whether entity-set activation adds members, replaces array entries, or both;
- the name strings behind content-set and entity-set names;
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
| ZMAP-F15 | Content change sets are file-mount definitions in this build | Confirmed (sample) | 98 documents; no map/entity operation |
| ZMAP-F16 | Placement maps live inside nested metadata archives | Confirmed (sample) | `row:79` → row 5 |
| ZMAP-F17 | Root composition fields: `flags` at 128, `contentFlags` at 132, `setName` at 124/72, `parents` at 88/24, `parent` at 104/40, light hashes at 108-116/48-64, `override` at 120 | Confirmed (layout); Probable (names) | 3,132 maps |
| ZMAP-F18 | `flags` bit 0 is set exactly when `setName` is non-zero | Confirmed (sample) | 3,132 maps, one archive |
| ZMAP-F19 | 114 conditional maps form 31 named sets; a set groups one variant's HD, LOD, SLOD, instance and light maps | Confirmed (sample) | One archive |
| ZMAP-F20 | Distinct content sets at one place are alternative variants; the active set is not encoded | Probable | Exclusivity inferred from bounds and content |
| ZMAP-F21 | Entity-set records are 24 bytes; 54 records cover 27 names and 123 members, all outside the entity array; every member decodes as a placement; `defaultEntitySets` is empty | Confirmed (sample) | Activation and add-or-replace semantics Unknown |
| ZMAP-F22 | Parent and light-map hashes are map-name hashes: 5,156 parent and 1,344 light references all resolve to decoded maps; `parents64` holds the same names as 64-bit path hashes; no self-reference or cycle | Confirmed (sample) | 3,132 maps; entity transforms stay absolute |
| ZMAP-F23 | Content-set names are not map names, and no default set, activation condition or non-empty map-state template exists in the installation | Confirmed (negative) | `joaat` of all map names, 98 change sets, `mapstatetemplates.meta` |
| ZMAP-F24 | A set's declaration and its members come from different maps: the area map lists the names, tile maps attach the members | Confirmed (sample) | Four `sb1` maps |
| ZMAP-F25 | Content change sets carry build-variant conditions and a `MapChange` flag for level-content mounts; no runtime world-state condition or map operation is encoded | Confirmed (sample) | 98 documents |
| ZMAP-F26 | Scripts name placement maps directly and name no entity set; two content-set name hashes occur once each inside sorted word tables with no operand tying them to an action, so no script is shown to select a set | Confirmed (sample) | 24 map-name occurrences on ten payloads; 2 of 31 content-set and 0 of 27 entity-set hashes over 742 payloads (ZSCR-F07) |
| ZMAP-F27 | A terrain metadata archive groups cells, so a bounded area that crosses a group boundary needs the neighbouring archive; the two archives' tiles meet exactly at the boundary | Confirmed (sample) | `n01_e01_n04_e04` and `n01_e05_n04_e08` at `x = 2048` |
| ZMAP-F28 | Placement maps of one city scope number in the thousands: `sb1` holds 3,351, `sb2` 1,963, `dn` 3,457, `ds` 4,323, `nb` 4,549, `ss` 5,761; selection is per entity, so a map whose bounds reach far outside the requested area still contributes its in-radius entities | Confirmed (sample) | Six city metadata archives; entity enumeration at one query |
