# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Purpose

TwinShip is an OWL ontology for maritime vessel digital twins. Primary artifacts are Turtle (`.ttl`) ontology files. Python scripts are build/documentation tooling only.

Be concise. Prefer minimal diffs, short answers, and focused context.

---

## Token-Saving Rules

1. Prefer inline/code edits over long explanations.
2. For small tasks, skip formal planning and act directly.
3. For non-trivial tasks, provide a short plan only:
   - Goal
   - Files likely changed
   - Steps
   - Risks/checks
4. Do not restate repository rules unless relevant.
5. Do not paste large file excerpts unless asked.
6. Ask for only the missing information needed to proceed.
7. Use the cheapest/smallest suitable model for routine edits.
8. Limit outputs:
   - summaries: max 5 bullets
   - plans: max 6 steps
   - explanations: short unless asked for detail
9. For generated code or TTL, output only the changed block or patch when possible.
10. Do not run broad repo-wide analysis unless requested.

---

## Workflow Rules

For non-trivial changes:

1. Analyze request.
2. Give a short implementation plan.
3. Wait for user approval.
4. Implement approved changes.
5. Report changed files and result.

Skip planning for:
- reading files
- searching
- quick status checks
- small edits
- simple explanations

Never include git operations in plans. Do not suggest staging, committing, or pushing unless explicitly asked.

After implementation:
- summarize what changed
- list modified files
- stop

Before opening a pull request, run the `pr-reviewer` agent (`.claude/agents/pr-reviewer.md`, on Fable by default, Sonnet for documentation only; tiers in the guidelines) on the branch and fix or answer its findings. When opening the pull request, post its report as the first comment, with a status line and how each finding was handled. Checks and procedure: `docs/review-guidelines.md`.

---

## Branches

