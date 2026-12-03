# Timecycle evidence

Findings for weather and timecycle XML. The specification is
[formats/metadata/timecycle](../../formats/metadata/timecycle/README.md).

Build `e95020b2`. Paths are relative to the game root.

## Samples

| Sample | Locator | Size | What it establishes |
| --- | --- | --- | --- |
| Weather index | `common.rpf!data/levels/americas/weather.xml`, row 144 | 212,258 bytes | 25 weather files, 25 weather types, 2 weather cycles |
| Sunny cycle | `common.rpf!data/timecycle/w_sunny.xml`, row 177 | 391,726 bytes | Two regions, 1,142 parameters, 13 values |

The `common.rpf!data/timecycle` folder holds 77 entries: 26 `w_*` files, one
`underwater_deep.xml`, 45 `tc_mods_*` files, four `timecycle_mods_*` files and
`tc_files.meta`.

## Findings

| ID | Finding | Method | Confidence | Limits |
| --- | --- | --- | --- | --- |
| TIME-F01 | Cycle files are XML with a version-2 `timecycle_keyframe_data` root | XML decode of `w_sunny.xml` | Confirmed (sample) | One cycle file |
| TIME-F02 | `w_sunny.xml` has two regions, 1,142 parameters per region and 13 values per parameter | XML element counts | Confirmed (sample) | One cycle file |
| TIME-F03 | `weather.xml` lists 25 weather timecycle files, 25 weather types and 2 weather cycles | XML element counts | Confirmed | One build |
| TIME-F04 | `sun_direction_*` and `moon_direction_*` are constant overrides, not a sun path | 13 keyframes in `w_sunny.xml` | Confirmed (sample) | One cycle file |
| TIME-F05 | Keyframe times and interpolation are not decoded | No decoded time table | Unknown | Not investigated |
| TIME-F06 | Shader and material coupling is not decoded | No decoded shader mapping | Unknown | Not investigated |

## Corrections

An earlier investigation note gave 20 weather files and 2 regions. The
`weather.xml` index lists 25 weather timecycle files, and the two regions are
inside one cycle file (`GLOBAL` and `URBAN`), not two weather regions. The
counts here supersede the earlier note.

## Open questions

- keyframe time values and interpolation;
- weather selection at a world position;
- modification-list semantics;
- actual sun and moon direction;
- shader-to-parameter mapping.
