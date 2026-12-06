# Research policy

This document sets the method and the publication limits for this repository. It is not legal advice. Contributors are responsible for complying with the law and the license terms that apply to them.

## Scope and ownership

This section is the authoritative statement of what belongs in this repository and in its sibling repositories.

| Repository | Owns |
| ---------- | ---- |
| `research` | General technical foundations of GTA VI and RAGE: binary layouts, containers, resource structures, serialization, compression, cryptography, hashing algorithms, executable behavior and engine mechanisms, and the evidence and reproducible experiments that establish them |
| `leonida-forge` | Generic readers, writers, decoders, renderers, CLI and desktop functionality, implementation architecture, capabilities, limitations and tests |
| `exporter` | Specific game content: file and archive locations, domain-specific metadata schemas, identifiers, field semantics and mappings, entity relationships, discovery and extraction rules, content counts, preview orchestration, export schemas and processing |
| `website` | Import, persistence, APIs, publication, presentation, filtering and website-specific architecture |

This repository publishes findings about the game. It does not publish the design of our software and it is not a game-content catalog.

- A finding MUST describe the researched subject. A statement about the behaviour of a tool we wrote is application documentation and belongs to the repository that owns that tool.
- Distinguish the generic serialization structure from the meaning and location of specific game-content fields. A 0DRP record layout belongs here; the identifiers and fields used to locate vehicle handling data belong in `exporter`. A generic skeleton record layout and a demonstrated transform mechanism belong here; specific vehicle bone names, hashes, asset associations and wheel positions belong in `exporter`.
- Concrete content MAY remain here when it is necessary to prove, illustrate or reproduce a general technical finding. It MUST NOT turn the repository into a catalog of entities, and the authoritative domain mapping belongs in `exporter`.
- A tool MAY be named, with its version, when it produced evidence. Reproduction commands and measurement limits are methodological. Module layout, class names, CLI design, caching, performance and feature support are not.
- Research capability and application capability are separate subjects with separate owners. Neither implies the other: an unsupported application feature does not make a game format unknown, and a supported one does not make it understood.
- Do not duplicate an authoritative description across repositories. State the fact once and link. An exporter document links to the generic format specification instead of copying it.
- When one assignment covers research and implementation, each repository documents only the side it owns and links to the other.
- A superseded interpretation leaves the specification and is recorded in the subject's research history. A retired finding ID stays in the evidence index and is marked retired. IDs are never deleted, reused or renumbered.

## Git and integration

- Work on a dedicated branch in an isolated worktree. Do not edit another workstream's worktree.
- Keep history linear. Merge commits are prohibited.
- Never merge `main` into a feature branch; rebase onto it.
- Integrate only by fast-forward after explicit maintainer approval. Do not push without approval.
- Do not rewrite shared history or force-push without explicit authorization.

## Inputs

- Analyze only material you can lawfully access.
- All analysis of game files and executables is read-only. Nothing is written to, renamed or deleted in a game installation.
- Proprietary inputs stay outside this repository: executables, archives, extracted assets, decompiler databases, analysis caches.
- What gets published is original work about those inputs: structural descriptions, formulas, field tables, addresses, confidence assessments and original tools.

## Confidence levels

Every significant claim carries one of these labels.

| Level           | Meaning                                                                                                                   |
| --------------- | ------------------------------------------------------------------------------------------------------------------------- |
| **Confirmed**   | Directly supported by verified observations, such as decompiled control flow, disassembly or data checked against samples |
| **Probable**    | Strong evidence, but not fully demonstrated                                                                               |
| **Speculative** | A plausible hypothesis that needs further investigation                                                                   |
| **Rejected**    | Contradicted by reliable evidence                                                                                         |
| **Unknown**     | Not sufficiently investigated                                                                                             |