- `develop` is the default branch. Work on a feature branch from `develop` (`feature/`, `fix/`, `docs/`, `refactor/` or `chore/`) and open PRs into `develop`.
- **Never push or merge without explicit approval from a person,** given for that specific change, and never commit on `develop` or `main`. On a work branch an agent may make a plain `git commit` without asking when the commit is small and within the task, stages only its own files, leaves the rest of the working tree alone, touches no protected path and deletes nothing. Protected: CI, hooks, agent configuration, dependencies, secrets, and the paths in `.claude/commit-guard-protected.txt` (the rules, the model and its local copies of external vocabularies, the shapes, the scripts, the checks' own tests and the repository rules test, the licence files). A hook (`.claude/hooks/commit-guard.sh`, needs `jq`) checks the mechanical conditions (everything staged, no ignored file, no protected path, no deletion) and leaves anything else (`-a`, `-F`, `--amend`, `--no-verify`, a heredoc message) to a person; whether a commit is small and within the task stays the agent's duty. Its refusal on `develop` and `main` is best effort: it catches the plain forms of `git commit`. Staging files and proposing a commit message is always fine. An approval covers only the changes shown at the time.
- **Commits are authored by the person running the session.** The agent is a co-author in the trailer (`Co-Authored-By`), and never sets its own author or committer.
- `main` only receives release PRs from `develop` (merge commit, not squash), approved by the maintainer.
- Releases: bump the version (see Common Pitfalls 10) and `CHANGELOG.md` on `develop` before the release PR; tag `vX.Y.Z` on `main` after merging: an annotated tag ("Version X.Y.Z" and one short paragraph), then a GitHub release from it (`gh release create vX.Y.Z --verify-tag --notes-from-tag`). The tag triggers `deploy.yml`.
- Versioning (from 0.2.0): Semantic Versioning, independent of `twinship-data-pipeline` (the numbers don't move together). Before 1.0, breaking or added terms, modules, individuals, restrictions or shapes raise the minor version; fixes to labels, comments, docs or a shape raise the patch version, but a fix that changes what data is valid counts as breaking. From 1.0, breaking changes raise the major version.

---

## Licensing

Ontology, examples, queries, and documentation are CC BY 4.0; code and tooling are MIT. `REUSE.toml` is the authoritative mapping. Every TwinShip `owl:Ontology` header must state `dcterms:license <https://creativecommons.org/licenses/by/4.0/>`. Contributions to `model/` are made under CC BY 4.0 and code contributions under MIT.

---

## Critical Ontology Rule: No `rdfs:domain` in Source

Never add `rdfs:domain` to source ontology files:

- `model/*.ttl`
- `model/modules/*.ttl`

Use OWL restrictions on classes instead.

Reason:
- `rdfs:domain` causes broad subject-type inference.
- TwinShip uses restriction-based modeling.
- `generate_viz_ontology.py` derives visualization domains from restrictions.
- Source `rdfs:domain` would cause incorrect or duplicate visualization output.

`rdfs:domain` is allowed only in generated files under `build/`.

`rdfs:range` is required in source files:
- datatype properties: use XSD ranges
- object properties: use class ranges

---

## Required Class Restriction Pattern

Every class must declare `rdfs:subClassOf` restrictions for characteristic object and data properties.

Use `owl:someValuesFrom` for both object and datatype properties. Use `owl:onClass` + `owl:qualifiedCardinality` instead only where exactly one value is semantically required (e.g. `DraftTrimMode.hasDraftMode`, `VesselSpeedBin.hasSpeedReference`).

Example:

```turtle
:MyClass rdfs:subClassOf
    [ a owl:Restriction ;
      owl:onProperty :hasRelatedThing ;
      owl:someValuesFrom :RelatedClass ],
    [ a owl:Restriction ;
      owl:onProperty :twMyDataProperty ;
      owl:someValuesFrom xsd:decimal ] .
```

Restrictions are required because the visualization pipeline derives property domains from them.

---

## QUDT Quantity and Unit Pattern

TwinShip uses QUDT as the preferred approach for quantities and units, following an advanced pattern with per-quantity-kind families (described below).

The QUDT vocabulary file is `model/twinship-qudt-vocabulary.ttl`, imported by `twinship-base.ttl` (and therefore available to all domain modules automatically). It adds **22 quantity kind families**, each comprising:

```turtle
# Per quantity kind X:
:TwinShipQuantityKindFor[X] rdfs:subClassOf qudt:QuantityKind .
:TwinShipUnitFor[X]         rdfs:subClassOf qudt:Unit .
:TwinShipQuantityValue[X]   rdfs:subClassOf qudt:QuantityValue .
:TwinShipQuantity[X]        rdfs:subClassOf qudt:Quantity ,
    [ owl:onProperty qudt:hasQuantityKind ; owl:allValuesFrom :TwinShipQuantityKindFor[X] ] ,
    [ owl:onProperty qudt:quantityValue   ; owl:allValuesFrom :TwinShipQuantityValue[X]   ] .

:hasQuantity[X] rdfs:subPropertyOf qudt:hasQuantity ;
    rdfs:range :TwinShipQuantity[X] .

# Type the QUDT named individuals as family members:
quantitykind:[X] a :TwinShipQuantityKindFor[X] .
unit:[Y]         a :TwinShipUnitFor[X] .

# Domain class restriction:
:MyClass rdfs:subClassOf
    [ owl:onProperty :hasQuantity[X] ; owl:someValuesFrom :TwinShipQuantity[X] ] .
```

**Coexistence with XSD data properties** (explicit policy):

The existing `tw`-prefixed `owl:DatatypeProperty` declarations with `rdfs:range xsd:double` / `xsd:decimal` are **retained unchanged**. They serve as the pragmatic SPARQL query layer. The QUDT object properties provide semantic grounding and unit disambiguation. Both layers must be maintained.

Rule: when adding a new numeric data property:
1. Add the `hasQuantity[X]` family definition (4 classes + 1 property + QUDT individual type assertions) to `twinship-qudt-vocabulary.ttl`.
2. Add the `owl:someValuesFrom` restriction to the owning class in the module that defines it (`vessel.ttl`, `operational-context.ttl`, `weather-conditions.ttl`, or `operational-modes.ttl` for `EngineMode`).

---

## Naming Rules

All TwinShip terms use the `:` prefix:

```turtle
: <https://twin-ship.eu/twinship#>
```

Use these patterns:

- Foundation classes: `TwinShip` + PascalCase  
  Example: `:TwinShipQuality`

- Domain classes: PascalCase  
  Example: `:VesselSystem`

- Acronym classes/individuals: ALL-CAPS  
  Example: `:CPP`, `:HFO`

- Object properties: lowerCamelCase  
  Example: `:hasOperatingState`

- Data properties: `tw` + UpperCamelCase + optional unit suffix  
  Example: `:twWindSpeedInKnots`

- Data property labels: sentence case  
  Example: `"Wind speed in knots"`

Do not use plain lowerCamelCase for data properties.

Common unit suffixes:
- `InM`
- `InKW`
- `InMT`
- `InDegC`
- `InRevPerMin`
- `InKnots`
- `InMWh`
- `KgPerHr`
- `KJPerKg`

No unit suffix for dimensionless values, counts, identifiers, or date/time values.

Unknown values are omitted (no triple). Never use `-1` or other sentinel values.

---

## Standards Traceability

If a data property matches an IMO or ISO definition, add these together:

```turtle
skos:notation
skos:altLabel
dcterms:description
dcterms:source
```

See `model/README.md` for examples.

Use:

```bash
uv run python scripts/align_imo.py --prepare   # writes data/imo_alignment_review.csv
uv run python scripts/align_imo.py --apply --dry-run
uv run python scripts/align_imo.py --apply
```

In `data/imo_alignment_review.csv`, set the `action` column on the best candidate row:
- `confirm` — inject this IMO code into the `.ttl` file
- `reject` — no IMO equivalent; leave unannotated
- `iso` — aligned to ISO or another standard; leave unannotated

Prerequisite (first run only):

```bash
uv run python scripts/extract_imo_compendium.py
```

---

## Repository Structure

Committed source:
- `model/`
- `model/modules/`
- `model/external/`, `model/vocabularies/` — simplified local copies of IDO, QUDT, PAV; `catalog-v001.xml` maps their import IRIs to these files so builds run offline
- `shapes/` — SHACL validation profile (shape IRIs in `https://twin-ship.eu/twinship/shapes#`); not imported by the ontology. Keep `sh:datatype` aligned with `rdfs:range` (`tests/test_shapes.py`)
- `examples/README.md` only — dataset `.ttl` files under `examples/` are gitignored until published

Generated or transient:
- `build/` — generated, do not edit
- `docs/website/documentation/` — generated, do not edit
- `data/` — gitignored working data/cache
- `papers/` — gitignored; local working files, never committed

Setup, scripts, lint:

```bash
./setup.sh                            # or: uv sync
uv run python scripts/<script>.py
uv run ruff check scripts tests
uv run black --check scripts tests    # line-length 100
```

CI (`.github/workflows/ci.yml`, job `lint-and-test`) runs ruff, black, `reuse lint`, the module merge and `pytest` on PRs to `develop` and `main`. A second workflow, `.github/workflows/secret-scan.yml` (job `gitleaks`), scans the commits of each pull request into `develop` for secrets; it is advisory, not a required check. `tests/test_repository_rules.py` enforces no `rdfs:domain` in `model/` and the version sync below.

Full build:

```bash
./scripts/generate_website.sh --verbose
```

Key namespaces:
- `:` → `https://twin-ship.eu/twinship#` — all TwinShip entities
- `ido:` → `http://rds.posccaesar.org/ontology/lis14/rdl/` — upper ontology (ISO 15926-14)

See:
- `model/README.md` for ontology structure
- `scripts/README.md` for build details

---

## Module Boundaries

Keep concepts in the correct module.

- `operational-modes.ttl`  
  Categorical states/modes: `OperatingState`, `EngineMode`, `EngineSpeedBin`, `DraftMode`, `TrimMode`, `DraftTrimMode`, `SpeedReference`.
  Named individuals only for universal vocabularies (`OperatingState` states, `SOG`/`STW`). Do not define vessel-/engine-specific individuals (`EngineMode`, `EngineSpeedBin`, `DraftMode`, `TrimMode`) in shared modules — they are instantiated per vessel in instance data outside the shared modules.

- `operational-context.ttl`  
  Voyage, leg, port, route, profiles, observations, summaries

- `weather-conditions.ttl`  
  Weather/wind conditions and wind data properties

- `statistics.ttl`  
  Estimation, prediction, assumption, and statistical model (model card) concepts

- `vessel.ttl`  
  Vessel systems, engines, propulsion, fuel, gearbox. Includes QUDT `owl:someValuesFrom` restrictions for all vessel-domain classes.

- `qudt-quantities.ttl`  
  **Removed.** QUDT family class/property definitions are now in `twinship-qudt-vocabulary.ttl` (imported by base). Domain class restrictions are in the respective domain module files.

Reserved future module:
- `operational-requirements.ttl`

Do not create or reference obsolete modules:
- `draft-trim-mode.ttl`
- `draft_time_mode.ttl`
- `operations.ttl`
- `weatherconditions.ttl`
- `qudt-quantities.ttl` (superseded by `twinship-qudt-vocabulary.ttl` + per-module restrictions)

---

## VesselAI Rules

Do not import VesselAI into TwinShip modules.

Do not use:
- `owl:equivalentClass` with VesselAI terms
- `skos:closeMatch` with VesselAI terms

VesselAI is not kept in this repository; reference its terms by IRI only.

Use:
- `rdfs:seeAlso` for traceability
- `skos:relatedMatch` only for closely related concepts

Reason: VesselAI depends on DUL/DOLCE and is incompatible with the IDO-based TwinShip modeling approach.

---

## Build Pipeline

Full website/documentation build:

```bash
./scripts/generate_website.sh --verbose
```

Main outputs:
- WIDOCO documentation uses `complete-docs-viz.ttl`
- WebVOWL visualization uses `complete-viz-clean-minimal.ttl`
- Release SHACL file merged from `shapes/*.ttl` by `scripts/merge_shapes.py`

Deployment: `.github/workflows/deploy.yml`.

Never manually edit generated files in:
- `build/`
- `docs/website/documentation/`

---

## Common Pitfalls

1. Do not add `rdfs:domain` to source `.ttl` files.
2. Always add `rdfs:range` to source properties.
3. Add class restrictions for characteristic properties.
4. Update `model/catalog-v001.xml` when adding modules.
5. Add new module imports to `model/twinship-core.ttl`.
6. Do not combine `--auto` with explicit output paths. `--auto` writes `<input>-complete.ttl` next to the input file (not into `build/`); for tests use the explicit `build/` command below.
7. `strip_for_webvowl.py` uses `sys.argv`, not `argparse`.
8. Edit landing page HTML inside `generate_website.sh`.
9. **UTF-8 encoding — three layers; do not remove any:**
   - `.env` at repo root sets `PYTHONUTF8=1` — `uv run` loads it automatically.
   - All Python file I/O uses explicit `encoding='utf-8'` — never use bare `open(path)`.
   - WIDOCO Java is invoked with `-Dfile.encoding=UTF-8 -Dstdout.encoding=UTF-8`.
10. **Version synchronization** — all version numbers must stay in sync (currently `0.3.0`): `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, `STATISTICS.md`, `model/README.md`, `model/catalog-v001.xml`, all `model/*.ttl` and `model/modules/*.ttl`, `shapes/twinship-shapes.ttl`, `scripts/generate_website.sh`.

---

## Testing Competency Questions

CQ tests run in two modes — select based on what you need:

**Schema-only (default):** validates ontology structure against the merged TTL.
```bash
mkdir -p build && uv run python scripts/merge_modules.py --catalog model/catalog-v001.xml model/twinship-core.ttl build/twinship-core-complete.ttl
uv run pytest tests/ -v
```
Most CQs will `xfail` (no instance data). Add `# STRICT` to a `.rq` file to make it a hard failure.

Single test / single CQ (`test_shapes.py` skips unless the merged `build/twinship-core-complete.ttl` exists):
```bash
uv run pytest tests/test_shapes.py -v
uv run pytest tests/test_competency_questions.py -k cq06 -v
```

**Live GraphDB (instance data):** queries all vessel repositories in a running GraphDB instance.
```bash
KEYCLOAK_CLIENT_ID=<your-client-id> \
KEYCLOAK_CLIENT_SECRET=<your-client-secret> \
uv run pytest tests/ \
  --graphdb-url http://localhost:7200 \
  --graphdb-repos <repo1>,<repo2>,<repo3>,<repo4> \
  -v
```

GraphDB is provided by the [`twinship-data-pipeline`](https://github.com/twinship-eu/twinship-data-pipeline) stack (`docker-compose up`) and must be reachable at `--graphdb-url`. Credentials and repository IDs come from that deployment — **do not commit them**. A single-repo strict mode (`--graphdb-test-repo`, synthetic data from `scripts/load_test_instances.py`) also exists. See `tests/README.md` for full options.

Separately, `tests/kg/*.rq` are retrieval queries against a populated KG (voyages, legs, weather), run by `tests/test_kg_queries.py` only with `--graphdb-url`. They are not CQs; keep them generic (no instance IRIs or hard-coded counts).

Privacy rules for tests:
- No operator names, vessel names, or instance identifiers in committed test files.
- `--graphdb-repos` defaults to generic placeholders (`vessel-roro`, etc.) — always override at runtime.
- Credentials are passed only via environment variables, never stored in files.

---

## Adding a New Module

1. Create `model/modules/<name>.ttl` with `owl:imports <https://twin-ship.eu/twinship/base>`.
   - Cross-module imports are allowed if they form a strict DAG (no cycles).
   - If the module uses classes from another module (e.g. `:OperatingState`), also import that module.
2. Add URI mapping to `model/catalog-v001.xml`.
3. Add `owl:imports` to `model/twinship-core.ttl`.
4. Run the build pipeline to verify integration:

```bash
./scripts/generate_website.sh --verbose
```

---

## Adding or Modifying Ontology Terms

1. Edit the relevant source `.ttl` file.
2. Follow naming rules.
3. Add `rdfs:range` to properties.
4. Add OWL restrictions to classes.
5. Run:

```bash
./scripts/generate_website.sh --verbose
```

6. Check documentation and visualization outputs.
