# Formats

On-disk structures and parsing rules, grouped by category. [STRUCTURE.md](../STRUCTURE.md#formats) explains the categories and where a format belongs.

| Category                           | Formats                                                  |
| ---------------------------------- | -------------------------------------------------------- |
| [animations](animations/README.md) | Clip dictionary and animation blocks                     |
| [containers](containers/README.md) | RDS5, RPF9                                               |
| [metadata](metadata/README.md)     | 0DRP, ZMAP, ZTYP, RBF0, PSIN `LSCH`, timecycle XML       |
| [resources](resources/README.md)   | RAGE resource serialization                              |
| [unknown](unknown/README.md)       | EDUP, KB2j, KB2n, PSIN, PTFX, SGD5, type 14, GFX\*, ADAT |

[CATALOG.md](CATALOG.md) indexes every observed family with its confidence, population, established structures and remaining unknowns. [CAPABILITY.md](CAPABILITY.md) records what research has established per format. Application capability is owned by `leonida-forge` and is not repeated here. A family appears here once its own document exists; the catalog also lists unidentified payload structures and shared serialization mechanisms that are not formats.
