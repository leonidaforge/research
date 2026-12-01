# RPF9 names

The RPF9 metadata table stores no file name text. A row holds a hash of its path. The engine opens an entry by hashing the requested path and searching the rows for that hash (RPF9-F55). It does not need to turn a stored hash back into a string to open a file. This statement covers the metadata table; the trailing region described in [header.md](header.md#trailing-region) has not been examined for text.

A separate runtime dictionary can map hashes back to strings. It is optional, it is not filled from archives, and [path matching by substring](#substring-lookup) depends on it (RPF9-F60).

## Path to row

The resolver takes a path string and returns a row index or `0xFFFF` (RPF9-F55):

1. Mount prefix. The archive object holds a prefix length `P` and a 64-bit hash of the prefix. If the path is shorter than `P`, the result is `0xFFFF`. Otherwise the first `P` bytes are hashed with the [folded 64-bit hash](#64-bit-hash) and compared with the stored hash. A mismatch gives `0xFFFF`.
2. The rest of the path after the prefix is split at its last `.` into a stem and an extension.
3. The extension selects a type ID ([extensions](#extensions)).
4. The type decides the key ([type classes](#type-classes)):
   - 64-bit class: `key = hash64(stem)`. The resolver looks for a row with name hash `key` and type ID `type`.
   - 32-bit class: `key = joaat(stem)`. The resolver looks for a row whose `u32` value of key `0xB7076B6245D35FB5` is `key` and whose type ID is `type`.
5. No `.` in the rest, or an extension that maps to no type: `key = joaat(rest)` over the whole rest including any extension, with type `0xFF`.

The row lookup is described [below](#row-lookup).

## Mount prefix

The archive stores a prefix length and the [folded 64-bit hash](#64-bit-hash) of the prefix. Two operations set them (RPF9-F61):

| Operation                                   | Prefix                                                 | Confidence |
| ------------------------------------------- | ------------------------------------------------------ | ---------- |
| Construction                                | Default derived from the archive's own path, see below | Confirmed  |
| Mounting through the archive's mount method | The caller's mount prefix. It replaces the default     | Confirmed  |

The effective prefix is the mount prefix for a mounted archive. It is the default only for an archive that was never mounted that way, for example a nested archive that is opened but not mounted.

Default prefix at construction:

1. Take the file object's stored path. That is the archive's resolved device path ([engine](../../../engine/README.md#file-objects-and-devices)).
2. If the path starts with `memory:`, the prefix ends just after the next `:` following `memory:`.
3. Otherwise the prefix ends just after the last `/` or `\`. Without either, the prefix is empty.
4. The prefix is cut to at most 255 bytes.

The empty prefix has length 0 and hash 0.

Mount prefix: the mount table accepts a prefix only if it is non-empty, ends in `/` or `\` and is at most 253 bytes long ([engine](../../../engine/README.md#mount-table)). The same string becomes the archive's prefix.

Consequences:

- Both prefixes include the trailing separator.
- With the default prefix, entries are addressed as `<directory of the archive><stem>.<ext>`. With a mount prefix, they are addressed as `<mount prefix><stem>.<ext>`. The archive's own file name is part of neither.
- The resolver compares only the first `P` bytes of a request by folded hash, so case and separator style do not matter in the prefix.
- The mount prefixes used by the game are runtime state set by engine code. They are not stored in the archive.

How the path normalizers that produce the stored path format it is not established. Because matching folds case and separators, only the directory structure matters for the default prefix.

## Nested archives

A nested archive is a row of type 0 (`rpf`) in a parent archive. It is opened by path like any file. The parent archive object is itself the device that serves the path ([engine](../../../engine/README.md#archives-as-devices), RPF9-F65, RPF9-F67, RPF9-F70):

1. Device selection finds the parent, because the path lies under a prefix the parent is mounted at.
2. The parent resolves the path to a row with the same resolver. An unresolved path fails the open.
3. The row's payload offset, relative to the parent's base, becomes the child's base offset.
4. The row's logical size becomes the child's size.
5. The child reads with the parent's handle that the row's [read-source index](payloads.md#read-source) selects in the parent: the parent's main handle or one of its alternates.
6. The child gets its own file object, tag and archive object. Its prefix is the default derived from its own path, unless it is mounted itself. Its own alternate handle array starts empty and is filled only from the child's own `B` sub-block 3. It does not inherit the parent's alternates, so read-source indices of entries inside the child refer to the child's own handles (RPF9-F73, RPF9-F81).

All child reads then go through the parent as [positional reads with added bases](payloads.md#nested-reads).

Matching a nested archive therefore works in two steps. Find `<parent prefix><stem>.rpf` in the parent. Then match the nested archive's entries under its own effective prefix.

Raw storage: the nested read path does not decompress, decrypt or apply the payload transform, and the open checks neither the compression mode nor the transform flag. A nested archive is readable through this path only if its row stores the archive bytes as they are, starting at the payload offset. All reads are clamped to the row's logical size, not its stored size. That every nested archive in valid game data is stored this way is Probable. It follows from the code, not from a check found in it.

### Preloaded construction

The engine has a second way to build an RPF9 archive object. It uses the same class and interface as the regular one (RPF9-F75):

1. The file object is constructed from a caller-supplied 0x20-byte block instead of querying the device. The block MUST start with the RPF9 magic. Its `+0x10` gives the size and `+0x18` the time.
2. The archive takes its metadata from one of two sources:
   - **Parent copy.** If the file's device is a version-9 archive with loaded metadata and column `0xC26722D233648AE7`, the parent resolves the file's path to a row. The archive copies `u32@+4` bytes, the total metadata size, from that row's value.
   - **Device read.** Otherwise it reads the block's `u32@+4` bytes from the file's base.
3. The constructor reads no header and runs no layout or validation. A separate archive method lays out the metadata and runs the validation chain on the copied or read buffer.

The parent copy has no bounds check. Neither the self-relative offset nor the copied length is compared with the parent's value pool or metadata size. The copied bytes come from the parent's metadata after the parent's validation chain processed it. The child's validation chain then runs over them again. Nothing compares the copy with the metadata stored in the child's payload.

#### Batch loader

One caller of the preloaded path was found, a batch archive loader (RPF9-F76). It takes a list of archive paths and handles each one:

1. A path that the loader already holds gets its reference count increased and is skipped.
2. The loader looks the path up in a global index. A hit supplies the 0x20-byte block, which the loader uses only if its size and time words are nonzero.
3. It creates the file object with that block.
4. It picks the preloaded construction only if the list has more than one path and the path's device is the same underlying device as a fixed global device. Otherwise it uses the regular construction with the same block.

After the loop, the loader waits for the queued reads. Then it runs a parallel job over the new archives. The job calls the layout and validation method on every archive whose metadata is not laid out yet.

That method lays out the view before it validates. If validation fails, it returns without reporting the failure or undoing the layout. The archive then counts as laid out, and the loader goes on to use it. In the regular construction a failed validation fails the open (RPF9-F07).

Afterwards the loader mounts each archive at a prefix, calls a callback and unmounts the prefix again.

The global index's records match the batch path resolution record in layout. They carry the 16 header bytes from the same column, the stored size and the time. Which code fills the index, and whether it uses batch resolution, is Unknown. Whether loader paths resolve to archive devices, so that the parent copy is used, was not established.

Differences to the regular open:

- The size is the block's size, which batch resolution fills with the stored size, not the logical size.
- With the parent copy, the nested archive's metadata comes from the parent's value pool, not from the nested archive's payload. Entry payloads are still read through the parent as raw positional reads.

## Normalization

Both hashes map every input byte through the same table before mixing: ASCII `A` to `Z` become `a` to `z`, and `\` becomes `/`. All other bytes are unchanged (RPF9-F56, RPF9-F57).

- Matching is case-insensitive for ASCII only. Bytes above `0x7F` must match exactly.
- `\` and `/` are interchangeable.
- Nothing else is normalized. Repeated separators, `.` and `..` components and surrounding spaces are hashed as they are.
- The extension test is a case-sensitive string comparison. `ITEM.YDR` and `item.ydr` give the same stem hash but may select different types.
- Explicit vectors confirm the ASCII-only bound: `caf\xC3\xA9/item` and `caf\xC3\x89/item` differ for both hashes (HSH-F04).

## 64-bit hash

The hash is MurmurHash3 x64-128 with seed 0, returning the first 64-bit word of the result, with one deviation: only the low 8 bits of the input length are mixed into the final state (RPF9-F56). For inputs shorter than 256 bytes the result equals the standard algorithm on the normalized input. From 256 bytes on, it differs.

```text
hash64(s) = MurmurHash3_x64_128_h1(fold(s), seed = 0, length_mixed = len(s) & 0xFF)
```

A null pointer and the empty string both give 0. A NUL byte inside the input is hashed like any other byte and counts toward the length, so it changes the result (HSH-F04). The engine also has a variant without folding. It is not used for RPF9 paths.

The implementation was checked against the independent `mmh3` 5.3.1 package for MurmurHash3_x64_128, seed 0, first 64-bit word, on eleven inputs below 256 bytes; every result agreed (RPF9-F105). From 256 bytes on no independent implementation of the low-byte length rule exists, so that part rests on the decompiled code (RPF9-F56).

## 32-bit key

The 32-bit key is Jenkins one-at-a-time ("joaat") over the folded bytes with seed 0 (RPF9-F57):

```text
for each byte b: h += fold(b); h += h << 10; h ^= h >> 6
h += h << 3; h ^= h >> 11; h += h << 15
```

If the string starts with `"`, the quote is skipped and hashing stops at the next `"` or at the end. `"a/b"x`, `"a/b` and `a/b` therefore have the same key. Hashing also stops at the first NUL byte (HSH-F04).

That the archive stores the 32-bit key in column `0xB7076B6245D35FB5` follows from the lookup. Content references confirm the archive side in both cases: a type-255 row stores `joaat` of the whole path with its extension, and a type-11 row stores `joaat` of the stem (RPF9-F161, RPF9-F164). The implementation follows the published one-at-a-time definition and its reference vectors (RPF9-F57, RPF9-F105).

## Type classes

Each type ID belongs to exactly one class: 64-bit name hash or 32-bit key. The engine keeps two complementary per-type tables. One gives a namespace for the 64-bit class, the other a namespace for the 32-bit class, and `0xFF` marks the class a type does not use (RPF9-F31, RPF9-F59). Both tables are filled at runtime by a one-time initializer. Their contents are executable data and are not reproduced here.

The namespace numbers only matter for the [runtime dictionary](#runtime-dictionary). The resolver hashes every 64-bit-class stem with the same function.

## Extensions

The extension and the type ID map to each other through executable tables (RPF9-F19, RPF9-F59).

- Type to extension: `0xFF` means no extension. An ID without a table entry gives a default string.
- Extension to type: a case-sensitive comparison against fixed strings, then against registered handlers. No match gives `0xFF`.
- `rpf` maps to type 0, which belongs to the 64-bit class. Nested archives are rows of type 0.

The tables are not reproduced here. For the type IDs observed in the local
sample they assign type 0 to the 64-bit class and types 11, 14 and 255 to the
32-bit class (RPF9-F107). Type 0 rows store only the 64-bit name hash; rows of
types 11, 14 and 255 store both columns, and the class decides which one the
engine reads. Types 11 and 14 have no confirmed extension, so a candidate path
for them is a stem without an invented extension.

## Content references

Structured content documents spell out archive paths. A pack's `setup2.xml` and `content.xml` and the change-set documents they include are examples: `loadPath` and `filename` elements hold paths such as `$(root)/include/ps5_corebvh_rpfs.meta` or `$(target)/levels/americas/props/batchslod/am_veh_batchlod.rpf`.

The engine resolves such a reference with the [path-to-row](#path-to-row) rule above, applied to the text after two leading forms are removed:

- a `$(name)` placeholder, such as `$(root)`, `$(target)` or `$(common)`;
- a device or scheme prefix, such as `platform:` or `common:`, followed by a separator.

Neither form is part of the hashed text. `$(root)/include/a.meta` hashes as `include/a.meta`, and `platform:/levels/b.rpf` hashes as `levels/b.rpf`. Hashing the text as written produces a key that matches no row, and so does hashing it without the directory components (RPF9-F165).

A reference identifies an entry by the path the resolver hashes. It does not identify the archive the game selects at runtime: that is mount state, and the [mount prefix](#mount-prefix) is not stored in the archive. A match therefore supports a name for an entry in a named archive, not the loader's choice of archive.

**Probable (RPF9-F165).** The loader may expand a placeholder to an empty string, or to a prefix that the archive's [mount prefix](#mount-prefix) then removes. The two readings are indistinguishable from the stored keys, because both leave the same rest. The tokens `$(root)`, `$(target)` and `$(common)` are present in the executable's read-only data as NUL-terminated strings; the expansion each receives was not traced (RPF9-F167).

### Extension participation

Which text is hashed depends on whether the extension selects a type:

| Extension | Type | Hashed text | Lookup column | Stored columns |
| --------- | ---- | ----------- | ------------- | -------------- |
| registered, for example `rpf` | its type | the stem | the type's class | the hash of the stem in the type's class column |
| unregistered, or absent | `0xFF` | the whole rest, extension included | 32-bit key | both columns hold the two hashes of the same text |

"Registered" here means the extension is present in the engine's fixed extension-to-type comparison. That comparison covers the path variant of the first table, ids 0 to 18, and answers `0xFF` when nothing matches (RPF9-F144). Ids 64 to 115 have no reverse mapping, so a spelling such as `ztyp` or `ityp` reaches no type through it. Whether a resource-format handler claims one of those spellings is not established (RPF9-F59). A resolver that maps every extension outside the fixed table to `0xFF` therefore reproduces the documented no-match answer, and a match found that way is an inference from that answer, not an observation of a handler.

The two cases differ in more than the column. For type 0 the extension is not hashed: the hash covers the stem only, and the extension must be the registered `rpf` for the lookup to select type 0. For an unregistered extension the extension is part of the hashed text, so `a.meta`, `a.xml` and `a` give three different keys (RPF9-F164).

Case and separator style change neither hash, because both hashes fold ASCII case and `\` to `/` ([normalization](#normalization)). The extension test that selects the type is a separate, case-sensitive comparison: `ITEM.ZDR` and `item.zdr` hash alike but only the lower-case spelling selects the registered type (RPF9-F56, RPF9-F59).

In the 22 root archives, every matched type-255 row stores both columns, and both equal the two hashes of the same path text: `name_hash = hash64(rest)` and `name_key = joaat(rest)`. The 64-bit column therefore confirms the 32-bit match at 64-bit strength (RPF9-F163).

### The three initial keys

The pack `pack/core_bvh4/core_bvh4.rpf` holds the `setup2.xml` with device name `bvhpack` in row 1284 and its `content.xml` in row 1285. That document's three `loadPath` values, with `$(root)/` removed, hash to three stored keys:

| Stored `name_key` | Row | Hashed text | Stored `name_hash` | `loadPath` element |
| ----------------- | --- | ----------- | ------------------ | ------------------ |
| `0x78D93A9A` | `core_bvh4.rpf!1281` | `include/xbsx_corebvh_rpfs.meta` | `0x9CB28E0CD2475E75` | `platform="xbsx"` |
| `0x8007A12C` | `core_bvh4.rpf!1282` | `include/ps5_bvh8_rpfs.meta` | `0x2AC17F072845103D` | `platform="ps5" subplatform="trinity"` |
| `0x930DA6A9` | `core_bvh4.rpf!1283` | `include/ps5_corebvh_rpfs.meta` | `0x231CEFBB8BB125F3` | `platform="ps5" subplatform="original"` |

All three rows are type 255. Each key occurs in exactly one row of the 22 root archives, and each 64-bit value is the 64-bit hash of the same text (RPF9-F161). No per-extension declaration is needed to reach them: `meta` is outside the fixed extension table, so the resolver hashes the whole path with type `0xFF` ([extension participation](#extension-participation)).

Two independent checks reproduce the mapping. The standalone hash tool in `tools/names/refhash.py` computes both columns, and the row inventory written by the archive reader on `main` holds the stored values; neither uses the reference-discovery code. The three paths, and only those paths, match: the placeholder-kept text, the file name alone, the stem alone and a different extension all match no row (RPF9-F163).

The three payloads are byte-identical 157,888-byte UTF-8 XML `CDataFileMgr__ContentChangeSetDef` documents with id `corebvhpack_rpfs`, each listing 1,276 `$(target)/…/*_bvh.rpf` files. Because the payloads are identical, they do not show which row belongs to which platform. The platform column above comes from the `content.xml` attributes; the row identity rests on the two stored hashes (RPF9-F162).

### Validation

One run scanned the XML payloads of the 22 root archives. It parsed 490 documents and extracted 8,216 references, 5,577 of them distinct (RPF9-F166):

| Result | Count |
| ------ | ----- |
| Documents parsed | 490 |
| References | 8,216 (5,577 distinct) |
| Matched references | 7,812 |
| Rows covered | 5,251 |
| Rows resolved beyond the published LUT (2,392 rows) | 2,876 over 2,856 keys |
| Unmatched | 404 |
| Registered extension with no established class | 0 |

Matches by extension: `rpf` 6,732, `bk2` 797, `meta` 187, `xml` 67, `XML` 27, `dat` 2. The 1,080 matches under an extension outside the fixed table used the no-type fallback; the `rpf` matches used type 0 and hashed the stem (RPF9-F169).

An earlier run of the same archives parsed 350 documents and matched 6,865 references. The difference is payloads behind the payload transform, which that run refused and this one decodes: 453 of the 455 such rows were read, 140 of them held XML documents, and they added 183 references, 122 of which match (RPF9-F170).

The 404 references that matched no row are reported apart from references whose target is unavailable:

| Count | Extension | Reading |
| ----- | --------- | ------- |
| 250 | `ityp` | No row in the 22 root archives. Both `ityp` and its path-variant spelling `ztyp` lie outside the fixed extension comparison, and the sample holds no type-74 row that could corroborate an alias (RPF9-F172) |
| 64 | `rpf` | Mostly `…_bvh.rpf` variants that only another platform's pack provides, plus names with a `$(script_override)` placeholder |
| 56 | `txt` | Read from payloads behind the transform; no such row in the indexed archives |
| 29 | `bk2` | Not in the indexed archives |
| 4 | `meta` | Not in the indexed archives, or addressed differently |
| 1 | `dat` | Not in the indexed archives |

Three outcomes are kept apart (RPF9-F171):

| Outcome | Count | Meaning |
| ------- | ----- | ------- |
| Hash collision | 0 | No archive holds two matched rows with the same key and type |
| Repeated archive occurrence / ambiguous target | 79 | The reference names a path that more than one archive holds; the reference does not select one |
| Conflicting columns | 0 | Every matched dual-column row reproduces the hashed text in both columns |

Of the 5,251 covered rows, 1,067 are corroborated by both stored columns and 4,184 store only the column that was matched (type-0 rows store only the 64-bit hash). Two runs over the same archives produced identical summaries.

The run covers the 22 root archives and their 6,534 entries. The installation holds 4,351 nested archives with about 1.25 million entries (RPF9-F145); a reference to a file inside a nested archive is outside this run, not a mismatch. Payloads behind the payload transform are read through the shared decoder; payloads above 8 MiB and payloads in other formats are not read by this XML scan (RPF9-F170).

## Row lookup

Two row lookups exist, one per class. Both use the same method, chosen by a per-archive sorted flag (RPF9-F58):

| Sorted flag | Method                                                                                                                     |
| ----------- | -------------------------------------------------------------------------------------------------------------------------- |
| Clear       | Scan rows `0 .. E-1`. Return the first row whose key and type ID match                                                     |
| Set         | Binary search for the first row not below the key, then scan forward over rows with an equal key until the type ID matches |

In sorted archives the comparator puts every row with `0xB707… == 0` first, in ascending unsigned order of the 64-bit name hash. Rows with a nonzero 32-bit key come after them. The forward scan of the 64-bit lookup stops at the first row with a nonzero 32-bit key.

### Sorted flag

The sorted flag is bit 0 of the byte at file object `+0x09` (RPF9-F63). It is computed once, after the first successful open of the file object:

```text
sorted = (u32@0x28 == fingerprint)
```

The header byte `u8@0x2D` selects the fingerprint:

| `u8@0x2D` bit 3 | Fingerprint                                                                                           |
| --------------- | ----------------------------------------------------------------------------------------------------- |
| Clear           | A value the engine computes once at startup over all 256 type IDs                                     |
| Set             | Computed over the type IDs listed in `B` sub-block 9 ([metadata.md](metadata.md#a-table-and-b-block)) |

Both fingerprints hash a bit mask. Bit `i` is set when the `i`-th type ID uses the 32-bit class. For the startup value the `i`-th type ID is `i`; for sub-block 9 it is the `i`-th listed ID. The mask has `ceil(n / 8)` bytes for `n` type IDs.

The 32-bit hash over the mask has the constants and length branches of CityHash32. Equivalence with CityHash32 has not been checked (Probable).

Interpretation: the sort order depends on which rows carry a 64-bit hash and which a 32-bit key. The header records the type classification the archive was sorted under. If the engine classifies the types differently, the fingerprints differ and the engine scans linearly. This reading is Probable.

The concrete startup fingerprint is not established, because it depends on whether the type tables are filled before the static initializer that computes it runs.

A reader that does not reproduce the fingerprint SHOULD scan linearly, as the engine does when the fingerprints differ.

Collisions and duplicates:

- The first row in scan order that matches both key and type wins.
- Nothing detects a collision. A second row with the same key and type is unreachable through the resolver.
- The same stem with different types, i.e. different extensions, is fine.

## Runtime dictionary

The engine keeps hash-to-string dictionaries per namespace, one set for 64-bit keys and one for 32-bit keys (RPF9-F18, RPF9-F60). The mechanism is described in [engine](../../../engine/README.md#hashed-string-dictionary).

What matters for RPF9:

- Strings enter the dictionaries when structured data files that spell them out are loaded. Archives do not fill them.
- A dictionary string for a row is the string whose hash equals the row's key. Given the resolver, that is the stem: the path relative to the mount prefix, without the last extension. Probable, by hash equality.
- At initialization, insertion is disabled for all 64-bit namespaces. No direct code that enables it was found. Indirect writers were not excluded, so the dictionaries MUST NOT be assumed to stay empty.

Reverse lookup for one row: the 64-bit dictionary under the row's 64-bit-class namespace and name hash; if that misses, the 32-bit dictionary under the 32-bit-class namespace and the `u32` key. The extension for the row's type is appended for display.

## Substring lookup

The archive interface also has a path lookup that works through the dictionary (RPF9-F20):

1. Take the part of the request after the first `/`. The code does not check that a `/` exists. Without one it reads an invalid pointer.
2. For every row `0 .. E-1`, get the row's dictionary string by the reverse lookup above. Rows without a string are skipped.
3. Search for the requested part inside the dictionary string with a case-sensitive, unanchored substring search. The code also builds `name.extension` in a buffer but never reads it.
4. Collect the matches in row order and return the first.

An empty requested part matches every row that has a string. This lookup depends on the dictionary, so it finds nothing for rows whose strings were never registered.

## Offline consequences

A tool can match entries by hashing candidate paths. It needs:

- the plain metadata, i.e. descriptors, cells and pools;
- candidate paths from outside the archive;
- the archive's effective [mount prefix](#mount-prefix): the runtime mount prefix, or the default derived from the archive's resolved path;
- the extension-to-type table, to choose the class and the type ID.

With those, a candidate matches a row when its stem hash or 32-bit key and its type ID agree. Rows that match no candidate can only be shown by type ID, hash and size.

## Offline resolution limits

The 22 authenticated local archives yielded 6534 rows, 6422 distinct 64-bit name hashes and 2145 distinct 32-bit keys (RPF9-F105). Without an external name source, no name was recovered and hashing the local archive file names as candidate paths matched no row. The metadata table stores no name text, so a tool can test candidates but cannot enumerate names from hashes. The trailing region was not examined for text. With the name candidates available at the time, 2525 rows resolve (RPF9-F108): 2266 type-0, 125 type-255 and 134 type-11 rows.

A local candidate table MAY hold:

- candidate paths, which are verified by hashing them with the type's class;
- declared `(class, key)` to name mappings, which MUST be marked unconfirmed unless the normalized name or its stem reproduces the key.

A resolved name is display data. It MUST NOT replace the stored hash, change a row identity, select a payload offset or become an extraction path.

Structured content references are a second external source. They resolve a further 2,876 rows of the same 22 archives beyond the 2,392 rows the published LUT tables resolve, for a union of 5,268 of 6,534 rows (RPF9-F168). Those associations are **supported**, not **verified** by the payload: a match proves the text hashes to the stored key, and the 64-bit column confirms the text for the 1,067 dual-column rows, but no payload names the file.

## Name tables

A name table is a list of `(key, text)` records that a tool may test against an archive. Each record MUST be validated by hashing its text with the namespace's algorithm and comparing the result to the key. Nothing in the table proves that the game used that text: a match proves the text reproduces the key and nothing more.

A table has no type field. Different extensions with the same stem share a hash, so several names can map to one key. The resolver keeps those as separate candidates and reports ambiguity; it does not choose one.

The application that reads these tables owns them and lives in the Leonida Forge repository. This document states what a table means, not where one is stored.

## Candidate harvest

The local pipeline indexes authenticated native rows, extracts candidate strings from readable payloads and initialized executable sections, and tests bounded variants against the index (RPF9-F106):

1. Candidate strings come from printable ASCII, valid non-control UTF-8 and ASCII-only UTF-16LE runs that look like relative paths or file names.
2. Variants are the exact text, the stem before the last `.`, the text after a scheme prefix and the text without leading separators. No directory product is generated.
3. Each variant is hashed with both namespaces and looked up in an in-memory index.
4. A `hash64` match needs an established extension/type pair; `rpf` to type 0 is the only one published here. A `key32` match is accepted only for types whose 32-bit class is established: type 255, and types 11 and 14 (RPF9-F107). Other types stay unresolved rather than being guessed.
5. Payloads behind the payload transform and unsupported compression are skipped, not treated as text.

The sample run read 1125 readable payloads (534,402,445 bytes), skipped 261 payload-transform rows, and extracted 409,342 strings or 926,210 candidate hashes. It produced 2368 payload match records (2250 `hash64`, 118 `key32`), 2349 distinct keys and 2375 rows. The executable scan read 9,050,112 bytes from three initialized sections, extracted 2921 strings and added 7 accepted `key32` matches over 16 rows. The combined LUT pair resolves 2392 of 6534 rows with no ambiguous row, leaving 4142 unresolved.

These counts are observations from one build and one local sample, with explicit byte, string and match limits; the run was truncated by those limits. They are not resolution guarantees.

## Archive-wide discovery

A pipeline walks every archive under the installation directory, enters an entry whose decoded payload is a valid archive of a supported format, parses each payload with the parser its bytes select, and joins the discovered strings and keys globally. It does not use the file name or extension to recognise an archive.

### Extraction policy

Decoded payloads yield four to eight byte ASCII runs that no archive can have stored as a name: in the first run, 1,897,189 of 2,802,283 stored candidates were at most four bytes and the average length was 4.8 bytes. A scanned run is now kept only when it is shaped like a relative path, or like an engine identifier of at least six bytes built from letters, digits, `_`, `@` and `-` with either a separator or at least twelve bytes. Parsed documents keep their own field names at any length. Runs the policy refused are counted per entry and reported, so the exclusion is visible rather than silent. On a 200 MiB mixed corpus the policy refused 17,582,529 runs and kept 152,255.

### Cost

The first run wrote every string with two candidate statements and up to twelve key rows, committed per entry, and reached about 31 KiB/s of decoded payload: 521 MiB in 4.8 hours. Discoveries now buffer to a bounded batch that is written as one transaction of sorted inserts. Measured on the same 200 MiB corpus, with the extraction and persistence stages timed separately: 16.4 MiB/s on a fresh state and 17.0 MiB/s on a populated one; extraction 4.8 s, persistence 5.9 s, flush 0.05 s, reconcile 0.03 s. The full installation measured 10.4 MiB/s sustained while it was running (1.4 GiB in 134 s of archive time).

### LUT evidence

The state separates a key read from a stored field whose class the archive establishes from a key read from a column whose class it does not. Version 4 of the LUT keeps that distinction: every record states the key's evidence, one or more of `stored`, `literal`, `candidate` and `baseline`. A file whose keys are all stored is still written with the older version, so no existing file changes. Evidence never changes a name: a name is written only when hashing the text reproduces the key, and the evidence says what the key's origin was.

### Hash-bearing structures

| Structure | Field | Width | Namespace | Evidence | Extracted by the scan |
| --------- | ----- | ----- | --------- | -------- | --------------------- |
| RPF9 row, type 0 | name hash | 64 | `hash64` | RPF9-F107 | yes, `stored` |
| RPF9 row, types 11, 14, 255 | key | 32 | `key32` | RPF9-F107 | yes, `stored` |
| RPF9 row, any other type | both columns | 32 and 64 | by width | not established | yes, `candidate` |
| Structured payload | hexadecimal literal | 32 or 64 | by width | explicit text | yes, `literal` |
| Structured payload | number under a hash field name | 32 or 64 | by field hint | field name only | yes, `literal` |
| Texture dictionary record | name hash at the name record | 32 | `key32` | verified on one sample | no; reachable through `archive resource --dictionary` |
| Drawable texture parameter | `name_hash` | 32 | `key32` | verified on five rows | no |
| Type 14 payload | string table and 40-byte records | unknown | unknown | one unrecorded sample | no |
| RBF0, RDS5, PSIN | none established | - | - | - | no |

The two payload-level structures are established but not part of the archive-wide scan: it has no resource pass that reconstructs segments and runs the dictionary or drawable parser. Their keys are consequently absent from a run's discoveries even though the format is known. This is the largest known gap in coverage.

### Type 111

Run 1's sample held 1647 rows of type 111, more than any other type, with both name columns nonzero. No published source assigns the type a class, and the executable's per-type tables are not reproduced. The rows are therefore candidate keys, matched by width only, and a name is written only when a discovered text reproduces the value.

### Type 14

Run 1 walked every archive of the installation and saw the types 0, 5, 11, 66, 89, 96, 111 and 255. No row of type 14 appeared, so the claimed layout of a string table followed by 40-byte records cannot be tested on this data. It is not implemented and not published as a format.

### The unreadable script resource

One row is unreadable: row 0 of the nested archive `script.rpf!/row:0`, of type 89. It declares one chunk with encoding 2, logical size 1,310,720 bytes, 331,728 stored bytes, and payload cipher type 17 with key id `0x1000002D`. The transform verifier accepts no candidate keystream under either range rule, and the recovery scanner finds no zlib stream in that region. The stored bytes are not a plain zlib, raw deflate, LZMA or bzip2 stream, which is expected behind the transform and does not identify the blocker. The installation contains no other type 89 row, so there is no peer to compare against. The published reader will not weaken its verification to read it.

## Synthetic example

| Field                        | Value                                                 |
| ---------------------------- | ----------------------------------------------------- |
| Rest                         | `Sub\Dir/Item.Name.rpf`                               |
| Stem, extension              | `Sub\Dir/Item.Name`, `rpf`                            |
| Type                         | 0                                                     |
| Normalized stem              | `sub/dir/item.name`                                   |
| `hash64(stem)`               | `0x3FC602FCF22D7472`                                  |
| `hash64("alpha/beta/gamma")` | `0x7489FBD94F2A4C86`, the same for `ALPHA\BETA\GAMMA` |
| `joaat("alpha/beta")`        | `0x75438640`                                          |

### Algorithm comparison on the three paths

Each 32-bit algorithm below was computed over the normalized path text. Only `joaat` reproduces a stored column; `hash64` reproduces the stored 64-bit column of the same rows.

| Algorithm | `include/ps5_corebvh_rpfs.meta` | `include/ps5_bvh8_rpfs.meta` | `include/xbsx_corebvh_rpfs.meta` |
| --------- | ------------------------------- | ---------------------------- | -------------------------------- |
| `joaat` | **`0x930DA6A9`** | **`0x8007A12C`** | **`0x78D93A9A`** |
| `hash64`, low 32 bits | `0x8BB125F3` | `0x2845103D` | `0xD2475E75` |
| `hash64`, high 32 bits | `0x231CEFBB` | `0x2AC17F07` | `0x9CB28E0C` |
| CRC-32 (IEEE) | `0x50C3ACFF` | `0x9EFE2FE7` | `0x1139EFB3` |
| CRC-32C | `0xDE0BBB7E` | `0xC666701F` | `0xBC5FED90` |
| FNV-1, 32-bit | `0x2E61FF89` | `0x66336B98` | `0xBC7795FA` |
| FNV-1a, 32-bit | `0x21FD33B9` | `0x7A4FF90E` | `0x10389EB4` |
| MurmurHash3 x86-32, seed 0 | `0xC8189425` | `0x90997F4B` | `0xD5788328` |
| xxHash32, seed 0 | `0xA3259D31` | `0x4D430AF2` | `0xD333DD1E` |

The 64-bit column of the rows in [the three initial keys](#the-three-initial-keys) is `hash64` of the same text, not of the stem: `0x231CEFBB8BB125F3`, `0x2AC17F072845103D` and `0x9CB28E0CD2475E75`. A reader can therefore check a candidate mapping with either algorithm independently.
