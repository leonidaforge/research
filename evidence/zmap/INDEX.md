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
| ZMAP-F15 | Changeset and update-graph composition is not decoded | No decoded changeset | Unknown | Not investigated |
| ZMAP-F16 | Placement maps live inside nested metadata archives | `levels.rpf` → row 79 → row 5 | Confirmed (sample) | Bounded discovery only |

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

## Open questions

- parent and entity-set composition;
- grass instance quantization and packed orientation;
- changeset selection and runtime world state;
- the engine LOD switch rule;
- lighting and material semantics of an entity.
