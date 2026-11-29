"""Synthetic tests for the dictionary walk.

One clip, one binding and one animation are assembled from the documented
offsets, so the reader is pinned without a game resource.
"""

import struct

import pytest

import resource

HEAD = 0x80
NODE_LEN = 24
CLIP_LEN = 0x80
BINDING_LEN = 0x38


class Builder:
    def __init__(self):
        self.data = bytearray(HEAD)
        self.cursor = HEAD

    def alloc(self, length, align=8):
        while self.cursor % align:
            self.cursor += 1
        at = self.cursor
        self.cursor += length
        if self.cursor > len(self.data):
            self.data.extend(b"\0" * (self.cursor - len(self.data)))
        return at

    def u16(self, at, value):
        struct.pack_into("<H", self.data, at, value)

    def u32(self, at, value):
        struct.pack_into("<I", self.data, at, value)

    def f32(self, at, value):
        struct.pack_into("<f", self.data, at, value)

    def pointer(self, at, target):
        struct.pack_into("<Q", self.data, at, resource.SYSTEM_BIT | target)

    def text(self, value):
        at = self.alloc(len(value) + 1)
        self.data[at : at + len(value)] = value.encode()
        return at


def fixture():
    state = Builder()
    dictionary_name = state.text("test@dictionary")
    clip_name = state.text("pack:/test_clip.clip")
    animation_name = state.text("pack:/test.anim")
    animation_dictionary_name = state.text("test@dictionary-0")

    page_map = state.alloc(16)
    buckets = state.alloc(8)
    node = state.alloc(NODE_LEN)
    clip = state.alloc(CLIP_LEN)
    holder = state.alloc(16)
    binding = state.alloc(BINDING_LEN)
    animation_record = state.alloc(0x70)
    track_array = state.alloc(12)
    block_array = state.alloc(8)
    block = state.alloc(0x20)
    dictionary_array = state.alloc(16)
    animation_dictionary = state.alloc(0x60)
    animation_buckets = state.alloc(8)
    animation_node = state.alloc(NODE_LEN)

    state.pointer(0x08, page_map)
    state.data[page_map + 8] = 1
    state.data[page_map + 9] = 0
    state.pointer(0x38, dictionary_name)
    state.u16(0x40, 15)
    state.u16(0x42, 16)
    state.pointer(0x48, buckets)
    state.u32(0x50, 1)
    state.u32(0x58, 1)
    state.u32(0x68, 0x0BADF00D)
    state.u32(0x6C, 2)
    state.pointer(0x70, dictionary_array)
    state.u16(0x78, 1)
    state.u16(0x7A, 1)

    state.pointer(buckets, node)
    state.u32(node, 0xC0DE1234)
    state.pointer(node + 8, clip)
    state.pointer(clip + 0x28, clip_name)
    state.u16(clip + 0x30, 21)
    state.f32(clip + 0x78, 1.833333)
    state.pointer(clip + 0x68, holder)
    state.pointer(holder, binding)
    state.u16(holder + 8, 1)
    state.u16(holder + 10, 1)
    state.pointer(binding, animation_record)
    state.u32(binding + 8, 0xDFC80BC1)
    state.f32(binding + 0x28, 2.866667)
    state.f32(binding + 0x2C, 4.7)
    state.f32(binding + 0x30, 1.0)

    state.pointer(dictionary_array, animation_dictionary)
    state.u32(dictionary_array + 8, 0x11112222)
    state.u32(dictionary_array + 12, 1)
    state.pointer(animation_dictionary + 0x38, animation_dictionary_name)
    state.pointer(animation_dictionary + 0x48, animation_buckets)
    state.u32(animation_dictionary + 0x50, 1)
    state.u32(animation_dictionary + 0x58, 1)
    state.pointer(animation_buckets, animation_node)
    state.u32(animation_node, 0xDFC80BC1)
    state.pointer(animation_node + 8, animation_record)

    state.u16(animation_record + 0x20, 0x0140)
    state.u16(animation_record + 0x24, 2)
    state.u16(animation_record + 0x26, 15)
    state.f32(animation_record + 0x28, 4.7)
    state.u32(animation_record + 0x2C, 0x5EED)
    state.pointer(animation_record + 0x30, animation_name)
    state.pointer(animation_record + 0x50, block_array)
    state.u16(animation_record + 0x58, 1)
    state.pointer(animation_record + 0x60, track_array)
    state.u16(animation_record + 0x68, 1)
    state.pointer(block_array, block)
    state.u32(track_array, 0x6686685C)
    state.u32(track_array + 4, 0x98E1750C)
    state.u32(track_array + 8, 0)
    return bytes(state.data), {
        "clip": clip,
        "binding": binding,
        "animation": animation_record,
        "block": block,
    }


def test_the_dictionary_walk_reaches_every_record():
    data, at = fixture()
    res = resource.Resource(data)
    assert resource.dictionary_name(res) == "test@dictionary"

    clips = resource.clips(res)
    assert len(clips) == 1
    key, clip_at = clips[0]
    assert key == 0xC0DE1234
    assert clip_at == at["clip"]
    assert res.text(res.pointer(clip_at + 0x28)) == "pack:/test_clip.clip"
    assert res.f32(clip_at + 0x78) == pytest.approx(1.833333, abs=1e-6)

    bindings = resource.bindings(res, clip_at)
    assert len(bindings) == 1
    assert bindings[0]["animation"] == at["animation"]
    assert bindings[0]["animated_key"] == 0xDFC80BC1
    assert bindings[0]["start"] == pytest.approx(2.866667, abs=1e-5)
    assert bindings[0]["rate"] == pytest.approx(1.0)

    animations = resource.animations(res)
    assert animations == [(0xDFC80BC1, at["animation"])]

    record = resource.animation(res, at["animation"])
    assert record["name"] == "pack:/test.anim"
    assert record["frames"] == 2
    assert record["duration"] == pytest.approx(4.7, abs=1e-5)
    assert record["tracks"] == [(0x6686685C, 0x98E1750C, 0)]
    assert record["blocks"] == [at["block"]]


def test_a_resource_without_a_page_map_is_rejected():
    data, _ = fixture()
    with pytest.raises(resource.ResourceError, match="page map"):
        resource.Resource(b"\0" * len(data))


def test_a_map_cycle_is_bounded():
    data, _ = fixture()
    mutable = bytearray(data)
    res = resource.Resource(data)
    buckets = res.pointer(0x48)
    first = res.pointer(buckets)
    struct.pack_into("<Q", mutable, first + 16, resource.SYSTEM_BIT | first)
    with pytest.raises(resource.ResourceError, match="map nodes"):
        resource.map_entries(resource.Resource(bytes(mutable)), buckets, 1)
