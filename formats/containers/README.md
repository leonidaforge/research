# Containers

Formats that group or index several assets or records. Each format has its own directory here, see [STRUCTURE.md](../../STRUCTURE.md#flat-container-directories).

| Format | Used for | Status |
|---|---|---|
| [RPF9](rpf9/README.md) | GTA VI archives | Metadata layout and schema addressing known. Native TOC extraction works for stored, chunked and payload-transformed rows; every transformed entry of the installation decodes (RPF9-F157). Name resolution needs an external candidate list. |
| [RDS5](rds5/README.md) | RDS5 containers observed with the `.ttpf` extension | Header, records and ETPF extent known. `0x00` stored and `0x20` zlib blocks decode; six storage classes and several entry meanings remain unidentified. Sampled formats 28, 71/72, 80, 98 and 99 decode after the tile reorder. |
| [ZSCRIPT](zscript/README.md) | Compiled script payloads | Resource framing, the constant header prefix and the script name hash are established on all 742 payloads. The instruction stream is not decoded; the corpus names placement maps but no entity set (ZSCR-F01 to ZSCR-F07). |
