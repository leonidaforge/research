# Animation resources

Clip dictionaries and the animation blocks they hold. The family this document
covers is the RPF9 type `zcd` (67) clip dictionary and its `zpm` (70) motion
sibling; the payload of both is a RAGE resource whose system segment carries the
dictionary. Declared type and payload structure are separate claims: the type
only names the asset class the engine assigns.

Evidence in this document is **Private-evidence supported**: every value is
readable from a local installation through the native archive path but not
reproduced here. Findings are indexed in
[evidence/animations/INDEX.md](../../evidence/animations/INDEX.md) as `ANIM-Fxx`.

## Where the resources live

`anim.rpf` holds 235 nested archives and 30 metadata rows (ANIM-F01). The nested
archives in `anim/motions/**` and `anim/ingame/**` hold the animation payloads:

| Archive (canonical root path)                       | Types observed         |
| --------------------------------------------------- | ---------------------- |
| `anim/motions/gameplay/**`                          | `zpm` 70               |
| `anim/ingame/gameplay/**`, `anim/ingame/ambient/**` | `zcd` 67               |
| `anim/animscenes/**`                                | `zas` 87, `zmt` 11     |
| `anim/motionmatchers/mech_loco_m.rpf`               | `zmmd` 102             |
| `anim.rpf` root                                     | `zmt` 11, `rpf` 0      |

`zad` (78) rows occur outside `anim.rpf`; the first sampled ones are in
`pack/story000/story000.rpf`. Their payload was not decoded here.

Sampled `zcd` dictionaries: `anim/ingame/gameplay/vehicles/clip_car.rpf` holds
2,992 `zcd` rows; `anim/ingame/gameplay/interaction_ped/clip_interaction_ped.rpf`
holds 1,666. Sampled `zpm` dictionaries: `anim/motions/gameplay/traversal/generic/jump.rpf`
holds 25.

The `zmt` rows inside `anim.rpf` include 15 that carry the payload transform and
were not decoded. They are containers of metadata, not animation data, and no
sampled animation row uses the transform.

## Clip dictionary head

Observed on every sampled `.zcd` and `.zpm` row (ANIM-F02). System-relative:

| Offset | Size | Observation                                              |
| -----: | ---: | -------------------------------------------------------- |
| `+0x00` |  8 | Zero                                                      |
| `+0x08` |  8 | System pointer to the page map                            |
| `+0x10` |  8 | Zero (`zas` rows carry `0DRP` here instead)                |
| `+0x38` |  8 | System pointer to the dictionary name                     |
| `+0x40` |  2 | Name length                                               |
| `+0x42` |  2 | Name capacity, one above the length on every sample        |
| `+0x44` |  4 | The constant `1`                                          |
| `+0x48` |  8 | System pointer to the clip map buckets                    |
| `+0x50` |  4 | Bucket count (11 on every sample)                          |
| `+0x58` |  4 | Clip count; equals the map's node count on every sample    |
| `+0x68` |  4 | Dictionary key                                            |
| `+0x6C` |  4 | The constant `2` on `.zcd` rows, `1` on one `.zpm` sample  |
| `+0x70` |  8 | System pointer to the 16-byte animation dictionary records |
| `+0x78` |  2 | Animation dictionary count                                |
| `+0x7A` |  2 | Animation dictionary capacity                             |

A bucket holds a system pointer to a 24-byte node `{u32 key, u32 zero, u64
value, u64 next}`. The value points at a clip record. Every sampled chain
visited each node once; no cycle occurred.

## Clip records

Two record shapes occur and the dictionary does not state which one a clip uses.
The discriminator is the word at `+0x28`: a system pointer means the `.zcd` form;
a key means the `.zpm` form (ANIM-F03).

`.zcd` clip record:

