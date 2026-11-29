"""Independent checks on a decoded clip dictionary.

Three commands, all driven by caller-supplied files:

    python tools/animations/verify.py report  <RESOURCE>
    python tools/animations/verify.py compare <RESOURCE> --dump <CSV> [--anim 0xKEY]
    python tools/animations/verify.py steps   <RESOURCE> --anim 0xKEY [--track N]

`report` prints the clips, their bindings and the animations with their block
layout and record offsets. `compare` stitches the blocks with `blocks.py` and
compares every stored sample against a CSV written by the application consumer
(`animation-consumer --dump-samples`), which is what makes the two
implementations independent: this one is Python and reads the format notes, the
other is Rust and is the code under review. `steps` prints the largest
consecutive orientation steps of one track, which is how the discontinuities of a
long source are located.

The CSV columns the comparison reads are `source_sample`, `track`, `kind`, `x`,
`y`, `z` and `w`. Extra columns are ignored.
"""

import argparse
import csv
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import blocks  # noqa: E402
import resource  # noqa: E402

VALUE_QUATERNION = 0
VALUE_VECTOR3 = 1
BONE_ROTATION = 0x98E1750C


def load(path: Path) -> resource.Resource:
    return resource.Resource(path.read_bytes())


def choose(entry_list, wanted):
    if wanted is None:
        return entry_list[0]
    hits = [entry for entry in entry_list if entry[0] == wanted]
    if not hits:
        raise SystemExit(f"animation {wanted:#010x} is not in this resource")
    return hits[0]


def decode(data: resource.Resource, at: int):
    record = resource.animation(data, at)
    decoded = [
        blocks.parse_block(data.data, offset, len(record["tracks"]))
        for offset in record["blocks"]
    ]
    return record, decoded


def report(path: Path) -> int:
    data = load(path)
    print(f"{path}: {len(data.data)} bytes, name {resource.dictionary_name(data)!r}")
    for key, clip_at in resource.clips(data):
        name = data.text(data.pointer(clip_at + 0x28)) or data.text(
            data.pointer(clip_at + 0x30)
        )
        duration = data.f32(clip_at + 0x78)
        print(f"clip {key:#010x} at +{clip_at:#x} {name!r} duration {duration:.6f} s")
        for index, binding in enumerate(resource.bindings(data, clip_at)):
            span = (
                (binding["end"] - binding["start"]) / binding["rate"]
                if binding["rate"]
                else float("nan")
            )
            print(
                f"  binding {index}: animation {binding['animation']} key "
                f"{binding['animated_key']:#010x} start {binding['start']:.6f} "
                f"end {binding['end']:.6f} rate {binding['rate']:.6f} "
                f"duration {span:.6f} s"
            )
    for key, at in resource.animations(data):
        record, decoded = decode(data, at)
        frame_counts = [block["frames"] for block in decoded]
        stitched = sum(frame_counts) - (len(frame_counts) - 1) if frame_counts else 0
        print(
            f"animation {key:#010x} at +{at:#x} {record['name']!r} "
            f"frames {record['frames']} duration {record['duration']:.6f} "
            f"tracks {len(record['tracks'])} blocks {frame_counts} "
            f"stitched {stitched}"
        )
        for block in decoded:
            for slot, curve in block["curves"]:
                print(
                    f"  class 10 slot {slot}: {curve['superblocks']} anchor(s), "
                    f"{curve['runs']} run(s) for {curve['groups']} group(s), "
                    f"cumulative {curve['cumulative_ok']}, anchors {curve['anchors_ok']}"
                )
    return 0


def read_dump(path: Path):
    rows = []
    with path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            sample = int(row["source_sample"])
            while len(rows) <= sample:
                rows.append({})
            rows[sample][int(row["track"])] = (
                float(row["x"]),
                float(row["y"]),
                float(row["z"]),
                float(row["w"]),
                row["kind"],
            )
    return rows


def angle_between(a, b) -> float:
    dot = abs(sum(x * y for x, y in zip(a, b)))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(x * x for x in b)) or 1.0
    return math.degrees(2.0 * math.acos(min(1.0, dot / norm)))


