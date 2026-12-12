# Manuscript Status — no_time_to_die (HERACLES)

Repo type: PROJECT BOND film mission package (`no_time_to_die` 1.0.0 — a
deterministic mission-software package for *No Time to Die* (2021), mission
codename **HERACLES**; Python).

Manuscript title: *No Time to Die: HERACLES — Special-Agent Mission Software*.

## Current record

The maintained manuscript source is this directory, `docs/manuscript/`, moved
from the repository root `manuscript/` on 2026-12-11. At revision
`4552af678ae23e79a8e684a0699d64d73992744b` it holds 17 tracked files: the
numbered sections `00_abstract.md` through `99_references.md`, `config.yaml`
(paper identity and mission parameters), `references.bib`, `preamble.md`,
`config.yaml.example`, `layer_contract.yaml`, and the render/editing guides
`README.md`, `AGENTS.md`, and `SYNTAX.md`. It is a technical report on the
countermeasure and forensic models and their measured outputs, not a
publication edition.

## Location

`docs/manuscript/` — canonical and maintained. The data-role counterpart is the
generated render tree `output/manuscript/`, which is git-ignored output and
never a source copy; this repository has no `_template_resources/` fixture.

## Evidence boundary

The report is derived from this package's own deterministic computation: every
measured number in the sections is a `{{TOKEN}}` produced by
`src/no_time_to_die/manuscript_variables.py` from `docs/manuscript/config.yaml`
plus the mission run, and resolved by
`scripts/z_generate_manuscript_variables.py`. No external dataset, survey, or
independent experiment is reported. The evidence for this record is the tracked
`docs/manuscript/` tree and `CITATION.cff` at the revision above; the package's
tests, not this record, are the authority on whether those numbers regenerate.

## Publication boundary

Unpublished and unsubmitted. The citation metadata declares the software
package and deliberately carries no DOI; no target venue, edition, or archive
record is declared for this manuscript. Record the edition, venue, and source
manifest here before adding publication sources.
