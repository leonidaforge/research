# Animation evidence index

Payload observations from the Scarlett build
[e95020b2](../../builds/gta-vi/scarlett-e95020b2/README.md). No executable code
path was traced for this subject. Every finding is **Private-evidence
supported**: it is checkable against a local installation but not from this
repository alone.

Findings are cited from [formats/animations/README.md](../../formats/animations/README.md).

## Coverage

`anim.rpf` was read through the native archive path with the executable's
metadata provider. Its 265 top-level rows are 235 nested archives and 30
metadata rows. Focused sampling read every row of four nested archives
(`clip_car`: 2,992 `zcd`; `clip_interaction_ped`: 1,666 `zcd`; `jump`: 25 `zpm`;
`flyingdisc`: 1 `zpm`) and 15 further `zcd` rows across `clip_car` and
`clip_interaction_ped`. 72 blocks and 2,388 class-10 channels were decoded in
full; one 596-bone skeleton and one 143-track animation were compared channel by
channel.

## Findings

| ID       | Finding                                                                                                                                                                                                                                                                  | Evidence                              | Confidence                        | Limits |
| -------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------- | --------------------------------- | ------ |
| ANIM-F01 | `anim.rpf` holds 235 nested archives and 30 metadata rows. The nested `anim/motions/**` archives hold `zpm` (70) rows, `anim/ingame/**` archives hold `zcd` (67) rows, `anim/animscenes/**` hold `zas` (87), and `anim/motionmatchers/mech_loco_m.rpf` holds `zmmd` (102). | Native row listing and search | Confirmed | `zad` (78) rows live outside `anim.rpf`; payload not decoded |
| ANIM-F02 | A `zcd` or `zpm` payload is a RAGE resource whose head carries a name at `+0x38`, a clip map at `+0x48` with 11 buckets, a clip count at `+0x58`, a key at `+0x68` and an animation dictionary array at `+0x70`. | 15 `zcd` and 2 `zpm` rows | Confirmed for the samples | Offsets `+0x10`..`+0x30` are not all explained |
| ANIM-F03 | A clip record is `.zcd` when `+0x28` is a system pointer to its path; it is `.zpm` when `+0x28` is a key and the path sits at `+0x30`. | Two record shapes across samples | Sample-verified | Only two forms were seen |
| ANIM-F04 | A `.zcd` clip binds animations through `{u64 array, u16 count, u16 capacity, u32 zero}` at `+0x68`; each 0x38-byte entry names an animation and gives start, end and rate, and `(end - start) / rate` equals the clip duration on every sampled binding. | 8 clips, 22 bindings | Confirmed for the samples | The three bindings are rate slices of one clip |
| ANIM-F05 | An animation dictionary record `{u64 dictionary, u32 key, u32 one}` names a dictionary shaped like the clip dictionary; its map values are `crAnimation` records with sample count at `+0x24`, duration at `+0x28`, name at `+0x30`, blocks at `+0x50` and tracks at `+0x60`. | 15 `zcd` rows | Confirmed for the samples | `+0x40` and `+0x68` repeat the same count; which one the reader should prefer is untested beyond the repetition |
| ANIM-F06 | An animation target key equals a skeleton bone identifier, and that identifier equals `joaat` of the stored bone name: 596 of 596 bones satisfy it, and 92 of 143 tracks resolve on that skeleton, 3 name no bone. | One skeleton, one animation | Sample-verified | Other skeleton families untested |
| ANIM-F07 | A bone channel stores the bone's absolute local transform. The first sample equals the stored local rotation to 0.005 degrees at the median (28 of 63 tracks differ by more than one degree, all posed bones) and static translations equal the stored local translation. | One animation, 63 rotation and 29 translation tracks | Sample-verified | The comparison is against one skeleton's bind pose |
| ANIM-F08 | A block header is a 0x20-byte record with version `2`, frame count, frame stride, class-4 bit count and eleven classes; descriptors, bit stream, eleven class counts and target tables follow. | 72 blocks | Confirmed for the samples | Header words `+0x08` and `+0x1A` are Unknown |
| ANIM-F09 | The descriptor region ends exactly at the declared length, the target tables end exactly at the declared end, and the class-4 bit counts sum to the declared bits per frame on every sampled block. | 72 blocks | Confirmed for the samples | — |
| ANIM-F10 | Eight channel encodings occur: constant quaternion (0), constant vector (1), constant float (2), quantized per-frame (4), table-indexed per-frame (5), omitted quaternion component (7), four-component normalisation (8) and a 64-frame superblock curve (10). Classes 3, 6 and 9 were always empty. | 72 blocks | Confirmed for the samples | A class with a non-zero count and no described encoding was not seen |
| ANIM-F11 | A class-10 channel is accepted only when its superblock bit offsets match the run sums and its integrated values land on the next anchor: 2,388 of 2,388 channels (15,123 superblocks) passed, and none consumed more bits than its lane words. | 72 blocks | Confirmed for the samples | The unary run reader needs the prefix's highest set bit; data that pads differently could misread |
| ANIM-F12 | Reconstructed quaternions are unit length to 1e-6 on every sampled track, and consecutive samples do not flip sign; the only near-negative dot products are near zero, a genuine half turn. | 63 tracks over 142 samples | Sample-verified | The omitted component's sign is not stored; the non-negative root is an observation, not a proof |
| ANIM-F13 | Samples are uniform at `duration / (sample count - 1)`; one 142-sample animation over 4.7 s is exactly 30 Hz and its siblings are 15 and 10 Hz, and the clip bindings map all three onto one clip duration. | 3 animations, 1 clip | Confirmed for the samples | Only sampled clips were checked |
| ANIM-F14 | A multi-block animation repeats the last frame of one block as the first of the next; `sum(blocks) - (blocks - 1)` matched the declared count on every sampled animation, including a 1,023-sample two-block case. | 12 multi-block animations | Sample-verified | Blocks with differing encodings were not compared in detail |
| ANIM-F15 | A `.zpm` dictionary's clip bindings hold animation keys without an inline animation; the sampled `.zpm` dictionaries hold no animation array and cannot be sampled from their own resource. | 2 `zpm` rows | Sample-verified | Where those keys resolve is Unknown |
| ANIM-F16 | One animation carries a track on target `0` with channel key `0x103CA38A`, and 48 of its 143 tracks use channel keys whose semantics are not established. | One animation | Confirmed for the sample | Root-motion semantics are Unknown |
| ANIM-F17 | A clip binding selects an interval of its source animation, not the whole of it: `source_time = start + clip_time * rate` and `clip_duration = (end - start) / rate`, with both ends on a stored sample index (86..=141, 44..=72 and 30..=49 of 30, 15 and 10 Hz sources for one clip). `rate` replays a slice; it does not resample one. | 4 clips, 12 bindings, all sampled | Confirmed for the samples | A binding whose ends fall between samples was not seen |
| ANIM-F18 | An animation key is not a global identity: key `0xDFC80BC1` with one name is 142 frames over 4.7 s in one dictionary and 1,023 frames over 34.066666 s in another. Identity requires the owning resource and the record offset. | 2 dictionaries, 6 keys | Confirmed for the samples | Whether two records ever share one offset was not tested |
| ANIM-F19 | The repeated sample at a block boundary carries the new block's own quantisation: on a 1,023-sample two-block animation the first sample of block 1 matches the last of block 0 to 1.0e-3 in a quaternion component (up to sign, 0.12 degrees) and 4.1e-4 in a translation, against 8.6e-2 and 3.0e-3 for one real frame step. Several quaternion components repeat with the opposite sign. | 2 two-block animations | Sample-verified | Only two two-block animations were measured |
| ANIM-F20 | One 1,023-sample animation jumps on six rotation tracks by 45 to 98 degrees at ten indices, all multiples of 93. Eleven equal segments, or concatenated takes, is the cheapest reading that fits; no header field or table names a segment, so the reading is supported by the jump structure and not established by it. | One animation, 147 tracks | Sample-verified | The segment length is read from the jump indices, not from a stored field |

