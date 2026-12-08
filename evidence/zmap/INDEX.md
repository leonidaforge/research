# ZMAP evidence

Findings for placement maps and their world semantics. The specification is
[formats/metadata/zmap](../../formats/metadata/zmap/README.md).

Build `e95020b2`. Paths are relative to the game root; `<GAME_ROOT>` stands
for the private installation directory.

## Samples

| Sample | Locator | Size | What it establishes |
| --- | --- | --- | --- |
| Café map | `levels.rpf` → nested row 79 (`sb1_metadata.rpf`) → row 5, `sb_01_hd_10_45_62` | 129 entities | Entity layout, rotation, archetype resolution |
| Café chair table | `levels.rpf!levels/americas/props/furniture/am_chairs_metadata.rpf` row 0 | 558 archetypes | Chair chain and bounds |
| Café table table | `levels.rpf!levels/americas/props/furniture/am_tables_metadata.rpf` row 0 | 429 archetypes | Table chain and bounds |
| `n02_e03` HD terrain | `levels.rpf!levels/americas/map/terrain/n01_e01_n04_e04/n01_e01_n04_e04_metadata.rpf` row 66 | 64 entities | Tile count, absolute positions |
| `n03_e04` HD terrain | same archive, row 22 | 64 entities | HD tier |
| `n03_e04` LOD terrain | same archive, row 44 | 64 entities | LOD tier and pairing |
| `n03_e04` archetype table | same archive, row 87 | 80 archetypes | LOD dictionary binding |
| `n05_w09` HD terrain | `levels.rpf!levels/americas/map/terrain/n05_w09_n08_w12/n05_w09_n08_w12_metadata.rpf` row 27 | 116 entities | 64 HD tiles plus 52 `_waterveg` |
| `n05` instance map | `levels.rpf!levels/americas/map/terrain/n05_w09_n08_w12/n05_w09_n08_w12_instance_placement.rpf` row 2 | 4 entities, 64 batches | Full entities and grass batches |
| `lo_spl` instance map | `levels.rpf!levels/americas/map/environment/island_01/lo_lowlands/lo_spl/lo_spl_metadata.rpf` row 0 | 2 entities | Zero rotation and scale |
| `sb1` map corpus | `levels.rpf!levels/americas/map/environment/island_01/city/sb1/sb1_metadata.rpf` | 3,132 maps | Flags, content-set names, parent hashes, entity sets |
| Ayoka variants | same archive, rows 2225 (`clean`) and 3057 (`damaged`) | 1 entity each | Clean and damaged content sets |
| Entity-set maps | same archive, rows 931, 1668, 2491, 2907 | 54 set records, 27 names, 123 members | Entity-set layout; split declaration; every member decodes |
| Content change sets | `common.rpf` and the pack archives | 98 documents | File-mount fields; empty `associatedMap`, phases 0, build-variant conditions |
| Map-state templates | `common.rpf!data/mapstatetemplates.meta` | 131 bytes | `MapState__Data__Templates` body is empty |
| Script containers | `pack/story000/story000_script.rpf!levels/americas/script/script_story000_master.rpf` | 745 rows, 151.9 MB inflated | `.zscript` framing and name hash; which set and map hashes the corpus names (see [evidence/zscript](../zscript/INDEX.md)) |

The sample population for the cross-record comparison is 263 entities: 129
café, 4 `n05`, 64 `n03` HD, 64 `n03` LOD and 2 `lo_spl`.

## Findings

