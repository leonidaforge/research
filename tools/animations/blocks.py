"""Decode one `crAnimSequence` block of a GTA VI clip dictionary.

This is the independent reference the Rust decoder is checked against. It reads
the block header, the descriptor region, the eleven class target tables, the
per-frame bit stream and every channel class the corpus uses, and it stitches
blocks itself. It shares no code with the application.

The classes are the ones the sampled rows carry:

- 0: three constants and a quaternion component derived from them.
- 1: three constants.
- 2: one constant.
- 4: one quantised value per frame.
- 5: one table index per frame.
- 7: three stored quaternion components, the fourth reconstructed.
- 8: four stored components, normalised.
- 10: a 64-frame superblock integer curve.

Classes 3, 6 and 9 were empty in every sampled block and are not implemented.
"""

import math
import struct

BLOCK_HEADER_LEN = 0x20
CLASS_COUNT = 11
SLOTS_PER_TRACK = 4


class BlockError(Exception):
    """The block does not follow the observed layout."""


def u16(data: bytes, at: int) -> int:
    return struct.unpack_from("<H", data, at)[0]


def u32(data: bytes, at: int) -> int:
    return struct.unpack_from("<I", data, at)[0]


def f32(data: bytes, at: int) -> float:
    return struct.unpack_from("<f", data, at)[0]


def read_bits(data: bytes, bit: int, width: int) -> int:
    """Little-endian bit order within each byte, as the per-frame stream uses."""
    if width == 0:
        return 0
    value = 0
    byte = bit >> 3
    shift = bit & 7
    for index in range(8):
        if byte + index < len(data):
            value |= data[byte + index] << (index * 8)
    mask = (1 << width) - 1 if width < 64 else (1 << 64) - 1
    return (value >> shift) & mask


def msb_length(data: bytes) -> int:
    """Bits up to the highest set bit, which is where the class-10 prefix ends."""
    for index in range(len(data) - 1, -1, -1):
        if data[index]:
            return index * 8 + data[index].bit_length()
    return 0


def zigzag(value: int) -> int:
    return (value >> 1) ^ -(value & 1)


