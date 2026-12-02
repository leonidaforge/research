# Vehicle resources

Vehicle bodies are fragments. A type-3 fragment in an unresolved top-level row of
`levels.rpf` holds the body drawable, and its member drawable can carry a
skeleton. The generic fragment and skeleton layouts, and the transformation rules
that compose a pose, are in [fragments](fragments/README.md) and
[skeletons](skeletons/README.md).

The entity mapping — which row holds which model, the entry naming, the wheel
joint names and hashes, the wheel asset associations and the measured pivots —
is exporter documentation. See `exporter/docs/VEHICLE-PREVIEWS.md`.

## Demonstrated transform

On the `akane_hi.#ft` sample the body's skeleton stores the wheel joints and
their inverse-bind matrices. The pivot of a wheel is the translation row of the
inverted inverse-bind matrix. This confirms the skeleton transform conventions in
[skeletons](skeletons/README.md) on a vehicle sample; it adds no vehicle-specific
encoding.

All findings are **Private-evidence supported** against build `e95020b2`. No
engine loading path was traced.

| Sample         | SHA-256 of the extracted logical bytes                              |
| -------------- | ------------------------------------------------------------------- |
| `akane_hi.#ft` | `EACD1125B0A250210B94F84E41FCD4D187D2BA891C9C73A600146679D2A34D91` |

The digests of the wheel drawables and the per-model pivots are recorded with the
exporter mapping.