| Offset | Size | Observation                                              |
| -----: | ---: | -------------------------------------------------------- |
| `+0x00` |  8 | Zero                                                      |
| `+0x10` |  4 | Type word, `1` on every sample                            |
| `+0x28` |  8 | System pointer to the clip path (`pack:/…​.clip`)          |
| `+0x30` |  2 | Path length                                               |
| `+0x32` |  2 | Path capacity                                             |
| `+0x34` |  4 | The constant `1`                                          |
| `+0x58` |  4 | Clip key; equals the map key on every sample              |
| `+0x5C` |  4 | Owning dictionary key; equals the head's key              |
| `+0x68` |  8 | System pointer to a 16-byte binding holder                |
| `+0x70` |  2 | Binding count (also read at `+0x72` as capacity)          |
| `+0x78` |  4 | Duration in seconds                                       |

Binding holder: `{u64 array, u16 count, u16 capacity, u32 zero}`. One binding is
`0x38` bytes: `{u64 animation, u32 animation key, …, f32 start, f32 end, f32
rate}` at `+0x00`, `+0x08`, `+0x28`, `+0x2C` and `+0x30`.

`(end - start) / rate` equals the clip record's duration on every sampled clip
and every one of its bindings (ANIM-F04). The bindings of one clip select
different intervals of their animations, not the whole of each: the three
bindings of `pack:/walk_right_rf_90.clip` start at 2.866667 s, 2.933333 s and
3.0 s of sources that last 4.7 s, 4.8 s and 4.9 s, at rates 1.0, 1.018182 and
1.036364, and all three span the same 1.833333 s of clip time. Both interval ends
sit on a stored sample index: 86..=141, 44..=72 and 30..=49 at 30, 15 and 10 Hz.
`rate` is source seconds per clip second, so the mapping is
`source_time = start + clip_time * rate` and a slice is replayed, never
resampled (ANIM-F17). A source animation is therefore shared by many clips:
`0xDFC80BC1` is 142 frames over 4.7 s in one dictionary and 1,023 frames over
34.066666 s in another, under the same key and name, so an animation identity is
the owning resource and record offset, not the key alone (ANIM-F18).

`.zpm` clip record: the path sits at `+0x30` and the record has two binding
holders of 16-byte key records at `+0x60` and `+0x70`; the word at `+0x28` is the
clip key. These records name animations by key only. The sampled `.zpm`
dictionaries hold no inline animation array, so a `.zpm` clip is enumerable but
not samplable from its own resource.

## Animation dictionaries and `crAnimation`

An animation dictionary record is 16 bytes `{u64 dictionary, u32 key, u32 one}`.
The dictionary it names repeats the clip dictionary head: a name at `+0x38`
ending in `-0`, a map at `+0x48`, and a count at `+0x58`. A map value is a
`crAnimation` record (ANIM-F05):

| Offset | Size | Observation                                              |
| -----: | ---: | -------------------------------------------------------- |
| `+0x20` |  2 | Flags (`0x0140`, `0x0150`)                                |
| `+0x24` |  2 | Stored sample count                                       |
| `+0x26` |  2 | Sequence frame limit                                      |
| `+0x28` |  4 | Duration in seconds                                       |
| `+0x2C` |  4 | Signature                                                 |
| `+0x30` |  8 | System pointer to the name (`pack:/…​.anim`)                |
| `+0x40` |  2 | Track count, repeated from `+0x68` on every sample         |
| `+0x48` |  4 | Largest block size                                        |
| `+0x50` |  8 | System pointer to the block pointer array                 |
| `+0x58` |  2 | Block count                                               |
| `+0x60` |  8 | System pointer to the 12-byte track descriptors            |
| `+0x68` |  2 | Track count                                               |

One track descriptor is `{u32 target key, u32 channel key, u32 value type}`.
Value type `0` is a quaternion, `2` three components and `4` one component; no
other value occurred. Two channel keys dominate:

