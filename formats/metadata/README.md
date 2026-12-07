# Metadata

Structured data encodings, such as schema-driven documents or serialized records. Each format has its own directory.

| Format                 | Identification    | Status                                                                 |
| ---------------------- | ----------------- | ---------------------------------------------------------------------- |
| [0DRP resource](odrp/README.md) | ASCII `0DRP` at system `+0x10` | Header, schema tables, blocks, references and observed value forms known; field meanings unknown |
| [ZMAP placement](zmap/README.md) | `0DRP` object type 122, root `0xD3593FA6` (`CMapData`) | Root and 144-byte entity layout, absolute transforms, LOD tier pairing, terrain composition, nested discovery, content-set names, entity-set membership and parent/light-map references known; active-set selection, entity-set activation and grass semantics unknown |
| [ZTYP archetypes](ztyp/README.md) | `0DRP` object type 122, root `0xD98BB561` (`CMapTypes`) | Root and 184-byte archetype layout, asset types, fragment and dictionary chains and LOD binding known; most field meanings unknown |
| [PMAP](pmap/README.md) | ASCII `PSIN` at 0, first section `PMAP` | Type table, instance records, value forms, name table and identifier sections decoded; field meanings unknown |
| [RBF0](rbf0/README.md) | ASCII `RBF0` at 0 | Header, object body, field dictionary and observed value forms known |
| [PSIN `LSCH`](psin/README.md) | ASCII `PSIN` at 0, first section `LSCH` | Schema, instance blocks, references, arrays, maps and enums decoded; field meanings unknown |
| [Timecycle XML](timecycle/README.md) | XML `timecycle_keyframe_data` version 2; `weather.xml` index | XML structure, weather list and one sampled cycle known; keyframe times, selection and shader mapping unknown |

The identifier hashes these formats share are in
[identifiers.md](identifiers.md): the case-sensitive hash, the positions that
carry a name, the identifier population of `data.rpf` and the coverage outside
text reaches.

The `PSIN` framing for both of its families is documented under [unknown/psin](../unknown/psin/README.md).
