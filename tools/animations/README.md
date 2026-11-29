# Clip dictionary and animation block reader

`blocks.py` decodes one `crAnimSequence` block, `resource.py` walks a clip
dictionary, and `verify.py` puts the two together so a decoded animation can be
read without the application and compared against it.

The point of the tool is independence. It was written from the format notes in
`formats/animations/README.md`, it is plain Python, and it shares no code with
the Rust decoder in `lforge-rage9`. When `verify.py compare` agrees with a dump
from the application consumer, two implementations of the notes agree, not one
implementation with itself.

## Usage

```sh
python tools/animations/verify.py report  <RESOURCE>
python tools/animations/verify.py compare <RESOURCE> --dump <CSV> [--anim 0xKEY] [--tolerance 1e-5]
python tools/animations/verify.py steps   <RESOURCE> --anim 0xKEY [--track N]
```

Every path is required. There is no default pointing at a game installation and
nothing is written, so the tool cannot modify an input.

`<RESOURCE>` is a `.zcd` or `.zpm` payload as an archive tool extracted it. The
read-only extraction recipe and the selectors of the verified resources are in
`formats/animations/README.md`.

`<CSV>` is written by the application consumer, which owns the other side of the
comparison:

```sh
animation-consumer --animation <RESOURCE> --clip <NAME> --binding <N> --dump-samples <CSV>
```

The comparison reads the columns `source_sample`, `track`, `kind`, `x`, `y`,
`z` and `w` and ignores the rest.

## Output

`report` lists the clips with their bindings, then every animation with its
record offset, name, frame count, duration, track count, block frame counts and
the stitched count. For each class-10 channel it prints the superblock count, the
run and group counts and the two checks, so a channel that fails either one is
visible. Names and timings are printed because record identity is the finding: a
key alone does not identify an animation.

`compare` stitches the blocks, prints the disagreement across every block join
(quaternions compared up to sign), then compares every stored sample against the
dump and reports the component count, the worst deviation and how many
components exceed the tolerance, with the offending tracks. It exits 2 when any
component exceeds the tolerance and 0 otherwise.

`steps` prints the largest consecutive orientation steps of one track, the
median step and the sample indices, which is how a discontinuity in a long
source is located.

## What it does not do

- Classes 3, 6 and 9 were empty in every sampled block and are not implemented.
- A resource with graphics pages is refused; the reader follows a system segment.
- Values beyond the stitched samples are not interpreted, and no interpolation,
  looping or clamping is implemented: this is a reader, not a player.

## Dependencies

Python 3.11 or later, standard library only. The tests use pytest 9.

## Tests

```sh
python -m pytest tools/animations -q
```

The tests build block and dictionary bytes from the documented offsets, so they
run without any game file.
