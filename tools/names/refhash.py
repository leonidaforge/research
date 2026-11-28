"""Compute the two RPF9 name hashes for path text.

The rules and the test vectors are in
`formats/containers/rpf9/names.md`. This tool applies the documented
normalization and prints both hashes, so a stored key or a candidate path can be
checked without another implementation.

Use it on text you supply. It opens no game file and writes nothing.
"""

import argparse
import sys

MASK64 = 0xFFFFFFFFFFFFFFFF
MASK32 = 0xFFFFFFFF

C1 = 0x87C37B91114253D5
C2 = 0x4CF5AD432745937F


def fold(byte):
    """ASCII upper case to lower case and `\\` to `/`; every other byte stays."""
    if 0x41 <= byte <= 0x5A:
        return byte + 0x20
    if byte == 0x5C:
        return 0x2F
    return byte


def normalize(text):
    return bytes(fold(byte) for byte in text.encode("utf-8"))


def _rotl(value, count):
    return ((value << count) | (value >> (64 - count))) & MASK64


def _fmix(value):
    value ^= value >> 33
    value = (value * 0xFF51AFD7ED558CCD) & MASK64
    value ^= value >> 33
    value = (value * 0xC4CEB9FE1A85EC53) & MASK64
    return value ^ (value >> 33)


def _mix1(value):
    return (_rotl((value * C1) & MASK64, 31) * C2) & MASK64


def _mix2(value):
    return (_rotl((value * C2) & MASK64, 33) * C1) & MASK64


def hash64(text):
    """MurmurHash3 x64-128, seed 0, first word, over the folded bytes.

    Only the low byte of the length is mixed into the final state, so the
    result equals the standard algorithm below 256 bytes and differs from it
    above. Accepts `str` (UTF-8) or `bytes`.
    """
    data = normalize(text) if isinstance(text, str) else bytes(fold(b) for b in text)
    h1 = 0
    h2 = 0
    blocks = len(data) // 16
    for index in range(blocks):
        block = data[index * 16:(index + 1) * 16]
        k1 = int.from_bytes(block[0:8], "little")
        k2 = int.from_bytes(block[8:16], "little")
        h1 ^= _mix1(k1)
        h1 = (_rotl(h1, 27) + h2) & MASK64
        h1 = (h1 * 5 + 0x52DCE729) & MASK64
        h2 ^= _mix2(k2)
        h2 = (_rotl(h2, 31) + h1) & MASK64
        h2 = (h2 * 5 + 0x38495AB5) & MASK64
    tail = data[blocks * 16:]
    if tail:
        block = tail + bytes(16 - len(tail))
        k1 = int.from_bytes(block[0:8], "little")
        k2 = int.from_bytes(block[8:16], "little")
        if len(tail) > 8:
            h2 ^= _mix2(k2)
        h1 ^= _mix1(k1)
    length = len(data) & 0xFF
    h1 ^= length
    h2 ^= length
    h1 = (h1 + h2) & MASK64
    h2 = (h2 + h1) & MASK64
    return (_fmix(h1) + _fmix(h2)) & MASK64


def joaat(text):
    """Jenkins one-at-a-time, seed 0, over the folded bytes.

    Hashing stops at the first NUL byte. Text that starts with `"` is hashed
    from the next byte up to the next `"` or the end.
    """
    data = normalize(text) if isinstance(text, str) else bytes(fold(b) for b in text)
    quoted = data[:1] == b'"'
    if quoted:
        data = data[1:]
    value = 0
    for byte in data:
        if byte == 0 or (quoted and byte == 0x22):
            break
        value = (value + byte) & MASK32
        value = (value + (value << 10)) & MASK32
        value ^= value >> 6
    value = (value + (value << 3)) & MASK32
    value ^= value >> 11
    return (value + (value << 15)) & MASK32


def stem(text):
    """The text before its last `.`, when it has one."""
    head, separator, _ = text.rpartition(".")
    return head if separator and head else None


def report(text, with_stem):
    print(text)
    print("  normalized  {}".format(normalize(text).decode("utf-8", "backslashreplace")))
    print("  joaat       0x{:08X}".format(joaat(text)))
    print("  hash64      0x{:016X}".format(hash64(text)))
    if with_stem:
        part = stem(text)
        if part is None:
            print("  stem        none")
        else:
            print("  stem        {}".format(part))
            print("  joaat stem  0x{:08X}".format(joaat(part)))
            print("  hash64 stem 0x{:016X}".format(hash64(part)))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("references", nargs="*", help="path text to hash")
    parser.add_argument(
        "--input",
        metavar="FILE",
        help="a UTF-8 file with one reference per line; blank lines are skipped",
    )
    parser.add_argument(
        "--stem",
        action="store_true",
        help="also hash the text before its last dot",
    )
    options = parser.parse_args(argv)
    references = list(options.references)
    if options.input:
        with open(options.input, encoding="utf-8") as handle:
            references.extend(line.rstrip("\r\n") for line in handle if line.strip())
    if not references:
        parser.error("no references given")
    for text in references:
        report(text, options.stem)
    return 0


if __name__ == "__main__":
    sys.exit(main())
