# ZTYP archetype table

An archetype table stored as a `0DRP` metadata resource. A placement map names
an archetype by hash; the archetype table resolves that hash to an asset, its
bounds and its LOD dictionaries.

The enclosing `0DRP` serialization is documented in
[metadata/odrp](../odrp/README.md). This page records the archetype semantics.

## Identification

| Property | Value | Confidence |
| --- | --- | --- |
| RPF9 row type | 74 in every sampled row | Confirmed |
| Payload signature | `0DRP` at system `+0x10` | Confirmed |
| `0DRP` object type | 122 | Confirmed (sample) |
| Root structure | `0xD98BB561`, size 80, name candidate `CMapTypes` | Confirmed (layout); Probable (name) |
| Archetype structure | `0x82D6FC83`, size 184, name candidate `CBaseArchetypeDef` | Confirmed (layout); Probable (name) |

The sampled archetype tables hold 558 archetypes (`am_chairs`), 429
(`am_tables`) and 80 (`n03_e04`). The count is a property of the table, not a
constant.

## Root record

| Offset | Shape | Candidate name |
| --- | --- | --- |
| 8 | reference | `extensions` |
| 24 | array | `archetypes` |
| 40 | 4 bytes | `name` |
| 48 | reference array | `dependencies` |
| 64 | reference array | `compositeEntityTypes` |

Layout and widths are Confirmed; names are Probable. The `archetypes` array
holds the 184-byte records described below.

## Archetype record

| Offset | Shape | Candidate name | Status |
| --- | --- | --- | --- |
| 16 | `u64` | `textureDictionary64` | Layout Confirmed; name Probable |
| 24 | `u64` | `drawableDictionary64` | Layout Confirmed; name Probable |
| 32 | `u64` | `drawableAssetName` | Layout Confirmed; name Probable |
| 40 | `u64` | `fragmentAssetName` | Layout Confirmed; name Probable |
| 48 | bit flags | `loadFlags` | Layout Confirmed; name Probable |
| 56 | `f32` | `lodDist` | Layout Confirmed; name Probable |
| 60 | `u32` | `specialAttribute` | Layout Confirmed; name Probable |
| 64 | vec3 | `bbMin` | Layout and use Confirmed |
| 76 | vec3 | `bbMax` | Layout and use Confirmed |
| 88 | vec3 | `bsCentre` | Layout Confirmed; name Probable |
| 100 | `f32` | `bsRadius` | Layout Confirmed; name Probable |
| 104 | `u32` | `flags` | Layout Confirmed; name Probable |
| 108 | `u32` | `avoidanceflags` | Layout Confirmed; name Probable |
| 112 | `f32` | `hdTextureDist` | Layout Confirmed; name Probable |
| 120 | `u32` | `name` | Layout Confirmed; name Probable |
| 124 | `u32` | `clipDictionary` | Layout Confirmed; name Probable |
| 128 | `u32` | `physicsDictionary` | Layout Confirmed; name Probable |
| 132 | `u8` enum | `assetType` | Layout and enum names Confirmed |
| 136 | `u64` | `assetName` | Layout Confirmed; name Probable |
| 144 | reference array | `extensions` | Layout Confirmed; name Probable |
| 160 | `u64` | `guid` | Layout Confirmed; name Probable |
| 168 | `u32` | `id` | Layout Confirmed; name Probable |
| 176 | `u32` | `mapEntityFactoryType` | Layout Confirmed; name Probable |

The same offsets and widths appear in every sampled archetype table. The
meaning of the name fields is established where a 32-bit or 64-bit value
resolves to the same asset and the decoded asset matches the declared bounds.
The other field names remain candidate interpretations.

### Asset type

The `rage__fwArchetypeDef__eAssetType` enum has five values:

| Value | Name |
| --- | --- |
| 0 | `ASSET_TYPE_UNINITIALIZED` |
| 1 | `ASSET_TYPE_FRAGMENT` |
| 2 | `ASSET_TYPE_DRAWABLE` |
| 3 | `ASSET_TYPE_DRAWABLEDICTIONARY` |
| 4 | `ASSET_TYPE_ASSETLESS` |

