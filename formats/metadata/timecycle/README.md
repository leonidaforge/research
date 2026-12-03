# Timecycle XML

Weather and time-of-day parameter files. The installation stores them as XML
payloads, not as `0DRP` documents. They are grouped with metadata here
because they carry the parameters that a world viewer needs for lighting and
atmosphere.

## Identification

| Property | Value | Confidence |
| --- | --- | --- |
| Location | `common.rpf!data/timecycle/` | Confirmed |
| Format | XML with `timecycle_keyframe_data` root, version 2 | Confirmed (sample) |
| Weather index | `common.rpf!data/levels/americas/weather.xml`, row 144 | Confirmed |
| Weather list count | 25 cycle file names and 25 weather types | Confirmed |
| Weather cycles | 2: `SUNNY`, `HIGHPRESSURE` | Confirmed |

The `data/timecycle` folder holds 77 entries: 26 `w_*` cycle files, one
`underwater_deep.xml`, 45 `tc_mods_*.xml`, four `timecycle_mods_*.xml` and
`tc_files.meta`. The 25 files named by `weather.xml` are the weather cycles.
Some `w_cloudscape_*` files are not in that list; their references were not
traced.

## weather.xml

`weather.xml` is a `CContentsOfWeatherXmlFile` document. It holds:

- `WeatherTimeCycleFileNames`, 25 `COMMON:/DATA/TIMECYCLE/...` paths;
- `WeatherTypeDatas`, 25 weather records with wind, rain, snow, fog, ocean,
  puddle and accumulation fields;
- `WeatherCycles`, two entries (`SUNNY`, `HIGHPRESSURE`) with a time
  multiplier;
- `WeatherTypes`, 168 named types with short names and modification lists;
- modification lists for atmosphere, precipitation, temperature, humidity,
  wind, fetch, misc and niceness.

The element names and counts are Confirmed. The runtime effect of a
modification list and the selection of a weather type at a position are
Unknown.

## Cycle file

A cycle file has a `timecycle_keyframe_data` root with `version="2.000000"`.
`High_Level_Vars` holds 21 scalar values. Each weather node holds one or more
region nodes; in `w_sunny.xml` the regions are `GLOBAL` and `URBAN`.

Each region holds 1,142 parameters, and each parameter holds 13 values. The
sample is Confirmed for `w_sunny.xml`; other cycle files need not have the
same counts.

The 13 values are keyframes, but the stored keyframe times are not decoded.
The value order and the mapping from a value to a time of day are Unknown.
A viewer MUST NOT assume that the first value is midnight or that the 13
values are evenly spaced.

## Sun and moon direction

`sun_direction_x`, `sun_direction_y` and `sun_direction_z` are present, but in
the sampled `w_sunny.xml` they are constant `(0, -1, 0)` across all 13
keyframes. `moon_direction_*` is also constant. The paired
`sun_direction_override` and `moon_direction_override` values are zero.

These fields are constant overrides, not the actual sun path. A world viewer
MUST NOT derive sun position from them. The same applies to the moon fields.
The actual directional-light direction is established by another mechanism
that was not decoded.

## Shader and material coupling

The parameter names include values such as `lod_mult_*`,
`terrain_tessellation_*`, `hair_*` and `dist_light_size_min`. The names are
stored strings and are Confirmed as names. How a shader consumes a parameter,
which parameters affect a given material, and whether the engine interpolates
between keyframes are Unknown.

## What this page does not establish

- keyframe time values or interpolation;
- weather selection at a world position;
- the runtime effect of modification lists;
- the actual sun or moon direction;
- shader-to-parameter mapping;
- behaviour on a build other than the sampled one.

## Generation comparison

GTA V timecycle files use a keyframe XML model with named parameters and
per-region values. That description suggested the `timecycle_keyframe_data`
shape and the parameter/keyframe split checked here. It does not establish
VI's keyframe times, region set, parameter set or shader mapping. The VI
sample has 13 values per parameter and two regions in `w_sunny.xml`; those
counts MUST be read from the files, not assumed from an earlier generation.

## Findings

| ID | Finding | Confidence | Evidence |
| --- | --- | --- | --- |
| TIME-F01 | Cycle files are XML with a version-2 `timecycle_keyframe_data` root | Confirmed (sample) | `w_sunny.xml` row 177 |
| TIME-F02 | `w_sunny.xml` has two regions, 1,142 parameters and 13 values per parameter | Confirmed (sample) | XML element counts |
| TIME-F03 | `weather.xml` lists 25 weather timecycle files and 2 weather cycles | Confirmed | `weather.xml` row 144 |
| TIME-F04 | `sun_direction_*` and `moon_direction_*` are constant overrides, not a sun path | Confirmed (sample) | 13 keyframes in `w_sunny.xml` |
| TIME-F05 | Keyframe times and interpolation are not decoded | Unknown | No decoded time table |
| TIME-F06 | Shader and material coupling is not decoded | Unknown | No decoded shader mapping |