## Sample locators

Two names are given for every resource. The canonical path is what the
application shows: the root file name, then the stored entry name of each
archive on the chain, separated by `!`. The selector is the same chain in row
numbers.

| Resource | Canonical path | Selector | Stored key | Payload | Clips |
| -------- | -------------- | -------- | ---------- | ------- | ----: |
| Car clip dictionary (SUVs, align) | `anim.rpf!anim/ingame/gameplay/vehicles/clip_car.rpf!0x559D556C608E3C24.zcd` | `anim.rpf!159!100` | `0x559D556C608E3C24` | `zcd` | 2 |
| Car clip dictionary (van exit) | `anim.rpf!anim/ingame/gameplay/vehicles/clip_car.rpf!0x199559D08BBFEF52.zcd` | `anim.rpf!159!140` | `0x199559D08BBFEF52` | `zcd` | 11 |
| Car clip dictionary (van shelter) | `anim.rpf!anim/ingame/gameplay/vehicles/clip_car.rpf!0xBC48F896691FA193.zcd` | `anim.rpf!159!180` | `0xBC48F896691FA193` | `zcd` | 5 |
| Ped carry clip dictionary | `anim.rpf!anim/ingame/gameplay/interaction_ped/clip_interaction_ped.rpf!0x895E7CB6C8730ED9.zcd` | `anim.rpf!5!19` | `0x895E7CB6C8730ED9` | `zcd` | 2 |
| Jump motion dictionary | `anim.rpf!anim/motions/gameplay/traversal/generic/jump.rpf!0xE4CFCAA3A1A454D6.zpm` | `anim.rpf!2!0` | `0xE4CFCAA3A1A454D6` | `zpm` | 2 |
| Flying-disc motion dictionary | `anim.rpf!anim/motions/gameplay/sports/flyingdisc.rpf!0xDEC29C29A18CCBE2.zpm` | `anim.rpf!0!0` | `0xDEC29C29A18CCBE2` | `zpm` | 3 |
| Ambient female body (skeleton, 596 bones) | `packs.rpf!0x7966580C5FE53CBD.rpf!0xC9888B65009B33B7.zft` | `packs.rpf!26!255` | `0xC9888B65009B33B7` | `zft` | — |

The car dictionaries resolve their stored keys through the name index; the leaf
names are given by the archive listing shown above. The `zcd` and `zpm` rows in
these archives have no resolved leaf name of their own, so their stored keys are
used, as the canonical path infrastructure produces.

## Reproduction

```text
lforge archive ls <game>/anim.rpf --enter row:159 --offset 100 --limit 1 --executable <game>/game_scarlett_master.exe
lforge archive extract <game>/anim.rpf --enter row:159 --row 100 --output clip-car.zcd
lforge archive ls <game>/packs.rpf --enter row:26 --offset 255 --limit 1 --executable <game>/game_scarlett_master.exe
lforge archive extract <game>/packs.rpf --enter row:26 --row 255 --output ambient-femalebody.zft
```

The application examples that read these files are documented in
`leonida-forge/docs/animation.md`.
