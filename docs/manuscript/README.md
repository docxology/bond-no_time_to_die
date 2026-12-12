# Manuscript — HERACLES (No Time to Die, 2021)

Prose and metadata for the `no_time_to_die` (HERACLES) film package. See
`AGENTS.md` in this directory for the token and figure protocols, and
[`../README.md`](../README.md) for the documentation index.

## Sections

| File | Contents |
|---|---|
| `00_abstract.md` | Abstract |
| `01_introduction.md` | Introduction |
| `02_methodology.md` | Methodology |
| `03_results.md` | Results |
| `04_conclusion.md` | Conclusion |
| `05_experimental_setup.md` | Experimental setup |
| `06_reproducibility.md` | Reproducibility |
| `07_scope_and_related_work.md` | Scope and related work |
| `99_references.md` | References |

Sidecars: `config.yaml` (paper identity and mission parameters),
`config.yaml.example` (reference copy of the configurable surface),
`layer_contract.yaml`, `references.bib`, `preamble.md`, `SYNTAX.md`, and
`AGENTS.md`.

## Generated output and fixture roles

`output/manuscript/` is the generated render target: the
token-hydrated copies written by `scripts/z_generate_manuscript_variables.py`.
It is git-ignored, regenerable output and never a source copy — edit the
sections here, not there. This repository carries no `_template_resources/` or
other fixture manuscript tree.