A confirmed mechanism can still have field meanings that are only probable. State the level for each part separately. Confidence is not derived from the evidence type defined in [Evidence types](#evidence-types).

Names such as "value pool" or "file-object tag" are descriptive labels chosen by researchers. They are not recovered symbol names unless a document says so with evidence.

## Evidence quality

- Decompiler output is an interpretation. Check it against disassembly, data access patterns and independent observations where possible.
- Byte-pattern scans and string hits are leads, not proof of a call graph or an algorithm.
- Observations from real data, such as layout arithmetic checked against archives, have to state what was checked and what was not.
- Similarity to RPF7 or RPF8 is a comparison, not evidence that GTA VI behaves the same way.

## Evidence types

New and revised findings MUST record one or more evidence types from this table. Existing rows MAY keep their method name until the row is next edited, then add the type. Evidence type and confidence are separate axes: a finding can be a direct observation and still leave its meaning unknown.

| Type           | Meaning                                                                                                                                                                  |
| -------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `BINARY`       | Direct observation of archive or payload bytes: offsets, widths, counts and structural relations                                                                         |
| `STATIC_CODE`  | Analysis of the identified executable: disassembly, decompilation, symbolic execution and data read from its image. Observed behavior is separated from inferred purpose |
| `RUNTIME`      | Observed behavior of a running build. Records the build SHA-256 only                                                                                                     |
| `CROSS_SAMPLE` | A property validated across distinct samples. The public record states the sample count and the selection rule; exclusions MAY be described without paths                |
| `HISTORICAL`   | Comparison with an earlier RAGE format or engine version. It generates hypotheses and is not proof of GTA VI behavior                                                    |
| `SYNTHETIC`    | Independently constructed fixtures. They validate repository tool or model behavior and do not prove native format semantics                                             |

The index `Evidence` column records the specific method, such as "Header data", "Payload data", "Decompilation" or "Byte search". Methods map to types as follows.

| Method                                                                                              | Type                                                            |
| --------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| `header`, `payload`, `archive data`, `scan`, `byte search`, `metadata scan`                           | `BINARY`                                                        |
| `tool output`, `consistency check`                                                                  | `BINARY` for the bytes observed; `CROSS_SAMPLE` when a property is compared across rows          |
| `executable data`, `disassembly`, `decompilation`, `symbolic execution`, `read-only implementation` | `STATIC_CODE`                                                   |
| `data analysis` on one sample                                                                       | `BINARY`                                                        |
| `data analysis` or `constructive algebra` across samples                                            | `CROSS_SAMPLE`                                                  |
| `synthetic test`                                                                                    | `SYNTHETIC`, plus the type of every real component it exercises |
| Observation produced by a script                                                                    | The type of the observation, not the script                     |

Executable image bytes are `STATIC_CODE`, never `BINARY`.

Rules:

- `BINARY` evidence may establish offsets, widths, counts and structural relationships. Repeated binary observations do not establish semantic meaning.
- `HISTORICAL` similarity MUST be labelled **Speculative** or **Probable** unless supported by GTA VI evidence of another type. Two `HISTORICAL` sources MUST NOT corroborate each other, and an earlier-format document is not independent support for another `HISTORICAL` claim.
- `SYNTHETIC` fixtures MUST NOT be the only support for a claim about how the game executable behaves. A test that combines synthetic inputs with a real component is recorded as several types, not as `SYNTHETIC` alone.
- `STATIC_CODE` findings MUST distinguish behavior that was read from purpose that was inferred.
- A claim that depends on several evidence types lists them in the evidence index.

Synthetic fixtures and synthetic test vectors are permitted research. Tests MUST NOT contain game files or data extracted from them.

## Build-specific findings

Addresses only apply to the executable they came from. Every finding that depends on a specific code location records the executable SHA-256, the image base and the RVA. `RUNTIME` findings record the executable SHA-256 only and do not invent an RVA. Format documents describe behavior. They cite build catalog entries and do not embed addresses.

## Uncertain and corrected interpretations

- Unknown fields stay in the tables and are marked **Unknown**.
- When sources conflict, document the better-supported interpretation, and record the conflict if it remains open.
- Corrected interpretations leave the specification. The research history keeps one entry per meaningful correction.

## Cryptographic research

Cryptographic research may describe algorithms, format structures, initialization and validation contracts, and the general key-provider architecture. This supports open-source interoperability and generic recognition of compatible data in a user-provided executable.

### Permitted public research

- Algorithms and mathematical descriptions, including synthetic test vectors and original tests.
- File-format structures, metadata semantics, descriptor layouts and selection behavior.
- Cryptographic initialization, validation and failure contracts.
- General key-provider architecture, record layouts and provider-selection behavior.
- Generic structural recognition methods, validators and format constants.
- Build-specific addresses for ordinary format-processing functions, including cipher block operations, signature verification and parser code.
- Publicly reproducible, nonsecret analysis.

### Kept out of this repository

- Actual cryptographic key material or encoded secret states, and dumps derived from them.
- Proprietary executable bytes and extracted secret tables.
- Direct addresses or RVAs that point to embedded key-material storage.
- Direct maps from executable-specific cryptographic key identifiers to key-material locations.
- Key-material fingerprints or hashes used primarily to identify stored secrets.
- Private extraction reports and executable-derived secret-state dumps.
- Machine-specific paths, configurations and local analysis artifacts.
- Long decompiler listings or copied proprietary code.

### Distinctions

- The word `key` is not by itself a secret. RPF9 schema field keys, name hashes, archive identifiers and metadata keys are ordinary format data and may be documented.
- A generic recognition algorithm is publishable even if it can locate compatible state in a user-provided executable. What stays private is a ready-made address map or extraction report for one build's secret storage.
- Build-specific addresses of ordinary processing functions are publishable. Addresses of key-material storage are not.
- Concrete executable-specific cryptographic key identifiers may be described only as part of general selection behavior. They MUST NOT be published together with a key-material location or a direct identifier-to-location mapping.
- A public recognizer cannot promise to conceal how it works. Secrecy through code obfuscation is not a goal. The goal is to avoid distributing proprietary material and unnecessarily convenient build-specific key-location references.

Public research MUST remain compatible with automatic local recognition. It MUST NOT require a mandatory private build profile or a manually entered key-storage address. A recognizer may use generic structural checks against a user-provided executable, MUST verify build compatibility, and MUST fail explicitly when no compatible state is found. Published tools MUST NOT bundle key material, require an external key service or transmit key material over a network.

### Evidence and reproducibility

Every public finding states one of these:

| Label                          | Meaning                                                                                                                                  |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- |
| **Publicly reproducible**      | Checkable from this repository and synthetic inputs alone                                                                                |
| **Private-evidence supported** | Verified against restricted local evidence; the public text states the conclusion and the dependency without the locator or secret bytes |
| **Not demonstrated**           | A hypothesis or an incomplete result                                                                                                     |

Private-evidence findings may cite stable opaque evidence IDs. They MUST NOT be described as independently reproducible from this repository alone. The repository does not include the private locators or secret state needed to repeat them.

This section supersedes older blanket exclusions of descriptor values and key identifiers. Descriptor structure and selection behavior are publishable. Direct key-material locators and concrete key-identifier-to-location maps are not.

## Publication-safe artifacts

Published material MUST NOT contain:

- game files, executable bytes or extracted assets,
- decompiled function bodies or long disassembly listings (short formulas and a few instructions that support a claim are acceptable),
- per-archive data dumps (aggregate observations such as value ranges are acceptable),
- private absolute paths, user names or machine-specific configuration,
- code from external projects whose license does not allow reuse.

If it is unclear whether something is safe to publish, leave it out and raise it in the pull request.

## Name and hash mappings

A factual mapping between a format's documented name hash and a candidate
filename is not a payload copy. Publishing such mappings supports
interoperability and is permitted when each record is:

- hash-validated with the published algorithm and namespace;
- accompanied by its provenance at the level required for the finding;
- marked as a candidate unless the original name is independently established;
- free of private paths, user names, credentials and cryptographic material.

A published LUT file is mapping data only. It MUST NOT be used
to publish bulk extracted strings, readable payload text, executable byte
ranges or unrelated embedded data. A 32-bit match is weaker than a 64-bit one
and MUST NOT be presented as proof of original identity. Different names for
one hash stay separate and ambiguous; the format does not pick a winner.

When a discovered mapping's provenance raises a licensing or publication
concern, keep it in local analysis and report the concern instead of publishing
it. A mapping that is safe to publish does not make the payload it came from
safe to publish.

## Tools and fixtures

Tools in `tools/` are original work under the repository license. They read inputs read-only, take paths as arguments and write outputs outside the input directories. Tests use synthetic data built by the tests or committed as small authored fixtures.

## External references

Third-party projects, such as tools for earlier RAGE formats, are read-only references unless their license permits reuse. Comparing architecture with them is fine. Their source, embedded keys and data are not copied. When a comparison relies on a third-party source, attribute it and treat it as a comparison, not as evidence about GTA VI.

### BCPack constant exception

For the BCPack decoder, the project owner authorizes lawfully usable externally derived format constants, including probability tables, codebooks, endpoint presets, dictionaries, index histories, control tables and similar fixed magic values. Their independent derivation and independent native bit-exact validation may be deferred. Record them as authorized magic values, not as independently established format knowledge. Comparison agreement with another decoder is not native proof.

The exception covers fixed constants only. It does not authorize copying or directly porting external source code, incorporating game data, inventing table entries, accepting unverified algorithmic rules, or ignoring applicable license terms. Algorithmic rules remain subject to independent verification through native data, executable evidence or reproducible tests. Mandatory legal notices belong in the application's notice file and are not research citations.