The enum names are Confirmed from the `0DRP` enum table. They explain the
sampled chains: the chair and table are fragments, and the LOD archetypes are
drawable dictionaries.

## Name resolution

The 32-bit `name` field is `joaat` of the asset name. The 32-bit `assetName`
field matches `name` on the sampled chair and table records. The 64-bit
fields hold `hash64` of the same name where the resource is present.

Example: `am_tables` record 40 has `name` `0xD26059B1`, which resolves to
`prop_am_table_05b`; its `fragmentAssetName` is the `hash64` of that name; the
fragment resource resolves to the `zft` that contains the table drawable.

The 64-bit `textureDictionary64` and `drawableDictionary64` fields are zero
on records that do not use them. A zero dictionary field is not evidence that
the asset has no textures; the texture reference may sit in the fragment or
drawable.

## Bounds

`bbMin` and `bbMax` are the archetype's local bounds. They match the decoded
geometry on the sampled chair and table:

| Asset | `bbMin` | `bbMax` |
| --- | --- | --- |
| `prop_am_chair_wicker_02c` | -0.284668, -0.275879, 0 | 0.284668, 0.342285, 1.00977 |
| `prop_am_table_05b` | -0.5, -0.5, 0 | 0.5, 0.5, 0.75 |

The match is evidence that the record is the archetype used by the placement
and that the bounds are in the asset's local frame. It does not establish
that every archetype's bounds are authored the same way.

## Resolution chains

The placement map stores a 32-bit archetype hash at entity offset 68 and a
64-bit hash at offset 32. The sampled chains resolve as follows.

### Chair

1. Café zmap entity archetype `0x836B2D20` (`prop_am_chair_wicker_02c`).
2. `am_chairs` ztyp block 6, record 413, `assetType` 1 (fragment).
3. `fragmentAssetName` is the `hash64` of `prop_am_chair_wicker_02c`.
4. The fragment resource resolves to `prop_am_chair_wicker_02c.zft` and its
   member drawable.
5. The decoded member geometry supplies the 291,197-vertex scene used for the
   rotation test.

### Table

1. Café zmap entity archetype `0xD26059B1` (`prop_am_table_05b`).
2. `am_tables` ztyp block 4, record 40, `assetType` 1 (fragment).
3. `fragmentAssetName` is the `hash64` of `prop_am_table_05b`.
4. The fragment resolves to `prop_am_table_05b.zft`.
5. The decoded table has local bounds matching `bbMin`/`bbMax`.

### Drawable dictionary and LOD binding

A dictionary archetype uses `assetType` 3 and `drawableDictionary64`. For the
sampled `n03_e04` terrain table:

1. the table holds 80 dictionary archetypes;
2. all 80 dictionary hashes match a `zdd` name in the group archive
   `n01_e01_n04_e04.rpf`;
3. archetype `0x478E2B15` resolves to `n03_e04_001_slod_children.zdd`;
4. the dictionary member hash `0x478E2B15` equals `joaat("n03_e04_001_lod")`;
5. the member drawable decodes to 365 vertices and 513 triangles.

The chain is Confirmed for this cell. It establishes the binding rule for a
sampled LOD dictionary, not the engine's selection of which LOD to draw.

An earlier investigation note called this binding unresolved. That was an
audit error: row 73 of the metadata archive is a zmap, while the ztyp is row
87. Decoding row 87 produced the 80 dictionary archetypes and the chain above.

### Member selection from a placement

A placement map names an archetype by its 32-bit name hash; the archetype
names a dictionary; the member inside that dictionary is the entry whose key
equals the archetype's own 32-bit name hash. The dictionary's key table is the
authority, so the selection is a key lookup and not a position, an order or a
name resemblance.

Sampled over two placement scopes, 13 dictionary-backed placements resolved
this way:

| Scope | Dictionary placements | Distinct dictionaries | Distinct member keys |
| --- | --- | --- | --- |
| `lo_spl` (12 dictionary entities) | 12 | 8 | 12 |
| `sb1` (1 dictionary entity) | 1 | 1 | 1 |