| Channel key | JOAAT of        | Value type on every sample | Meaning          |
| ----------- | --------------- | -------------------------- | ---------------- |
| `0x98E1750C` | `bonerotation`   | 0                          | Bone rotation    |
| `0xF791A95F` | `bonetranslation`| 2                          | Bone translation |

Other observed keys are kept with their key and value type and not interpreted:
`0x103CA38A` (one quaternion track on target 0), `0x2BAC5820`, `0x2DEEFADD`
(`genericcontrol`, float), `0xF5C3A5B6`, `0x6DDEF121`, `0x60D0644C` and several
`0x2E9D4B33`, `0x3D7142FF`, `0x765C7D5F`, `0x7E58C0A0`, `0x8C7154F2`,
`0x9E716986`, `0xA03D21A2`, `0xA8219307`, `0xABE4A2D7`, `0xAF65CA97`,
`0xBD8D191D` tracks with value type 2.

### Target identity

A target key equals a skeleton bone identifier and equals `joaat` of the bone
name (ANIM-F06). Checked on the 596-bone ambient body skeleton: all 596 stored
identifiers equal `joaat(name)`, and 92 of one animation's 143 tracks name those
identifiers. The three unresolved targets name no bone of that skeleton. A
target is never resolved by name similarity; an identifier carried by two bones
stays unresolved.

### Absolute local semantics

At the first stored sample, 63 resolved rotation tracks of one animation differ
from the skeleton's stored local rotation by 0.005 degrees at the median, and 28
differ by more than one degree (a walk clip whose root and hands are posed).
Static translation tracks equal the stored local translation exactly. This
establishes that a channel stores the bone's **absolute local** transform, not a
delta from the reference pose (ANIM-F07). A bone with no track keeps its stored
transform; the animation record holds no default table.

## Blocks (`crAnimSequence`)

Observed block header, from the block offset (ANIM-F08):

| Offset | Size | Observation                                              |
| -----: | ---: | -------------------------------------------------------- |
| `+0x00` |  4 | Signature                                                 |
| `+0x04` |  4 | Payload size; the block ends at `0x20 + payload`           |
| `+0x08` |  4 | Zero                                                      |
| `+0x0C` |  4 | Descriptor region length                                  |
| `+0x10` |  4 | Offset the index tables end at                            |
| `+0x14` |  2 | Version, `2` on every sample                              |
| `+0x16` |  2 | Frame count in this block                                 |
| `+0x18` |  2 | Bytes per frame in the bit stream                         |
| `+0x1A` |  2 | Zero on every sample; meaning Unknown                     |
| `+0x1C` |  2 | Bits per frame of the class-4 channels                    |
| `+0x1E` |  1 | Channel class count, `11` on every sample                 |
| `+0x1F` |  1 | Non-zero when 6-byte fast-seek records follow the tables  |

The layout that follows is: descriptors from `0x20`; per-frame bit stream;
eleven `u16` class counts; one target-slot table per non-empty class, padded to
four entries; then the fast-seek records. Every sampled block had the descriptor
region end exactly at `0x0C`, the tables end exactly at `0x10`, and the class-4
bit count sum equal to `0x1C` (ANIM-F09).

Slots are four `f32` per track, so track `i` owns `4i .. 4i+3`. The classes the
corpus uses (ANIM-F10):

| Class | Encoding | Descriptor | Rule |
| ----: | -------- | ---------- | ---- |
| 0 | Constant quaternion | `3 × f32` | Store `x, y, z`; `w = sqrt(max(0, 1 - x² - y² - z²))` |
| 1 | Constant vector | `3 × f32` | Three stored components |
| 2 | Constant float | `f32` | One stored component |
| 4 | Quantized per-frame | `{u32 bits, f32 quantum, f32 offset}` | One unsigned integer per frame; `offset + u * quantum` |
| 5 | Table-indexed per-frame | `{u32 idx_bits, u32 val_bits, u32 dwords, f32 quantum, f32 offset, table}` | `val_bits`-wide entries packed into the table; one index per frame |
| 7 | Omitted quaternion component | none | The component at slot `4i + k` is the non-negative root of `1 - a² - b² - c²`, then the group is normalised |
| 8 | Four stored components | none | Normalise the four slots |
| 10 | 64-frame superblock curve | `u32 dwords` then the channel | Second-order integer differences over eight lanes, see below |

