# Metadata identifiers

Structures, fields, enumerations and enumeration members in a decoded metadata document are 32-bit hashes. This file records what is established about those hashes: the algorithm, the domain they belong to, which stored positions are name-bearing, and how far outside strings get when they are offered as candidate preimages.

Numbers as of 2026-11-29. Confidence is **confirmed**, **inferred** or **unknown**, in the sense the rest of this repository uses.

## Status

| Part | Status |
| ---- | ------ |
| Algorithm: case-sensitive Jenkins one-at-a-time | Confirmed (IDENT-D01) |
| The domain is not the archive path hash | Confirmed (IDENT-D02) |
| Name-bearing positions | Confirmed (IDENT-D03) |
| Positions that are **not** names | Confirmed (IDENT-D04) |
| Generated helper names are ordinals, not hashes | Confirmed (IDENT-D05) |
| Identifier population of `data.rpf` | Confirmed, exhaustive for one root (IDENT-D06, IDENT-D10) |
| A decoded payload's own text | Unknown for every identifier (IDENT-D09) |
| Field meanings | Unknown |

## IDENT-D01 — the hash

`PSIN` and `0DRP` store a structure, field, enumeration or member name as

```text
h = 0
for each byte b of the name as written, up to a NUL:
    h = h + b
    h = h + (h << 10)
    h = h ^ (h >> 6)
h = h + (h << 3)
h = h ^ (h >> 11)
h = h + (h << 15)
```

Case is significant and no normalization is applied. Verified vectors, each reproduced on decoded documents: `Key` `0x6098A50E`, `Item` `0x063FA3F2`, `Position` `0x0C928991`, `Flags` `0x4B621302`, `CMloRoomDef` `0x0B1811F1`. `Position` and `position` hash differently.

This is the same function PSIN-D12 established for fields and structures, now confirmed on the enumeration and member tables too: the same value appears in the enumeration table's name position and in the auxiliary word of a field whose type code is `0x60`, `0x62` or `0x65`.

## IDENT-D02 — the domain

