# Contributing

Contributions are welcome if they can be checked. Read [RESEARCH-POLICY.md](RESEARCH-POLICY.md) first. It defines the confidence levels and what may be published.

## Technical claims

- Back every significant claim with evidence and add it to the subject's evidence index, for example [evidence/rpf9/INDEX.md](evidence/rpf9/INDEX.md).
- Identify the build. Give the executable SHA-256, image base and RVAs for anything that depends on an executable location. A `RUNTIME` finding records the executable SHA-256 only and does not invent an RVA. Key-material locators stay private; cite an opaque evidence ID and mark the dependency instead.
- Describe the method well enough to repeat it: tool and version, function RVA, the samples checked and what the check covered.
- Label confidence. Never promote a probable interpretation to confirmed without new evidence.
- Keep unknown fields in tables as **Unknown**. Do not fill gaps with guesses.
- Cite external sources, including other research projects, by name and with a link when one exists.

A plausible-looking format description without evidence will not be merged.

## Research findings and implementation findings

A finding belongs in this repository only if it describes GTA VI: its data, its executable, its formats or its engine. A statement about our software is application documentation, even when the software operates on game data. The same rule applies to a reference to `leonida-forge`, `exporter` or `website`: the tool and its version, reproduction commands and measurement limits are allowed; module paths, class names, CLI design and feature support are not.

When a change covers both research and implementation, document each side in the repository that owns it and link across. Do not restate the other repository's description.

If an existing finding is implementation-specific:

1. Keep any game observation it contains.
2. Move the implementation statement to the repository that owns it.
3. Mark the ID retired in the evidence index with a pointer to its new home. Do not delete, reuse or renumber it.
4. Update every reference that quoted it.

## Corrections

To correct an existing specification:

1. Show the evidence that contradicts it.
2. Update the specification and the affected evidence index entries.
3. Add one entry to the subject's research history: what was believed, what replaced it, and why.

## Tools and fixtures

Tools follow the requirements in [tools/README.md](tools/README.md). Tests and fixtures use synthetic data only.

## AI assistance

The [AI Contributions](README.md#ai-contributions) policy covers research and documentation as well as code. You are accountable for every claim you submit, including claims an assistant drafted. Check AI-produced interpretations of decompiler output against the code before submitting them.

## Changes

- Keep pull requests focused on one subject.
- Validate relative Markdown links and any JSON before submitting.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/), for example `docs(rpf9): document descriptor field at +0x08`.