| ID | Finding | Method | Confidence | Limits |
| --- | --- | --- | --- | --- |
| ZMAP-F01 | Type-73 `0DRP` object type 122 with root `0xD3593FA6` is a placement map | Binary decode of the root block | Confirmed (sample) | One build; type 73 is a row label |
| ZMAP-F02 | Root record is 1120 bytes with entity, entity-set, parent and extent fields | Binary decode; field offsets | Confirmed (layout) | Field names are candidates |
| ZMAP-F03 | Entity record is 144 bytes with the same offsets on 263 records | Binary decode; cross-sample comparison | Confirmed (sample) | Five maps, one build |
| ZMAP-F04 | Rotation is `(x,y,z,w)`, unit, inverse of the render orientation | Geometry-derived chair back; four-hypothesis OBB test on 36 chairs | Confirmed (sample) | One asset family; 36 rotated instances |
| ZMAP-F05 | Zero quaternion acts as identity | Placement continuity on six records | Probable | Six records; no independent orientation ground truth |
| ZMAP-F06 | `scaleXY`/`scaleZ` compose at the entity; zero acts as default | Sampled scales 0, 1, 1.04668 | Probable | No parent composition test |
| ZMAP-F07 | `parentIndex`/`parentInstance`/`parentDep` do not form a simple tree | HD self-index, repeated LOD parent, café values | Confirmed (sample) | Semantics Unknown |
| ZMAP-F08 | `lodLevel` decodes to `HD`, `LOD`, `ORPHANHD` | Enum table; HD and LOD maps | Confirmed (sample) | Enum meaning in the engine is Probable |
| ZMAP-F09 | HD and LOD maps pair one-to-one in `n03_e04` | 64 HD and 64 LOD entity comparison | Confirmed (sample) | One cell |
| ZMAP-F10 | `PropInstanceList` uses the full entity record; `GrassInstanceList` uses 416-byte batches and 16-byte instances | Binary decode of `n05` and `lo_spl` maps | Confirmed (layout); Unknown (quantization) | No grass instance rendered |
| ZMAP-F11 | Terrain cells use 512 m origins and 64 m tiles; tile count varies | Origins and bounds on `n02_e03`, `n03_e04`, `n05_w09` | Confirmed (sample) | Three cells |
| ZMAP-F12 | Entity positions are absolute; terrain geometry is local to the tile | Position and local-bound comparison | Confirmed (sample) | Three cells |
| ZMAP-F13 | `n05_w09` holds 64 HD tiles plus 52 `_waterveg` placements | Entity enumeration | Confirmed (sample) | One cell |
| ZMAP-F14 | LOD binding is carried by the ztyp archetype, not the zmap | See ZTYP-F08 to ZTYP-F10 | Confirmed (sample) | One cell |
| ZMAP-F15 | Content change sets are file-mount definitions in this build | 98 `CDataFileMgr__ContentChangeSetDef` documents; empty `associatedMap`, phases 0 | Confirmed (sample) | No map/entity add, remove or replace observed |
| ZMAP-F16 | Placement maps live inside nested metadata archives | `levels.rpf` → row 79 → row 5 | Confirmed (sample) | Bounded discovery only |
| ZMAP-F17 | Root composition fields: `flags` at 128, `contentFlags` at 132, `setName` at 124 and 72, `parents` at 88 and 24, `parent` at 104 and 40, three light hashes at 108-116 and 48-64, `override` at 120 | Field table and values on 3,132 maps | Confirmed (layout); Probable (names) | Field names are candidate hashes |
| ZMAP-F18 | `flags` bit 0 is set exactly when `setName` is non-zero | 3,132-map comparison | Confirmed (sample) | One archive |
| ZMAP-F19 | 114 conditional maps form 31 named sets; each set groups the HD, LOD, SLOD, instance and light maps of one variant | Set-name grouping | Confirmed (sample) | One archive; flags were not surveyed in the other archives |
| ZMAP-F20 | Clean, damaged and crime-scene variants are alternative content sets; the data does not encode which set is active | Identical bounds and content; distinct set names; no default names | Probable | Exclusivity inferred, not encoded |
| ZMAP-F21 | Entity-set records are 24 bytes; 54 records cover 27 names and 123 members, all outside the entity array; every member decodes as a placement; `defaultEntitySets` is empty | Four maps; 500-archive scan; member-record decode | Confirmed (sample) | Activation and add-or-replace semantics Unknown |
| ZMAP-F22 | Parent and light-map hashes are map-name hashes; 5,156 parent and 1,344 light references all resolve; `parents64` holds the same names as 64-bit path hashes; no self-reference or cycle | Hash resolution on 3,132 maps; joaat and hash64 comparison | Confirmed (sample) | Entity transforms stay absolute; no transform composition |
| ZMAP-F23 | Content-set names are not map names, and no default set, activation condition or non-empty map-state template exists in the installation | `joaat` of 3,132 names vs 31 set names; 98 change sets; `mapstatetemplates.meta` | Confirmed (negative) | Scripts are not decodable here |
| ZMAP-F24 | A set's names and its members come from different maps: the area map lists all names, tile maps attach the members | Four `sb1` maps: 27 names / 0 members, then 1, 87 and 35 members | Confirmed (sample) | One area |
| ZMAP-F25 | Content change sets carry build-variant conditions and a `MapChange` flag for level-content mounts; no runtime world-state condition or map operation is encoded | 98 documents: `flags` 86 Default / 11 MapChange; `activeChangesetConditions` empty | Confirmed (sample) | Build-time conditions only |
| ZMAP-F26 | Scripts name placement maps directly and name no entity set; two of the 31 content-set name hashes occur once each inside sorted word tables and no operand ties them to an action, so no script is shown to select a set | Any-alignment search of 742 payloads for 31 content-set, 27 entity-set and 7 control map hashes; sorted-table membership test | Confirmed (sample) | A hash does not identify a name; activation Unknown (ZSCR-F07) |
| ZMAP-F27 | A terrain metadata archive groups cells, so a bounded area that crosses a group boundary needs the neighbouring archive; the two archives' tiles meet exactly at the boundary | Two terrain scopes at `2040, 1160, 4.8` radius 200; world-space mesh extents of the loaded scene | Confirmed (sample) | One boundary, east/west; one build |
| ZMAP-F28 | One city metadata archive holds thousands of placement maps (`sb1` 3,132, `sb2` 1,963, `dn` 3,457, `ds` 4,323, `nb` 4,549, `ss` 5,761); selection is per entity, so a map whose bounds reach far outside the requested area still contributes | Archive row counts by type 73; entity enumeration at one query | Confirmed (sample) | Six archives; one build |