def class10(frames: int, raw: bytes):
    """Rebuild one 64-frame superblock curve.

    Returns the decoded values and the checks that accepted them: the unary run
    widths must cover every group and the integrated values must land on the
    next superblock's anchor.
    """
    dwords = u32(raw, 0)
    if dwords * 4 > len(raw):
        raise BlockError("class 10 channel runs past its dwords")
    offset_bits, anchor_bits, lane_bytes = raw[4], raw[5], raw[6]
    quantum = f32(raw, 8)
    base = f32(raw, 12)
    prefix_dwords = dwords - 4 - 8 * lane_bytes
    prefix = raw[16 : 16 + prefix_dwords * 4]
    lane_base = 16 + prefix_dwords * 4
    lanes = [bytearray(lane_bytes * 4) for _ in range(8)]
    for sample in range(lane_bytes):
        for lane in range(8):
            at = lane_base + (sample * 8 + lane) * 4
            lanes[lane][sample * 4 : sample * 4 + 4] = raw[at : at + 4]
    superblocks = -(-frames // 64)
    offsets = [read_bits(prefix, index * offset_bits, offset_bits) for index in range(superblocks)]
    anchors = [
        read_bits(prefix, superblocks * offset_bits + index * anchor_bits, anchor_bits)
        for index in range(superblocks)
    ]
    top = msb_length(prefix)
    groups = -(-(frames - 1) // 8)
    runs = []
    position = superblocks * (offset_bits + anchor_bits)
    while position < top:
        zeros = 0
        while position < top and read_bits(prefix, position, 1) == 0:
            zeros += 1
            position += 1
        if position < top:
            position += 1
            runs.append(zeros)
    cumulative = len(runs) == groups
    if cumulative:
        for superblock, expected in enumerate(offsets):
            if sum(runs[: superblock * 8]) != expected:
                cumulative = False
    deltas = []
    bit = 0
    for width in runs:
        for lane in lanes:
            deltas.append(zigzag(read_bits(lane, bit, width)))
        bit += width
    integers = [0] * frames
    anchors_ok = True
    for superblock in range(superblocks):
        start = superblock * 64
        position = anchors[superblock]
        velocity = 0
        if start < frames:
            integers[start] = position
        for frame in range(start + 1, min(frames, start + 64)):
            velocity += deltas[frame - 1] if frame - 1 < len(deltas) else 0
            position += velocity
            integers[frame] = position
        if superblock + 1 < superblocks:
            velocity += deltas[start + 63] if start + 63 < len(deltas) else 0
            position += velocity
            if position != anchors[superblock + 1]:
                anchors_ok = False
    return {
        "dwords": dwords,
        "offset_bits": offset_bits,
        "anchor_bits": anchor_bits,
        "lanes": lane_bytes,
        "quantum": quantum,
        "base": base,
        "superblocks": superblocks,
        "groups": groups,
        "runs": len(runs),
        "cumulative_ok": cumulative,
        "anchors_ok": anchors_ok,
        "values": [base + value * quantum for value in integers],
    }


def parse_block(data: bytes, at: int, track_count: int):
    """Decode one block into four float slots per track."""
    if at + BLOCK_HEADER_LEN > len(data):
        raise BlockError(f"block header at 0x{at:x} runs past the end")
    signature = u32(data, at)
    size = u32(data, at + 4)
    descriptor_bytes = u32(data, at + 0x0C)
    index_end = u32(data, at + 0x10)
    version = u16(data, at + 0x14)
    frames = u16(data, at + 0x16)
    stride = u16(data, at + 0x18)
    frame_bits = u16(data, at + 0x1C)
    classes = data[at + 0x1E]
    seek = data[at + 0x1F]
    descriptor_end = at + BLOCK_HEADER_LEN + descriptor_bytes
    if descriptor_end > len(data):
        raise BlockError("the descriptor region runs past the end")
    counts_at = descriptor_end + frames * stride
    if counts_at + 2 * CLASS_COUNT > len(data):
        raise BlockError("the class counts run past the end")
    counts = [u16(data, counts_at + index * 2) for index in range(CLASS_COUNT)]
    position = counts_at + 2 * CLASS_COUNT
    targets = []
    for count in counts:
        slots = []
        if count:
            if position + count * 2 > len(data):
                raise BlockError("a class target table runs past the end")
            for index in range(count):
                slots.append(u16(data, position + index * 2))
            position += ((count + 3) & ~3) * 2
        targets.append(slots)
    total_end = at + BLOCK_HEADER_LEN + size
    cursor = at + BLOCK_HEADER_LEN
    slots = {}
    width = max(track_count * SLOTS_PER_TRACK, 4)

    def take(length: int) -> int:
        nonlocal cursor
        if cursor + length > descriptor_end:
            raise BlockError("a descriptor overruns the declared descriptor region")
        start = cursor
        cursor += length
        return start

    for slot in targets[0]:
        start = take(12)
        x, y, z = f32(data, start), f32(data, start + 4), f32(data, start + 8)
        w = math.sqrt(max(0.0, 1.0 - (x * x + y * y + z * z)))
        for component, value in enumerate((x, y, z, w)):
            slots[slot + component] = [value] * frames
    for slot in targets[1]:
        start = take(12)
        for component in range(3):
            slots[slot + component] = [f32(data, start + component * 4)] * frames
    for slot in targets[2]:
        start = take(4)
        slots[slot] = [f32(data, start)] * frames
    quantised = []
    for _ in targets[4]:
        start = take(12)
        quantised.append((u32(data, start), f32(data, start + 4), f32(data, start + 8)))
    indexed = []
    for _ in targets[5]:
        index_bits = u32(data, cursor)
        value_bits = u32(data, cursor + 4)
        table_dwords = u32(data, cursor + 8)
        quantum = f32(data, cursor + 12)
        base = f32(data, cursor + 16)
        start = take(20 + table_dwords * 4)
        packed = data[start + 20 : start + 20 + table_dwords * 4]
        entries = (table_dwords * 32) // value_bits if value_bits else 0
        table = [
            base + read_bits(packed, index * value_bits, value_bits) * quantum
            for index in range(entries)
        ]
        indexed.append((index_bits, table))
    curves = []
    for slot in targets[10]:
        dwords = u32(data, cursor)
        start = take(dwords * 4)
        info = class10(frames, data[start : start + dwords * 4])
        curves.append((slot, info))
        slots[slot] = info["values"]

    frame_base = at + BLOCK_HEADER_LEN + descriptor_bytes
    bits = frame_bits + sum(entry[0] for entry in indexed)
    if bits > stride * 8:
        raise BlockError(f"{bits} frame bits exceed the {stride * 8}-bit stride")
    for frame in range(frames):
        stream = data[frame_base + frame * stride : frame_base + (frame + 1) * stride]
        bit = 0
        for index, slot in enumerate(targets[4]):
            width_bits, quantum, base = quantised[index]
            raw = read_bits(stream, bit, width_bits)
            bit += width_bits
            slots.setdefault(slot, [0.0] * frames)[frame] = base + raw * quantum
        for index, slot in enumerate(targets[5]):
            width_bits, table = indexed[index]
            raw = read_bits(stream, bit, width_bits)
            bit += width_bits
            slots.setdefault(slot, [0.0] * frames)[frame] = (
                table[raw] if raw < len(table) else float("nan")
            )
    for slot in targets[7]:
        base = slot & ~3
        component = slot & 3
        for frame in range(frames):
            stored = [
                slots.get(base + index, [0.0] * frames)[frame] for index in range(3)
            ]
            root = math.sqrt(max(0.0, 1.0 - sum(value * value for value in stored)))
            quaternion = list(stored)
            quaternion.insert(component, root)
            norm = math.sqrt(sum(value * value for value in quaternion)) or 1.0
            for index in range(4):
                slots.setdefault(base + index, [0.0] * frames)[frame] = (
                    quaternion[index] / norm
                )
    for slot in targets[8]:
        base = slot & ~3
        for frame in range(frames):
            quaternion = [
                slots.get(base + index, [0.0] * frames)[frame] for index in range(4)
            ]
            norm = math.sqrt(sum(value * value for value in quaternion)) or 1.0
            for index in range(4):
                slots[base + index][frame] = quaternion[index] / norm
    return {
        "at": at,
        "signature": signature,
        "version": version,
        "frames": frames,
        "stride": stride,
        "frame_bits": frame_bits,
        "classes": classes,
        "seek": seek,
        "counts": counts,
        "targets": targets,
        "slots": slots,
        "width": width,
        "curves": curves,
        "descriptor_used": cursor - (at + BLOCK_HEADER_LEN),
        "descriptor_size": descriptor_bytes,
        "index_end": position - at,
        "declared_end": index_end,
        "total_size": size,
        "trailer": total_end - (at + index_end),
    }


def stitch(blocks, tracks):
    """Samples per track over the whole animation.

    The first sample of every later block repeats the last sample of the block
    before it, so it is dropped. The two copies carry their own block's
    quantisation, and a quaternion component can repeat with the opposite sign
    because the omitted component is reconstructed as the non-negative root, so
    quaternions are compared up to sign.

    Returns the stitched rows and, per join, the worst disagreement by value
    type: `(quaternion, translation)`.
    """
    rows = []
    duplicates = []
    for index, block in enumerate(blocks):
        first = 0 if index == 0 else 1
        for frame in range(first, block["frames"]):
            rows.append(
                [
                    tuple(
                        block["slots"].get(
                            track * SLOTS_PER_TRACK + component,
                            [0.0] * block["frames"],
                        )[frame]
                        for component in range(4)
                    )
                    for track in range(len(tracks))
                ]
            )
        if index:
            previous = blocks[index - 1]
            last = previous["frames"] - 1
            worst = {0: 0.0, 1: 0.0}
            for track, (_, _, value_type) in enumerate(tracks):
                width = 3 if value_type == 1 else 4
                left = [
                    previous["slots"].get(
                        track * SLOTS_PER_TRACK + component,
                        [0.0] * previous["frames"],
                    )[last]
                    for component in range(width)
                ]
                right = [
                    block["slots"].get(
                        track * SLOTS_PER_TRACK + component,
                        [0.0] * block["frames"],
                    )[0]
                    for component in range(width)
                ]
                direct = max(abs(a - b) for a, b in zip(left, right))
                if value_type == 0:
                    flipped = max(abs(a + b) for a, b in zip(left, right))
                    worst[0] = max(worst[0], min(direct, flipped))
                else:
                    worst[1] = max(worst[1], direct)
            duplicates.append((worst[0], worst[1]))
    return rows, duplicates
