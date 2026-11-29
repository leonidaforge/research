"""Walk a GTA VI clip dictionary resource without a game installation.

The reader is deliberately small and independent of the Rust decoder: it reads
the page map, follows system pointers and returns the records the format notes
describe. Every offset is system-relative, so the same code reads a `.zcd` or
`.zpm` payload as an archive tool extracted it.

Input is caller-supplied bytes. Nothing here knows a game path.
"""

import struct

SYSTEM_BIT = 0x50000000
OFFSET_MASK = 0x0FFFFFFF
MAX_MAP_NODES = 1 << 16
MAX_NAME = 512

HEADER_LEN = 0x80
TRACK_LEN = 12
BINDING_LEN = 0x38


class ResourceError(Exception):
    """The bytes do not hold a structure this reader can follow."""


class Resource:
    """A RAGE resource whose system segment carries the dictionary."""

    def __init__(self, data: bytes):
        self.data = data
        page_map = self.raw_u64(0x08)
        if (page_map >> 28) != 5:
            raise ResourceError("the head carries no system page map")
        self.page_map = page_map & OFFSET_MASK
        self.system_pages = self.u8(self.page_map + 8)
        self.graphics_pages = self.u8(self.page_map + 9)
        if self.graphics_pages:
            raise ResourceError(
                f"{self.graphics_pages} graphics page(s): this reader follows a system segment only"
            )

    def slice(self, at: int, length: int) -> bytes:
        if at < 0 or length < 0 or at + length > len(self.data):
            raise ResourceError(f"read past the end: {length} byte(s) at 0x{at:x}")
        return self.data[at : at + length]

    def u8(self, at: int) -> int:
        return self.slice(at, 1)[0]

    def u16(self, at: int) -> int:
        return struct.unpack("<H", self.slice(at, 2))[0]

    def u32(self, at: int) -> int:
        return struct.unpack("<I", self.slice(at, 4))[0]

    def u64(self, at: int) -> int:
        return struct.unpack("<Q", self.slice(at, 8))[0]

    def f32(self, at: int) -> float:
        return struct.unpack("<f", self.slice(at, 4))[0]

    def raw_u64(self, at: int) -> int:
        return struct.unpack_from("<Q", self.data, at)[0]

    def pointer(self, at: int):
        """The system offset a pointer field names, or None when it is null."""
        value = self.u64(at)
        if (value >> 28) != 5:
            return None
        offset = value & OFFSET_MASK
        return offset if offset < len(self.data) else None

    def text(self, at):
        if at is None:
            return None
        end = self.data.find(b"\0", at, at + MAX_NAME)
        if end < 0:
            return None
        return self.data[at:end].decode("utf-8", "replace")


def map_entries(resource: Resource, buckets: int, count: int):
    """Every (key, value offset) pair in a bucket array."""
    if buckets is None:
        return []
    entries = []
    seen = 0
    for index in range(count):
        node = resource.pointer(buckets + index * 8)
        while node is not None:
            seen += 1
            if seen > MAX_MAP_NODES:
                raise ResourceError(f"more than {MAX_MAP_NODES} map nodes")
            value = resource.pointer(node + 8)
            if value is not None:
                entries.append((resource.u32(node), value))
            node = resource.pointer(node + 16)
    return entries


def dictionary_name(resource: Resource):
    return resource.text(resource.pointer(0x38))


def clips(resource: Resource):
    """Clip records, in map order."""
    return map_entries(resource, resource.pointer(0x48), resource.u32(0x50))


def bindings(resource: Resource, clip_at: int):
    """The bindings of one clip record."""
    holder = resource.pointer(clip_at + 0x68)
    if holder is None:
        return []
    array = resource.pointer(holder)
    count = resource.u16(holder + 8)
    if array is None:
        return []
    out = []
    for index in range(count):
        entry = array + index * BINDING_LEN
        out.append(
            {
                "animation": resource.pointer(entry),
                "animated_key": resource.u32(entry + 8),
                "start": resource.f32(entry + 0x28),
                "end": resource.f32(entry + 0x2C),
                "rate": resource.f32(entry + 0x30),
            }
        )
    return out


def animations(resource: Resource):
    """(key, record offset) for every animation in the animation dictionaries."""
    array = resource.pointer(0x70)
    count = resource.u16(0x78)
    if array is None:
        return []
    out = []
    for index in range(count):
        entry = array + index * 16
        dictionary = resource.pointer(entry)
        if dictionary is None:
            continue
        out.extend(
            map_entries(
                resource,
                resource.pointer(dictionary + 0x48),
                resource.u32(dictionary + 0x50),
            )
        )
    return out


def animation(resource: Resource, at: int):
    """One animation record: timing, tracks and the block offsets."""
    frames = resource.u16(at + 0x24)
    blocks_at = resource.pointer(at + 0x50)
    block_count = resource.u16(at + 0x58)
    tracks_at = resource.pointer(at + 0x60)
    track_count = resource.u16(at + 0x68)
    tracks = []
    if tracks_at is not None:
        for index in range(track_count):
            record = tracks_at + index * TRACK_LEN
            tracks.append(
                (
                    resource.u32(record),
                    resource.u32(record + 4),
                    resource.u32(record + 8),
                )
            )
    blocks = []
    if blocks_at is not None:
        for index in range(block_count):
            blocks.append(resource.pointer(blocks_at + index * 8))
    return {
        "at": at,
        "name": resource.text(resource.pointer(at + 0x30)),
        "frames": frames,
        "duration": resource.f32(at + 0x28),
        "flags": resource.u16(at + 0x20),
        "signature": resource.u32(at + 0x2C),
        "tracks": tracks,
        "blocks": blocks,
    }