The RPF9 name hashes fold ASCII upper case to lower case and `\` to `/` before hashing, because archive paths are matched case-insensitively. A metadata identifier is not folded. The two domains therefore map some spellings to different values and other spellings to the same one:

| Domain | Folded | Width | `Position` |
| ------ | ------ | ----- | ---------- |
| Metadata identifier | No | 32-bit | `0x0C928991` |
| Archive path key | Yes | 32-bit | a different value |

A 32-bit word is never reinterpreted across the two. The archive-side LUT files (`rpf9-key32.lut`, `rpf9-hash64.lut`) are not metadata name tables and are read as candidate text only, never as a namespace of identifiers.

## IDENT-D03 — name-bearing positions

| Position | Category |
| -------- | -------- |
| `LSCH` structure record, `+0x00` | structure |
| `LSCH` field record, `+0x00`, when it is not the `0x100` element descriptor | field |
| `LENM` enum record, `+0x00` | enumeration |
| `LENM` value record, `+0x08` | enumeration member |
| A field's auxiliary word, when the field's type code is `0x05` and that structure is defined once by the same document | structure reference |
| The same, for type codes `0x60`, `0x62` and `0x65`, when the enumeration is defined once by the same document | enumeration reference |

A reference counts only when it binds, and only when the target is defined exactly once: both decoders resolve a target with a uniqueness rule, so a name a document defines twice is not a target. The measured population therefore reports references only where the decoder would follow them.

`0DRP` uses the same tables and the same type codes, so the same six positions apply to it with no change.

## IDENT-D04 — positions that are not names

These are 32-bit words the decoder reads and none of them is established as a name:

- a structure's `+0x04` word (the "signature") and an enumeration's `+0x04` word;
- a `Hash32` pool element: a value hash, of no established kind;
- a type word's low half (a type code) and high half (a qualifier);
- an inline array's element count;
- a stored array's auxiliary word, which the decoder does not read: an array names its element descriptor in the type word's qualifier;
- a map descriptor's auxiliary word, which holds two 16-bit descriptor indices;
- the `0x100` element-descriptor name.

No candidate text promotes any of these into an identifier. The identity a document stores is what the decoder establishes, and a hash match is not evidence of meaning.

## IDENT-D05 — generated helper names

A structure the container synthesises for an array or map element is **numbered**, not hashed. Across 34,004 observations in `data.rpf` the numbers occupy `0x100`–`0x120`, contiguous from `0x100`. The lowest hashed identifier in the same population is `0x00013DFA`.

So the observed population separates the two cleanly: every numbered name is at or below `0x120` and every hash is at or above `0x13DFA`. The measured range is recorded with the population rather than assumed, and no identifier in the population falls between them.

## IDENT-D06 — the population

`data.rpf`, entered recursively, every row of every declared type:

| Fact | Value |
| ---- | ----- |
| Archives opened | 42 |
| Rows examined | 23,075 |
| Rows whose payload carries no metadata signature | 3,272 |
| `PSIN` payloads | 2,573 |
| `RBF0` payloads | 1,462 |
| `0DRP` payloads | 15,768 |
| `PSIN` documents decoded | 2,517 |
| `RBF0` documents decoded | 1,462 |
| `0DRP` documents decoded | 15,768 |
| Distinct identifiers | 64,438 |
| Identifier occurrences | 933,330 |
| Numbered helper names observed | 34,004 |

Per category, distinct identifiers and occurrences:

| Category | Distinct | Occurrences |
| -------- | -------: | ----------: |
| field | 31,553 | 413,284 |
| enumeration member | 24,387 | 332,298 |
| structure | 7,497 | 84,002 |
| structure reference | 2,516 | 49,017 |
| enumeration | 1,402 | 19,838 |
| enumeration reference | 1,349 | 34,891 |

A distinct value can appear in more than one category, so the categories do not sum to the total.

## IDENT-D10 — why 2,573 and not 2,225

An earlier pass over the same root counted 2,573 `PSIN`, 1,462 `RBF0` and 15,768 `0DRP` resources. A later pass that selected rows by declared type found 2,225 `PSIN` documents and 1,419 `RBF0` documents.

Both numbers are right about different populations.

- 335 rows hold a metadata resource and declare a type the second pass did not select. They are also stored behind the payload transform, so their contents are only readable through the provider stream.
- The second pass therefore never opened them, and no decode failure was involved.
- Reading every row and transforming where required reproduces 2,573 `PSIN` and 1,462 `RBF0` exactly.

Of the 2,573 `PSIN` payloads, 56 are the `PMAP` family and are not decoded by this build; the remaining 2,517 are `LSCH` documents. So `PSIN` = 2,517 decoded + 56 undecodable.

Object type is not a reliable selector for a metadata resource. A row's declared type, its stored form and its payload signature are three different facts, and only the signature decides what the payload is.

## IDENT-D07 — cross-format relationships

The three decoded formats do not keep separate vocabularies:

- **`RBF0` names are the same identifiers.** 47,562 `RBF0` name strings were offered as candidates; 321 of them reproduce a stored `PSIN`/`0DRP` identifier, covering 69,560 occurrences. This is the largest single contribution and a genuine cross-format relation: the same identifier hash is used as an `RBF0` name and as a schema name. The names it resolves include nested RAGE structure names such as `CCombatMeleeGroup__Tunables__Tuning` and `CTuningFile`, with fields such as `nMaxNumActiveCombatants` and `fTimeBetweenUpdates`.
- **Five established `PSIN` vectors are reproduced by documented earlier-generation names** (`Key`, `Item`, `Position`, `Flags`, `CMloRoomDef`). Four of them were already named by another source, so the two sources corroborate each other.
- **`0DRP` text values reproduce identifiers far above chance.** 8,431,252 resolved text values were offered against 64,438 identifiers; chance alone predicts `8,431,252 × 64,438 / 2^32 ≈ 126` matches. 677 identifiers were named, with 76 further corroborations. A ratio near five to one says the overlap is more than noise, and it still says nothing about which text is the original.

Expected-by-chance against observed, per source, for this population:

| Source | Texts offered | Identifiers named | Expected by chance |
| ------ | ------------: | ----------------: | -----------------: |
| existing name tables | 2,482 | 18 | 0.04 |
| executable identifier-shaped strings | 29,392 | 206 | 0.44 |
| `RBF0` names | 47,562 | 321 | 0.71 |
| `RBF0` text values | 397,318 | 453 | 6.0 |
| `0DRP` text values | 8,431,252 | 677 | 126 |

The chance figure assumes the candidates are independent draws uniform over 2^32, and the population is a fixed set of distinct hashes. It is a sanity check on a source, not evidence about any individual candidate: a source can be well above chance and every one of its matches still be wrong.

## IDENT-D08 — collisions among candidates

Two hashes in the measured catalog have two different candidate texts:

| Hash | Candidates | Category |
| ---- | ---------- | -------- |
| `0x83EB7E22` | a Spanish sentence from a `0DRP` label table, and `Shot` | field |
| `0x17E1C7` | `Navigate`, and a Spanish sentence from a `0DRP` label table | enumeration member |

Both are one occurrence, both are candidates, and neither is preferred. They are the case a resolver must not silently settle.

## IDENT-D09 — what is **not** established

No decoded payload stores the text of a schema identifier. Unlike an `RBF0` name, which the payload defines as a string, a `PSIN` structure or field name exists only as a hash. Every text in this document is therefore a **candidate preimage**:

- a unique candidate is the only text found that reproduces a hash;
- an ambiguous hash has more than one;
- an independently verified identity requires evidence other than the hash, and the population as measured has none.

`CTuningFile` illustrates the limit. It is the only name found for `0xA89B70F0`, it comes from an `RBF0` document's name table, and the file that stores it also holds `CCombatMeleeGroup__Tunables__Tuning`. Together they suggest a tunables container with a combat block, which is a hypothesis about the resource, not a verified identity for the hash.

## IDENT-D11 — what a candidate source has to look like

Text extraction for archive paths accepts only runs that contain `.`, `/` or `\` and drops runs shorter than four bytes. A schema identifier is a bare word: `CTuningFile`, `Position`, `fMass`, `ID`. Measured on one executable, the path-shaped rule keeps 2,921 strings and an identifier-shaped rule keeps 29,392, of which 206 reproduce an identifier.

So the yield of a text source depends on the shape it accepts, not only on how much text it reads. A source measured with a path filter understates itself several times over for metadata.

## Coverage

`data.rpf`, every row, before and after the metadata candidate sources. "Before" is the archive name tables alone, which is what inspection had.

| State | Before (distinct) | Before (occurrences) | After (distinct) | After (occurrences) |
| ----- | ----------------: | -------------------: | ---------------: | ------------------: |
| unresolved | 64,420 | 933,297 | 62,763 | 816,352 |
| unique candidate | 18 | 33 | 1,673 | 116,976 |
| ambiguous | 0 | 0 | 2 | 2 |
| verified identity | 0 | 0 | 0 | 0 |

By distinct identifier: 0.03% before, **2.60%** after. By occurrence: 0.004% before, **12.53%** after.

Per category after:

| Category | Named distinct | Share | Named occurrences | Share |
| -------- | -------------: | ----: | ----------------: | ----: |
| field | 794 of 31,553 | 2.52% | 97,296 of 413,284 | 23.54% |
| enumeration member | 956 of 24,387 | 3.92% | 19,478 of 332,298 | 5.86% |
| structure | 63 of 7,497 | 0.84% | 191 of 84,002 | 0.23% |
| structure reference | 7 of 2,516 | 0.28% | 11 of 49,017 | 0.02% |
| enumeration | 1 of 1,402 | 0.07% | 1 of 19,838 | 0.01% |
| enumeration reference | 1 of 1,349 | 0.07% | 1 of 34,891 | 0.00% |

Coverage is measured on distinct identifiers and on occurrences; the two differ by a factor of five because the named identifiers are the common ones.

## High-value unresolved identifiers

The most frequent unresolved identifiers are where further work pays first.

| Hash | Category | Occurrences | Owning structures |
| ---- | -------- | ----------: | ----------------- |
| `0x93C495AF` | field | 14,853 | `0x101`, `0x105`, `0x107`, `0x109` |
| `0xB8794C89` | field | 14,853 | `0x101`, `0x105`, `0x107`, `0x109` |
| `0xD566F590` | field | 14,488 | 4 |
| `0x99331089` | structure | 14,482 | — |
| `0xA8478889` | structure | 14,482 | — |
| `0x7EFFBD94` | field | 6,184 | 4 |
| `0x26D22C51` | enumeration | 6,018 | 4 |
| `0x65A8D29B` | field | 5,489 | 4 |

`0xB8794C89` and `0x93C495AF` are field names inside numbered helper structures (`0x101`–`0x109`), which is why they dominate: a numbered helper is shared by every record of the resource that defines it, so one array field can hold thousands of occurrences. Neither is resolved by any candidate source measured here.

## Open questions

- What the two inline-array field names above mean. Both sit on arrays of a numbered helper structure, so their meaning is bound to the element type.
- Whether a field name is unique to one structure, or reused across structures with one hash. The population has field hashes recorded in four owning structures, so reuse is at least possible; the recorded owners are capped at four, so the count is a floor.
- Whether the `0DRP` label tables and the schema identifiers share a source vocabulary by construction, or the overlap is incidental. The chance ratio says not incidental; it does not say how.
- Whether an enumeration table's `+0x04` word hashes anything at all. It is not a name by the measured population.
- Whether `CTuningFile` names the resource's root type or one structure inside a shared tunables container.