## Method notes

- The entity layout comparison used the decoded field table, not a byte
  pattern match. Every sampled record was checked for the same field widths
  at offsets 16, 32, 56, 68, 84, 88, 92, 94, 96, 100, 104, 126 and 127.
- The rotation test derived the chair's local back from its decoded vertices
  and bounds. It did not use a hand-authored axis. The four hypotheses were
  evaluated with the same 36 placements and the same table bounds.
- The terrain origin formula was evaluated against six sampled cells and
  matched each origin without adjustment.
- No unbounded archive scan was run. The nested rows above were reached by
  following known archive entries with a depth cap.

## World-state methods

- The content-set corpus is every type-73 map of `sb1_metadata.rpf`, decoded
  read-only through the composition fields. `flags` and `setName` were
  cross-tabulated on all 3,132 maps; the values are 114/3,018.
- The seven café parent hashes were resolved with the application's built-in
  name table (1,123,788 entries, joaat namespace). Each resolved to exactly one
  map name. The three hashes at offsets 108-116 resolved to the three
  `sb1_metadata_distlodlights_*` maps.
- Entity sets were searched in 500 further metadata archives reached in bounded
  nested traversal of `levels.rpf`; none declares an entity set and none stores
  a default set name.
- The four entity-set maps were decoded and every member record was read from
  its block. All 123 are 144-byte `CEntityDef` records outside the `entities`
  array; each yields an archetype hash and a position. None of those positions
  equals a base-array placement of the same map, no member is shared between
  sets, and `sb1_metadata_hd_0_0_0` declares all 27 names with no members.
- The parent and light-map resolution ran over every decoded map, not a
  sample: 5,156 parent and 1,344 light references were compared against the
  name hash of each map. Every reference matched one map; `parents64` matched
  the 64-bit path hash of the same target name. No self-reference, cycle or
  duplicate map name was found.
- Set names were compared against `joaat` of all 3,132 map names; none matched.
  None of the 31 content-set or 27 entity-set name hashes occurs as a 32-bit
  value in the executable image either, so no hardcoded set dispatch exists.
- The 98 content-change-set documents were found by a name search over 22 root
  and pack archives with complete traversal, then extracted read-only. Every
  `associatedMap` is empty, every phase is 0, every `activeChangesetConditions`
  element is empty, and the non-empty conditions only test build variants and
  script configuration. Eleven documents carry the `MapChange` flag and mount
  level environment, terrain, props or gameshape archives.
- The installation's only map-state document, `mapstatetemplates.meta`, holds
  an empty `MapState__Data__Templates` body.
- The composition comparison used one probe at `1655,1341,5` with radius 30 in
  `sb1_metadata.rpf`: the streamed scope selects 359 placements, the set
  `0x1F4A8613` adds 7 and the set `0xA13709B7` adds 10. The two additions are
  disjoint and every added placement belongs to a map carrying the requested
  set name. `--content all` selects 377, the union of the three scopes.
- Rejected: `flags` bit 1 as a tier marker. `_lod` maps occur with flags 0, 2
  and 3, so bit 1 is not a tier predicate in this build. Rejected: content
  change sets as entity-level composition; no document carries a map or entity
  operation.
- The script search used every byte alignment, not 4-byte alignment only, over
  the 742 extracted payloads. Seven map-name hashes serve as the positive
  control: 24 occurrences on ten payloads. Two content-set name hashes occur,
  both in `0xE8BBB61C255327B4.zscript` and both as members of sorted 32-bit
  tables; no entity-set hash occurs. All 24 map-name occurrences lie outside
  those tables, so the two channels differ in the sample.

## Open questions

- which content set a running game has active, and the script conditions that
  select it;
- whether entity-set activation adds members, replaces array entries, or both;
- the name strings behind content-set and entity-set names;
- the `.zscript` instruction encoding, which would show whether the two
  content-set hashes are operands or table members only;
- grass instance quantization and packed orientation;
- the engine LOD switch rule;
- lighting and material semantics of an entity.
