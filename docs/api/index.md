# HERACLES API index

The [`no_time_to_die` package](../../src/no_time_to_die/__init__.py) exports
`__version__`. Import the named submodules for their public interfaces.
[Architecture](../architecture.md) explains their dependencies.

## Domain modules

The [`demo` module](../../src/no_time_to_die/demo.py) holds the fixed example
data and the `DOMAIN_MODULES` mapping. The [mission adapter](../../src/no_time_to_die/mission.py)
and the reporting code share the `DemoResult` record.

| Module | Responsibility in the fictional example |
| --- | --- |
| [`bioweapon_counter`](../../src/no_time_to_die/bioweapon_counter.py) | Countermeasure assessment |
| [`targeting_design`](../../src/no_time_to_die/targeting_design.py) | Specificity reporting |
| [`toxicology`](../../src/no_time_to_die/toxicology.py) | Toxicology summaries |
| [`antidote_screening`](../../src/no_time_to_die/antidote_screening.py) | Antidote comparison |
| [`exposure_assessment`](../../src/no_time_to_die/exposure_assessment.py) | Exposure risk summaries |
| [`delivery_forensics`](../../src/no_time_to_die/delivery_forensics.py) | Forensic evidence comparison |

## MissionProvider

`no_time_to_die.mission.PROVIDER` is the shared `MissionProvider` instance.
Its `film` is `"no_time_to_die"`. `GADGET_REGISTRY` holds the registered
entries. The five phases exchange `bond_api.protocol` records.

| Bound method | Returns |
| --- | --- |
| `brief() -> MissionBrief` | Objectives, assets and constraints |
| `recon(request: ReconRequest) -> ReconReport` | Findings for the request |
| `plan(brief: MissionBrief) -> MissionPlan` | Ordered steps for the brief |
| `execute(plan: MissionPlan) -> MissionOutcome` | Outcome and provenance |
| `debrief(outcome: MissionOutcome) -> Debrief` | Outcome and lessons |

Read the mission identity from the brief.

```python
from no_time_to_die.mission import PROVIDER

brief = PROVIDER.brief()
print(PROVIDER.film, brief.codename)
```

## Command line

From the project root after `uv sync --extra dev`, for example,
`uv run python scripts/brief.py` prints the brief. The phase wrappers take no
arguments. The dispatcher accepts one phase name.

| Script | Arguments and output |
| --- | --- |
| [`run_mission.py`](../../scripts/run_mission.py) | Print the selected phase record or all five in order (`all`, the default). An unknown phase exits with status 2. |
| [`brief.py`](../../scripts/brief.py) | `brief` prints the mission brief. |
| [`recon.py`](../../scripts/recon.py) | `recon` prints the report. |
| [`plan.py`](../../scripts/plan.py) | `plan` prints the plan. |
| [`execute.py`](../../scripts/execute.py) | The standalone wrapper also records provenance in `output/data/mission_record.json`. The dispatcher's `execute` phase only prints its outcome. |
| [`debrief.py`](../../scripts/debrief.py) | `debrief` prints the debrief record. |
| [`z_generate_manuscript_variables.py`](../../scripts/z_generate_manuscript_variables.py) | Write `output/data/manuscript_variables.json`, `output/manuscript/` and [plots](../../src/no_time_to_die/figures/plots.py) in `output/figures/`. |
| [`vendor.py`](../../scripts/vendor.py) | `--check` verifies the recorded dependency copies against their provenance. |

[`manuscript_variables.generate_variables()`](../../src/no_time_to_die/manuscript_variables.py)
returns the string substitution map for the [manuscript](../manuscript/README.md).
`resolve_manuscript_tree(variables)` returns the output directory and ordered
filenames. The default render fails on missing tokens. Reserve `--allow-draft`
for incomplete drafts.