Classes 3, 6 and 9 had count zero in every sampled block. A non-zero count of a
class this document does not describe rejects the block.

### Class 10

`{u32 total_dwords, u8 offset_bits, u8 anchor_bits, u8 lane_dwords, u8 zero,
f32 quantum, f32 offset}`, then a prefix bit stream and `8 × lane_dwords`
interleaved lane words (slice `s`, lane `l` at `(s * 8 + l)`). The prefix stores,
per 64-frame superblock, the lane bit offset and the integer anchor, then a unary
code per eight-frame group giving that group's delta width. Each lane advances by
the same widths; the deltas are ZigZag values integrated twice.

Two independent checks accept a channel: every superblock's stored bit offset
equals the sum of the runs before it, and integrating one step past a superblock
lands exactly on the next anchor. Across 2,388 class-10 channels in 72 blocks
(15,123 superblocks), 2,388 passed both checks and none consumed more bits than
its stored lane words (ANIM-F11). A channel that fails either check is rejected,
not clamped.

### Quaternions

Classes 0, 7 and 8 each produce a unit quaternion. Across the 63 resolved
rotation tracks of one animation, every reconstructed quaternion has length
1.000000, and consecutive samples never flip sign (the only negative dot
products are near zero, i.e. a genuine near-half-turn, not a sign change)
(ANIM-F12). The omitted component is reconstructed as the non-negative root; the
stored three components alone cannot distinguish the sign, so the convention is
an observation from continuity and from the first-sample comparison, not a proof
from the bytes.

### Timing

Samples are uniform at `duration / (frame_count - 1)`. One animation of 142
samples over 4.7 s gives exactly 30 Hz; its siblings give 15 and 10 Hz, and the
clip bindings apply rates that map each slice onto the same clip duration
(ANIM-F13). Nothing in the sampled records states non-uniform times, and no
negative, non-finite or out-of-order sample was observed. A block sequence
stitches by repeating the last frame of one block as the first of the next:
`sum(block frames) - (blocks - 1)` equalled the record's count on every sampled
single- and multi-block animation, including a 1,023-sample two-block animation.
The repeated sample carries its own block's quantisation: on the 1,023-sample
animation the first sample of block 1 matches the last of block 0 to 1.0e-3 in a
quaternion component (up to sign, 0.12 degrees) and 4.1e-4 in a translation,
where one real frame step is 8.6e-2 and 3.0e-3 (ANIM-F19). Several quaternion
components repeat with the opposite sign across that boundary because the
omitted component is stored as the non-negative root, so the two blocks chose
opposite representatives of the same orientation.

That same animation jumps on six rotation tracks at ten indices, all multiples of
93 of its 1,023 samples, by 45 to 98 degrees. Eleven equal segments is one
reading of that pattern and the cheapest one that fits: concatenated takes would
produce it. Nothing in the record names a segment, holds a segment table or
marks a boundary, so the take-bank reading is supported by the jump structure
and not established by it. What holds either way is that a caller sampling
across one of those indices sees a pose snap, so the source timeline is kept
whole and no segment metadata is invented (ANIM-F20).

## Verified animation records

A key does not identify an animation (ANIM-F18), so the records used as
references are named by their owning resource and offset. The offsets are
system-relative and the frame counts, block counts and track counts are read
from the records.

