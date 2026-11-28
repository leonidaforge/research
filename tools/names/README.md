# Name hashes

`refhash.py` computes the two RPF9 name hashes for text you supply:

- `hash64`, the 64-bit path hash, for the 64-bit class;
- `joaat`, the 32-bit key, for the 32-bit class.

Both fold ASCII `A`–`Z` to lower case and `\` to `/`. `names.md` defines the
rules, the class tables and the input-selection rules.

```text
python refhash.py include/ps5_corebvh_rpfs.meta
python refhash.py --stem '$(root)/include/ps5_corebvh_rpfs.meta'
python refhash.py --input references.txt
```

The tool opens no game file and writes nothing. It takes the text to hash as
arguments, so it works with any candidate list.

## Tests

```text
python -m unittest test_refhash
```

The tests carry the published vectors and the three reference paths from
[the specification](../../formats/containers/rpf9/names.md#the-three-initial-keys).
