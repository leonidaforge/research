"""Synthetic tests for the block decoder.

The fixtures are built from the documented layout, so a change to the reader
fails here without a game resource. No sample bytes are stored.
"""

import struct

import pytest

import blocks


def push_bits(target: bytearray, bit: int, value: int, width: int) -> int:
    for index in range(width):
        if (value >> index) & 1:
            at = (bit + index) // 8
            if at >= len(target):
                target.extend(b"\0" * (at + 1 - len(target)))
            target[at] |= 1 << ((bit + index) % 8)
    return bit + width


def build_block(
    frames,
    *,
    class0=(),
    class2=(),
    class4=(),
    class7=(),
    class10=(),
    frame_bits=None,
    stride=None,
    extra_table_word=None,
):
    """Assemble one block with the classes the tests need."""
    counts = [0] * blocks.CLASS_COUNT
    counts[0] = len(class0)
    counts[2] = len(class2)
    counts[4] = len(class4)
    counts[7] = len(class7)
    counts[10] = len(class10)

    descriptors = bytearray()
    for _, vector in class0:
        descriptors += struct.pack("<3f", *vector)
    for _, value in class2:
        descriptors += struct.pack("<f", value)
    for _, width, quantum, base, _ in class4:
        descriptors += struct.pack("<Iff", width, quantum, base)
    for raw in class10:
        descriptors += raw

    bits = sum(entry[1] for entry in class4)
    stride = stride if stride is not None else ((bits + 31) // 32) * 4
    stream = bytearray(frames * stride)
    for frame in range(frames):
        bit = 0
        for _, width, _, _, values in class4:
            bit = push_bits(
                memoryview(stream)[frame * stride : (frame + 1) * stride],
                bit,
                values[frame] if frame < len(values) else 0,
                width,
            )

    table = bytearray()
    for slots in (class0, class2, class4):
        if not slots:
            continue
        for slot, _ in slots if slots is not class4 else [(entry[0], None) for entry in class4]:
            table += struct.pack("<H", slot)
        if extra_table_word is not None:
            table += struct.pack("<H", extra_table_word)
        while len(table) % 8:
            table += b"\0\0"
    if class7:
        for slot in class7:
            table += struct.pack("<H", slot)
        while len(table) % 8:
            table += b"\0\0"
    if class10:
        for slot, _ in class10:
            table += struct.pack("<H", slot)
        while len(table) % 8:
            table += b"\0\0"

    index_length = blocks.BLOCK_HEADER_LEN + len(descriptors) + len(stream) + 22 + len(table)
    header = bytearray(blocks.BLOCK_HEADER_LEN)
    struct.pack_into("<I", header, 0x00, 0x12345678)
    struct.pack_into("<I", header, 0x04, index_length - blocks.BLOCK_HEADER_LEN)
    struct.pack_into("<I", header, 0x0C, len(descriptors))
    struct.pack_into("<I", header, 0x10, index_length)
    struct.pack_into("<H", header, 0x14, 2)
    struct.pack_into("<H", header, 0x16, frames)
    struct.pack_into("<H", header, 0x18, stride)
    struct.pack_into("<H", header, 0x1C, bits if frame_bits is None else frame_bits)
    header[0x1E] = blocks.CLASS_COUNT
    counts_bytes = b"".join(struct.pack("<H", count) for count in counts)
    return bytes(header + descriptors + stream + counts_bytes + table)


def test_constant_and_quantised_classes_fill_their_slots():
    data = build_block(
        3,
        class2=[(4, 0.75)],
        class4=[(0, 2, 0.25, 0.0, [0, 1, 2])],
    )
    block = blocks.parse_block(data, 0, 2)
    assert block["frames"] == 3
    assert block["counts"][2] == 1
    assert block["counts"][4] == 1
    assert block["slots"][0] == pytest.approx([0.0, 0.25, 0.5])
    assert block["slots"][4] == pytest.approx([0.75, 0.75, 0.75])


def test_the_omitted_component_is_the_non_negative_root():
    data = build_block(1, class0=[(0, (0.0, 0.6, 0.0))], class7=[3])
    block = blocks.parse_block(data, 0, 1)
    x, y, z, w = (block["slots"][index][0] for index in range(4))
    assert (x, y, z) == pytest.approx((0.0, 0.6, 0.0))
    assert w == pytest.approx(0.8)


def test_a_frame_bit_overrun_is_rejected():
    data = build_block(2, class4=[(0, 3, 0.25, 0.0, [0, 1])], frame_bits=9, stride=1)
    with pytest.raises(blocks.BlockError, match="stride"):
        blocks.parse_block(data, 0, 1)


def test_a_declared_descriptor_region_past_the_end_is_rejected():
    data = bytearray(build_block(2, class2=[(0, 1.0)]))
    struct.pack_into("<I", data, 0x0C, 0x10000)
    with pytest.raises(blocks.BlockError, match="descriptor"):
        blocks.parse_block(bytes(data), 0, 1)


def test_stitch_drops_the_repeated_first_sample_of_a_later_block():
    first = blocks.parse_block(
        build_block(3, class4=[(0, 2, 0.25, 0.0, [0, 1, 2])]), 0, 1
    )
    second = blocks.parse_block(
        build_block(3, class4=[(0, 2, 0.25, 0.0, [3, 1, 2])]), 0, 1
    )
    rows, duplicates = blocks.stitch([first, second], [(0x6686685C, 0x98E1750C, 0)])
    assert [row[0][0] for row in rows] == pytest.approx([0.0, 0.25, 0.5, 0.25, 0.5])
    # The repeated sample is 3 in the second block, which the first block ended
    # one step below; the join reports that difference.
    assert duplicates == [(0.25, 0.0)]


def test_stitch_compares_quaternions_up_to_sign():
    # The same orientation stored with the opposite sign, which is what a block
    # recomputing a positive root produces for a quaternion with w < 0.
    first = {
        "frames": 1,
        "slots": {0: [0.6], 1: [0.0], 2: [0.0], 3: [-0.8]},
    }
    second = {
        "frames": 2,
        "slots": {0: [-0.6, 0.0], 1: [0.0, 0.0], 2: [0.0, 0.0], 3: [0.8, 1.0]},
    }
    _, duplicates = blocks.stitch([first, second], [(0x6686685C, 0x98E1750C, 0)])
    assert duplicates[0][0] == pytest.approx(0.0, abs=1e-6)


def test_class10_rebuilds_a_linear_curve():
    # Nine frames, one superblock, one group of eight samples, a constant delta
    # of one: the integrated position is t(t+1)/2 times the quantum.
    frames = 9
    prefix = bytearray()
    bit = 0
    bit = push_bits(prefix, bit, 0, 3)  # superblock bit offset
    bit = push_bits(prefix, bit, 0, 3)  # anchor
    bit = push_bits(prefix, bit, 0, 2)  # unary run of width two
    bit = push_bits(prefix, bit, 1, 1)
    prefix = bytes(prefix) + b"\0" * (4 - len(prefix))
    lanes = bytearray(32)
    for lane in range(8):
        push_bits(memoryview(lanes)[lane * 4 : lane * 4 + 4], 0, 2, 2)  # zigzag(1) = 2
    body = struct.pack("<IBBBxff", 13, 3, 3, 1, 0.5, 0.0) + prefix + bytes(lanes)
    info = blocks.class10(frames, body)
    assert info["cumulative_ok"]
    assert info["anchors_ok"]
    assert info["values"][0] == pytest.approx(0.0)
    assert info["values"][3] == pytest.approx(3.0)
    assert info["values"][8] == pytest.approx(18.0)