def compare(path: Path, dump_path: Path, wanted, tolerance: float) -> int:
    data = load(path)
    key, at = choose(resource.animations(data), wanted)
    record, decoded = decode(data, at)
    tracks = record["tracks"]
    rows, duplicates = blocks.stitch(decoded, tracks)
    print(
        f"animation {key:#010x} at +{at:#x} {record['name']!r}: "
        f"{len(record['blocks'])} block(s) {[b['frames'] for b in decoded]}, "
        f"declared {record['frames']}, stitched {len(rows)}, {len(tracks)} track(s)"
    )
    for index, (quaternion, translation) in enumerate(duplicates):
        print(
            f"block boundary {index}: quaternion {quaternion:.3e} (up to sign), "
            f"translation {translation:.3e}"
        )
    dumped = read_dump(dump_path)
    present = [sample for sample in range(len(dumped)) if dumped[sample]]
    if present:
        print(f"dump covers samples {present[0]}..{present[-1]} ({len(present)})")
    worst_by_track = [0.0] * len(tracks)
    compared = 0
    mismatches = 0
    for sample in range(min(len(dumped), len(rows))):
        for track in range(len(tracks)):
            values = dumped[sample].get(track)
            if values is None:
                continue
            width = 3 if values[4] == "translation" else 4
            for component in range(width):
                delta = abs(values[component] - rows[sample][track][component])
                worst_by_track[track] = max(worst_by_track[track], delta)
                compared += 1
                if delta > tolerance:
                    mismatches += 1
    worst = max(worst_by_track, default=0.0)
    print(
        f"compared {compared} component(s): worst {worst:.3e}, "
        f"{mismatches} above {tolerance:.0e}"
    )
    for track, value in enumerate(worst_by_track):
        if value > tolerance:
            target, channel, _ = tracks[track]
            print(f"  track {track} target {target:#010x} channel {channel:#010x}: {value:.3e}")
    return 0 if mismatches == 0 else 2


def steps(path: Path, wanted, track: int) -> int:
    data = load(path)
    key, at = choose(resource.animations(data), wanted)
    record, decoded = decode(data, at)
    tracks = record["tracks"]
    rows, _ = blocks.stitch(decoded, tracks)
    angles = [angle_between(rows[i][track], rows[i + 1][track]) for i in range(len(rows) - 1)]
    ordered = sorted(range(len(angles)), key=lambda index: angles[index], reverse=True)
    print(
        f"animation {key:#010x} track {track} channel {tracks[track][1]:#010x} "
        f"over {len(rows)} sample(s)"
    )
    for index in ordered[:10]:
        print(f"  {angles[index]:9.4f} deg between stitched {index} and {index + 1}")
    middle = sorted(angles)[len(angles) // 2] if angles else 0.0
    print(f"  median step {middle:.4f} deg, largest {angles[ordered[0]] if angles else 0.0:.4f}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    subparsers = parser.add_subparsers(dest="command", required=True)

    reporter = subparsers.add_parser("report", help="clips, bindings and animations")
    reporter.add_argument("resource", type=Path)

    comparer = subparsers.add_parser("compare", help="compare against a consumer dump")
    comparer.add_argument("resource", type=Path)
    comparer.add_argument("--dump", type=Path, required=True)
    comparer.add_argument("--anim", type=lambda value: int(value, 0), default=None)
    comparer.add_argument("--tolerance", type=float, default=1e-5)

    stepper = subparsers.add_parser("steps", help="largest consecutive orientation steps")
    stepper.add_argument("resource", type=Path)
    stepper.add_argument("--anim", type=lambda value: int(value, 0), required=True)
    stepper.add_argument("--track", type=int, default=0)

    options = parser.parse_args(argv)
    if options.command == "report":
        return report(options.resource)
    if options.command == "compare":
        return compare(options.resource, options.dump, options.anim, options.tolerance)
    return steps(options.resource, options.anim, options.track)


if __name__ == "__main__":
    sys.exit(main())
