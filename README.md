# Leonida Forge Research

Technical research into GTA VI file formats, cryptographic architecture and engine internals.

This repository records what is known about the game and its technology, how it is known, and what is still open. It is independent of any tool: a reader needs no application to use it.

Documentation of [Leonida Forge](https://github.com/leonidaforge/leonida-forge) itself, including architecture, CLI and desktop behaviour, viewers, performance and application capability, lives in that repository. This repository does not describe our software as a research subject.

## Scope

- GTA VI only. The behavior of earlier RAGE formats such as RPF7 and RPF8 is not assumed to carry over.
- Format specifications, cryptographic architecture, engine mechanisms and build-specific executable observations each have their own section. See [STRUCTURE.md](STRUCTURE.md).
- Every significant claim carries a confidence level and links to its evidence.

## Research status

| Subject                         | Status                                                                                                                                                                                                                                                                                                                                                     | Entry point                                                                                                               |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| RPF9 header and metadata layout | Layout and region boundaries established through static analysis                                                                                                                                                                                                                                                                                           | [formats/containers/rpf9](formats/containers/rpf9/README.md)                                                              |
| RPF9 columnar schema            | Cell addressing confirmed. Most column identities unknown                                                                                                                                                                                                                                                                                                  | [schema.md](formats/containers/rpf9/schema.md)                                                                            |
| RPF9 entries and names          | Entry IDs, location records and name lookup confirmed. Native rows list and extract after metadata authentication. The published name candidates and the structured content references resolve 5,268 of the 6,534 rows of the 22 root archives; per-row coverage of the nested archives is not measured. The observed types 0, 11, 14 and 255 are assigned to a key class. Most type meanings and the extensions of types 11 and 14 remain unknown                                                                                                                        | [entries.md](formats/containers/rpf9/entries.md), [names.md](formats/containers/rpf9/names.md)                             |
| RPF9 payloads                   | Engine read path partly traced. Encoding-2 framing surveyed on 48,087 rows: 48,086 from 1,268 nested archives and one top-level row, with 16-byte stored prefix, zlib and copy chunks and part counts; trailer bounds measured on 1,440 archives. The payload transform's range and counter are established and all 1,398 transformed entries decode       | [payloads.md](formats/containers/rpf9/payloads.md), [payload-transform.md](formats/containers/rpf9/payload-transform.md)  |
| RAGE resource serialization     | Page map, pointer encoding and page grouping observed in payload data. Every declared page, including raw pages, is consumed in reconstruction, with the missing-page counterexample retained; the 0DRP root fields and the 16-byte records behind `+0x38` were read on samples, with their meanings Unknown. Engine allocation and validation are not traced | [formats/resources](formats/resources/README.md)                                                                          |
| RPF9 cryptography               | Encoded AES-256 decryption and RSA signature scheme confirmed. Registry, descriptor and fixed-table recognition verified for e95020b2; step 1 decrypts all 22 tested archives and their metadata signatures verify. Payload contents stay unauthenticated; cross-build behavior open                                                                       | [cryptography/rpf9](cryptography/rpf9/README.md)                                                                          |
| Drawables                       | Header, LOD/model chain, geometry layout, position/normal/UV/tangent streams, meshlet triangles and material texture references decoded on two sampled rows. Embedded and external `.ttpf` textures resolve by exact 64-bit key; shader semantics remain open                                                                                              | [formats/resources/drawables](formats/resources/drawables/README.md)                                                      |
| Fragments                       | Root header and the single member drawable at `+0x18` read on 7,311 of the 55,488 census entries, across 28 archives; a member references a skeleton, a list and a shader group, and a multi-part object's parts are models of that drawable, already positioned                                                                                           | [formats/resources/fragments](formats/resources/fragments/README.md)                                                      |
| Drawable dictionaries           | Root, sorted `u32` name-hash array and parallel `u64` member-pointer array verified on all 8,209 type-4 rows of 53 nested archives; 12,480 members, each hash equal to `joaat` of the member name without its extension, member counts from 1 to 108                                                                                                       | [formats/resources/drawable-dictionaries](formats/resources/drawable-dictionaries/README.md)                              |
| Skeletons                        | Header, 0x50-byte bone records, hierarchy, composed local transforms and inverse-bind validation established on 3,138 skeletons of two nested archives; quaternion and composition conventions confirmed against two stored matrix arrays; geometry influences (two four-byte streams) validated on all 3,425 highest-LOD geometries. No placement transform is applied, and the authored vertices match the declared per-geometry boxes on the sampled resources | [formats/resources/skeletons](formats/resources/skeletons/README.md) |
| World placement (ZMAP)          | Type-73 `0DRP` maps decoded on five sampled maps and 263 entity records. Entity layout, absolute position, `xyzw` inverse rotation, LOD tier pairing, terrain origins, nested discovery, content-set names, conditional maps, entity-set membership, parent and light-map references established. Active-set selection, entity-set activation, change-set runtime effects and grass quantization remain Unknown                                                                                                                                    | [formats/metadata/zmap](formats/metadata/zmap/README.md)                                                                  |
| World archetypes (ZTYP)         | Type-74 `0DRP` tables decoded on chair, table and LOD samples. Root and 184-byte archetype layout, five asset types, fragment and dictionary chains, 80 of 80 LOD dictionaries bound and archetype bounds match decoded geometry. Most field meanings and load behaviour remain Unknown                                                                                                                                  | [formats/metadata/ztyp](formats/metadata/ztyp/README.md)                                                                  |
| Timecycle XML                   | Weather index lists 25 weather files and 2 weather cycles; one sampled cycle has 2 regions, 1,142 parameters and 13 values. Constant sun and moon overrides established. Keyframe times, weather selection, modification semantics and shader mapping remain Unknown                                                                                                                                               | [formats/metadata/timecycle](formats/metadata/timecycle/README.md)                                                        |
| RDS5 containers                 | Header, records, entry field ranges, block catalogue and eight storage classes known. zlib and stored classes decode; six classes are platform block-decompression modes for BC1, BC3, BC4, BC5, BC6H and BC7, all reconstructed by the application under the authorized constants exception. Lane framing is confirmed natively and the 705-record new-family sweep matches the isolated comparison decoder. Independent derivation of the constants remains open. Sampled formats 28, 65, 71/72, 80, 98 and 99 decode; format 65 is linear one-byte A8_UNORM | [formats/containers/rds5](formats/containers/rds5/README.md)                                                              |

Native RPF9 table-of-contents listing works after metadata authentication. Stored, chunked and payload-transformed payloads extract; names remain hashes. Limits are in the [RPF9 overview](formats/containers/rpf9/README.md#limits-of-native-toc-extraction).

The 178 terminal copy-chunk classifications in the payload row are Probable, not established: every observed candidate had zero padding, and the padded case is covered only by a synthetic fixture.

## Navigating the repository

- [formats/](formats/README.md): binary structures and parsing rules.
- [cryptography/](cryptography/README.md): cipher selection, processing spans, integrity.
- [engine/](engine/README.md): runtime mechanisms shared by several formats.
- [builds/](builds/README.md): function addresses and object layouts tied to one executable.
- [evidence/](evidence/README.md): sources, finding index and research history.
- [tools/](tools/README.md): requirements for research tools.

## Confirmed and open findings

Specifications use five confidence levels, defined in [RESEARCH-POLICY.md](RESEARCH-POLICY.md#confidence-levels). A **Confirmed** statement is directly supported by code or data. **Probable** and **Speculative** statements are interpretations and say so. Fields nobody has explained are marked **Unknown** in the tables rather than left out. Interpretations that turned out wrong are kept out of the specifications and recorded in the [research history](evidence/rpf9/research-history.md).

## Why there is no game data here

The repository holds original descriptions, formulas and tools only. It contains no game executables, archives, extracted assets, cryptographic key material or decompiled code, and it stores no name lookup tables: those are application data and live in the Leonida Forge repository. Most findings can be checked from the documents and synthetic tests. Findings that depend on restricted private evidence say so and are not independently reproducible from this repository alone. The license below covers the project's own contributions. It grants no rights to Rockstar Games or Take-Two Interactive material. See [RESEARCH-POLICY.md](RESEARCH-POLICY.md).

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).

Questions, help and development discussion happen in the [Leonida Forge Discord](https://discord.gg/PJgVZCuWGf).

## AI Contributions

**AI-enabled, not AI-driven.**

We welcome the use of AI as a development tool, but contributors are expected to understand, review, and take responsibility for their work.

AI-generated code is not inherently a problem. Unreviewed, untested, or poorly understood code is.

- Understand the code you submit and be able to explain your changes.
- Review and test AI-assisted contributions before submitting them.
- Follow existing conventions instead of introducing unnecessary abstractions, boilerplate, or documentation.
- Keep pull requests focused, maintainable, and backed by actual effort.

Low-effort, AI-generated pull requests submitted without meaningful human review or validation will be rejected.

**AI can assist your work. It should not replace your judgment.**

## License

Leonida Forge is licensed under the GNU General Public License v3.0 or later (`GPL-3.0-or-later`). See [LICENSE.md](LICENSE.md).

## Disclaimer

Leonida Forge is an independent, unofficial community project and is not affiliated with or endorsed by Rockstar Games or Take-Two Interactive.

Grand Theft Auto and related trademarks belong to their respective owners.
