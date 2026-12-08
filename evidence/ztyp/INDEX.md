# ZTYP evidence

Findings for archetype tables and their asset chains. The specification is
[formats/metadata/ztyp](../../formats/metadata/ztyp/README.md).

Build `e95020b2`. Paths are relative to the game root.

## Samples

| Sample | Locator | Records | What it establishes |
| --- | --- | --- | --- |
| Chair table | `levels.rpf!levels/americas/props/furniture/am_chairs_metadata.rpf` row 0 | 558 | Chair record 413, fragment chain, bounds |
| Table table | `levels.rpf!levels/americas/props/furniture/am_tables_metadata.rpf` row 0 | 429 | Table record 40, fragment chain, bounds |
| `n03_e04` table | `levels.rpf!levels/americas/map/terrain/n01_e01_n04_e04/n01_e01_n04_e04_metadata.rpf` row 87 | 80 | Dictionary and LOD binding |
| `lo_spl` placements | `levels.rpf!levels/americas/map/environment/island_01/lo_lowlands/lo_spl/lo_spl_metadata.rpf`, `-1631.57, 3979.15, 37.97`, radius 200 | 12 dictionary entities | Member selection by archetype name hash |
| `sb1` placement | `levels.rpf!levels/americas/map/environment/island_01/city/sb1/sb1_metadata.rpf`, `1890, 1160, 4.8`, radius 40 | 1 dictionary entity | Member selection, declared page split |

## Findings

| ID | Finding | Method | Confidence | Limits |
| --- | --- | --- | --- | --- |
| ZTYP-F01 | Type-74 `0DRP` object type 122 with root `0xD98BB561` is an archetype table | Binary decode of the root block | Confirmed (sample) | One build; type 74 is a row label |
| ZTYP-F02 | Root record is 80 bytes and carries the archetype array | Binary decode; field offsets | Confirmed (layout) | Field names are candidates |
| ZTYP-F03 | Archetype record is 184 bytes; the layout repeats on 558, 429 and 80 records | Binary decode; cross-table comparison | Confirmed (sample) | Three tables |
| ZTYP-F04 | `assetType` has five values: uninitialized, fragment, drawable, drawable dictionary, assetless | `0DRP` enum table | Confirmed | Enum names from the name table |
| ZTYP-F05 | 32-bit `name` and `assetName` are `joaat` of the asset name | Chair and table values against the name table | Confirmed (sample) | Two assets |
| ZTYP-F06 | Archetype bounds match decoded geometry in the asset's local frame | Chair and table bound comparison | Confirmed (sample) | Two assets |
| ZTYP-F07 | Fragment archetypes resolve through `fragmentAssetName` to a `zft` member drawable | Chair and table chain | Confirmed (sample) | Two assets |
| ZTYP-F08 | Dictionary archetypes resolve through `drawableDictionary64` to a `zdd` | `n03_e04` LOD table | Confirmed (sample) | One cell |
| ZTYP-F09 | A dictionary member hash equals `joaat` of the member name | `n03_e04_001` member | Confirmed (sample) | One member |
| ZTYP-F10 | `n03_e04` binds 80 of 80 dictionaries to `zdd` names | Archetype enumeration | Confirmed (sample) | One cell |
| ZTYP-F11 | LOD binding is carried by the archetype, not by the zmap entity | Pair with ZMAP-F14 | Confirmed (sample) | One cell |
| ZTYP-F12 | A dictionary archetype's 32-bit name hash is the member key its dictionary stores; 13 placements over nine dictionaries each selected exactly one member | Dictionary key-table lookup per placement; two dictionaries serve 2 and 4 archetypes | Confirmed (sample) | Two scopes; one build |

## Resolution audit

An earlier note called the `n03_e04` LOD binding unresolved. The error was a
row mix-up: row 73 is a zmap, row 87 is the ztyp. Decoding row 87 yields 80
`CBaseArchetypeDef` records, all of type `ASSET_TYPE_DRAWABLEDICTIONARY`;
every dictionary hash matches a `zdd` entry. The correction is recorded here
so the earlier conclusion is not carried forward.

## Open questions

- meanings of `loadFlags`, `specialAttribute`, `flags`, `avoidanceflags`,
  `hdTextureDist`, `guid`, `id` and `mapEntityFactoryType`;
- texture dictionary composition;
- dependency loading;
- what the engine does when an archetype names a member key its dictionary does
  not store.