Each key matched exactly one dictionary entry, and every matched entry decoded
as a member drawable. The evidence that the key, rather than the dictionary,
identifies the member:

- `lo_spl_04_slodb_children.zdd` serves two archetypes, `0x89F367D1` and
  `0xA825B289`, whose members are
  `lo_spl_04_slodb_children_am_e_irrigationsystem_lod_cln` and
  `lo_spl_04_slodb_children_am_e_irrigationsystem_smallpipes_lod_cln`;
- `lo_spl_lod_rail_bridge_07_slod2_children.zdd` serves four archetypes,
  `0xE93D53AB`, `0xC1A34B57`, `0x2EDABC21` and `0xCC3A3576`;
- the dictionary root is the same resource in each case, so a reader that
  treats the dictionary as one drawable, or takes its first member, decodes
  the wrong geometry for at least one placement.

The dictionary payload keeps the system/graphics split it declares. The
sampled `sb_01_water_slod_children.zdd` payload is 82,816 bytes with a 53,536
byte system segment and a 29,280 byte graphics segment, and the selected
member's drawable is addressed inside that split.

## What this page does not establish

- the meaning of `loadFlags`, `specialAttribute`, `flags`, `avoidanceflags`,
  `hdTextureDist`, `guid`, `id` or `mapEntityFactoryType`;
- how `textureDictionary64` composes with fragment and drawable materials;
- how `dependencies` is used at load time;
- whether a dictionary archetype can name a key its dictionary does not store,
  and what the engine does then;
- behaviour on a build other than the sampled one.

## Generation comparison

GTA V community schemas name `CBaseArchetypeDef`, `CMapTypes` and
`rage__fwArchetypeDef__eAssetType`, and describe asset-type values in the same
order. Those descriptions are hypotheses about VI, not evidence. The VI
sample confirms the record layout, the five enum values and the fragment and
dictionary chains above. It does not confirm every field name or the
engine's load behaviour.

## Findings

| ID | Finding | Confidence | Evidence |
| --- | --- | --- | --- |
| ZTYP-F01 | Type-74 payloads with `0DRP` object type 122 and root structure `0xD98BB561` are archetype tables | Confirmed (sample) | Terrain, chair and table tables |
| ZTYP-F02 | The root record is 80 bytes and carries the archetype array | Confirmed (layout) | `n03_e04` table |
| ZTYP-F03 | The archetype record is 184 bytes; the same layout appears in every sampled table | Confirmed (sample) | 558 chair, 429 table and 80 LOD records |
| ZTYP-F04 | `assetType` has five enum values from uninitialized to assetless | Confirmed | `0DRP` enum table |
| ZTYP-F05 | The 32-bit `name` and `assetName` fields are `joaat` of the asset name | Confirmed (sample) | Chair and table records |
| ZTYP-F06 | Archetype bounds match the decoded geometry in the asset's local frame | Confirmed (sample) | Chair and table |
| ZTYP-F07 | A fragment archetype resolves through `fragmentAssetName` to a `zft` member drawable | Confirmed (sample) | Chair and table chains |
| ZTYP-F08 | A dictionary archetype resolves through `drawableDictionary64` to a `zdd` | Confirmed (sample) | `n03_e04` LOD table |
| ZTYP-F09 | A dictionary member hash equals `joaat` of the member name | Confirmed (sample) | `n03_e04_001` member |
| ZTYP-F10 | The `n03_e04` LOD table binds 80 of 80 dictionaries to `zdd` names | Confirmed (sample) | Archetype enumeration |
| ZTYP-F11 | LOD binding is carried by the ztyp archetype, not by the zmap entity | Confirmed (sample) | Pair with ZMAP-F14 |
| ZTYP-F12 | A dictionary archetype's own 32-bit name hash is the member key its dictionary stores; 13 placements over 9 dictionaries each selected exactly one member | Confirmed (sample) | `lo_spl` and `sb1` placements; two dictionaries serving 2 and 4 archetypes |
