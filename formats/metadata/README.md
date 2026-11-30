# Metadata

Structured data encodings, such as schema-driven documents or serialized records. Each format has its own directory.

| Format                 | Identification    | Status                                                                 |
| ---------------------- | ----------------- | ---------------------------------------------------------------------- |
| [0DRP resource](odrp/README.md) | ASCII `0DRP` at system `+0x10` | Header, schema tables, blocks, references and observed value forms known; field meanings unknown |
| [PMAP](pmap/README.md) | ASCII `PSIN` at 0, first section `PMAP` | Type table, instance records, value forms, name table and identifier sections decoded; field meanings unknown |
| [RBF0](rbf0/README.md) | ASCII `RBF0` at 0 | Header, object body, field dictionary and observed value forms known |
| [PSIN `LSCH`](psin/README.md) | ASCII `PSIN` at 0, first section `LSCH` | Schema, instance blocks, references, arrays, maps and enums decoded; field meanings unknown |

The identifier hashes these formats share are in
[identifiers.md](identifiers.md): the case-sensitive hash, the positions that
carry a name, the identifier population of `data.rpf` and the coverage outside
text reaches.

The `PSIN` framing for both of its families is documented under [unknown/psin](../unknown/psin/README.md).