| Key | Name | Owning resource | Selector | Offset | Frames | Blocks | Tracks |
| --- | ---- | --------------- | -------- | -----: | -----: | ------ | -----: |
| `0xDFC80BC1` | `pack:/biped_q5@biped@0@30_0.anim` | `0x559D556C608E3C24.zcd` | `anim.rpf!159!100` | `+0xA0C0` | 142 | `[142]` | 143 |
| `0xDFC80BC1` | `pack:/biped_q5@biped@0@30_0.anim` | `0xBC48F896691FA193.zcd` | `anim.rpf!159!180` | `+0x6BBB0` | 1,023 | `[512, 512]` | 147 |
| `0x0D936757` | `pack:/biped_q5@biped@0@30_1.anim` | `0x199559D08BBFEF52.zcd` | `anim.rpf!159!140` | `+0xA6F80` | 522 | `[272, 251]` | 6 |
| `0x71512ED9` | `pack:/biped_q5@biped@0@30_4.anim` | `0xBC48F896691FA193.zcd` | `anim.rpf!159!180` | `+0x6B9F0` | 469 | `[469]` | 146 |

The first row is the source of `pack:/walk_right_rf_90.clip`, whose three
bindings select samples 86..=141, 44..=72 and 30..=49 (ANIM-F17). The second
row is the two-block case, and the third is the only multi-block animation with
few tracks. The fourth drives 65 bones of the 596-bone ambient body skeleton.

## Verification against a second implementation

The decode was re-derived by a second reader rather than checked only against
the Rust decoder. `probe_anim.py` reads the block header, the descriptor region,
the eleven class target tables, the per-frame bit stream and every class
including the class-10 superblock curves, and it stitches blocks itself. The
Rust side wrote every stored sample of a source timeline to CSV with the
clip-local time it maps to, and the two were compared component by component:

| Animation | Samples | Tracks | Components | Worst deviation |
| --------- | ------- | ------ | ---------- | --------------- |
| 142-frame, 1 block | 142 | 143 | 74,692 | 2.230e-05 |
| 1,023-frame, 2 blocks | 1,023 | 147 | 552,420 | 2.302e-05 |

The largest disagreements are fourth quaternion components near zero, where the
reconstructed `sqrt(1 - x^2 - y^2 - z^2)` is ill-conditioned: the worst one moves
the orientation by 0.0026 degrees. Every class-10 channel in both animations (43
and 270 channels) also passed its own checks, its superblock bit offsets matching
the run sums and its integrated values landing on the next anchor, and its values
at the first, the sixty-fourth, the last partial group and the final sample were
compared against the Rust dump. The block-boundary and continuity findings above
were measured on the same two animations.

## Unknowns

- The meaning of the block header words `+0x08`, `+0x1A` and the fast-seek
  records; the `+0x1F` flag only tells that records follow.
- The channel keys listed above without an established semantic.
- Whether a `.zpm` clip's animation keys name data in a `zad` resource; no `zad`
  payload was decoded.
- Root motion: one animation carries a track on target `0` with an unknown
  channel key. Whether the engine treats it as locomotion is not established.
- No scale channel was observed, so scale sampling is unsupported rather than
  disproved.

## Reproduction

The probes used for this document are local Python scripts that read a resource
extracted with `lforge archive extract`; they are not published. The steps that
produce the sampled resources:

```text
lforge archive ls <game>/anim.rpf --enter row:159 --offset 100 --limit 1 --executable <game>/game_scarlett_master.exe
lforge archive extract <game>/anim.rpf --enter row:159 --row 100 --output clip-car.zcd
lforge archive extract <game>/packs.rpf --enter row:26 --row 255 --output ambient-femalebody.zft
```

Selectors: `anim.rpf!159!100` (`0x559D556C608E3C24.zcd`),
`anim.rpf!159!140` (`0x199559D08BBFEF52.zcd`),
`anim.rpf!159!180` (`0xBC48F896691FA193.zcd`), `anim.rpf!5!19`
(`0x895E7CB6C8730ED9.zcd`), and `packs.rpf!26!255`
(`0xC9888B65009B33B7.zft`).
