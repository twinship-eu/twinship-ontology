# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

## [Unreleased]

## [0.3.0] - 2026-12-21

### Added
- SHACL shape for the vessel (`shapes/vessel.ttl`, `VesselSystemShape`): labels as for components, and at most one displacement, draft and depth-of-water value each, as a number. The vessel completeness rules (at least one engine or genset, at least one propeller) stay in the data pipeline
- SHACL shapes for voyages (`shapes/voyages.ttl`): a voyage has exactly one departure and one arrival port; a leg belongs to exactly one voyage, stated from either side (`hasVoyageLeg` or `observedDuringVoyage`), and has exactly one start and one end waypoint; a waypoint has exactly one latitude (−90 to 90) and longitude (−180 to 180). Voyage, leg, waypoint, wind, wave, current, draft and trim values have at most one value each, with the datatype of their range; distances, speeds, durations, engine speed and load, heights and drafts are not negative, a leg's time share is 0 to 100, wind, sea, swell and current directions are 0 to 360, date-times carry a timezone, and a start time is not after its end time

### Changed
- **Breaking:** statistics module properties renamed to the `has<Thing>` idiom: `twObservedQuality` → `hasObservedQuality`, `isPredictionForVoyageLeg` → `hasPredictionForVoyageLeg`, `isEstimationForVoyageLeg` → `hasEstimationForVoyageLeg`, `wasGeneratedByPredictionProcess` → `hasPredictionProcess`, `wasGeneratedByEstimationProcess` → `hasEstimationProcess`, `usesObservation` → `hasObservation`, `trainedOnDataset` → `hasTrainingDataset`, `documentsModel` → `hasModel`, `describesDataset` → `hasDescriptionForDataset`
- Labels of `twEvaluationSlice`, `twDocumentationSummary`, `twObservationResultTime`, `twExecutionTime` and `twNumericValue` in sentence case, without "has"
- `VesselPerformanceModel` requires its `hasTrainingDataset` value to be `TrainingData` (the property's range), not any `Dataset`; `hasModel` comment corrected
- `hasPrediction` and `hasEstimation` are sub-properties of `hasInformationObject` (their ranges are information objects), and `hasObservation` of `hasProcess` (an `Observation` is a process); before, predictions and estimations were inferred to be processes
- **Rated values:** the comments of the 40 Max/Min properties of components in `vessel.ttl` say that they hold a static rated or design value, not an observed maximum; where an ISO definition describes the measured quantity, the comment says the property holds its rated maximum; water depth is left for a later decision
- Seven properties that are not maximum values are no longer sub-properties of `twPowerMaxInKW` or `twSpeedMaxInRevPerMin` but of `TwinShipDataProperties`: `twAUXLDShipServicesPowerInKW`, `twAUXLDHotelLoadPowerInKW`, `twGRSPowerInKW`, `twWASPPowerInKW`, `twALSPowerInKW`, `twDWPowerInKW`, `twEMSHSpeedInRevPerMin`; a query on the two parent properties no longer returns them
- Competency queries CQE-07 to CQE-10, CQE-20 to CQE-22, CQE-26, CQE-28, CQE-30 and CQE-31 use the new names
- CQE-12 links the vessel to its voyages and engines and returns the leg's observed fuel mass with the fuel's CH4, CO2 and N2O emission factors, instead of computing CO2 per nautical mile; rows are distinct and the class match follows `rdfs:subClassOf*`
- Figures: the operational modes figure no longer shows the statistics class `Assumption`
- Figures: the modules figure shows the TwinShip QUDT vocabulary (`twinship-qudt-vocabulary`) as a module imported by base, and base's description names IDO, QUDT and PAV as imports
- Competency-question catalogue (`docs/ontology/competency-questions.md`): the four statuses of the SWJ paper's assessment at v0.3.0 (Instance-testable, Instance data missing, Partial, Out of scope), links to the 52 query files, and an introduction without internal document names
- Review tiers: the reviewer agent states its effort (Fable, high); a change to documentation only may be reviewed on Sonnet at medium effort (`docs/review-guidelines.md`)

### Removed
- **Breaking:** `predictsFeature`, `estimatesFeature`, `twLowerBoundValue`, `twUpperBoundValue` and `twConfidenceLevelValue` (unfinished; prediction intervals are left for a later version)
- **Breaking:** `FeatureContribution`, `hasFeatureContribution`, `contributedFeature`, `twContributionValue` and `twContributionMethod` are commented out until they are needed
- CQE-07 no longer returns the estimated feature, since `estimatesFeature` was removed; an `Estimation` cannot yet say what it estimates (known limitation)

### Fixed
- `twGearboxRatio` comment: one text value per gearbox, as recorded in the source dataset, which may hold a range, several ratios or a note; its `rdfs:range` stays `xsd:string`
- Working notes removed from the source of the statistics module (open design points, a misspelt SOSA reference)
- `twEMSHTorqueInKN` label and comment: the values are kilonewton-metres (kN·m), not kilonewtons; the label says kNm

## [0.2.1] - 2026-12-04

### Added
- IMO Compendium (FAL.5/Circ.56) links on eleven datatype properties: voyage start and end times, actual and estimated (IMO0063–IMO0066); departure and arrival port codes (IMO0111, IMO0108); `twFuelSulphurPercentage` (IMO0660); observed drafts `twAftDraftInM` and `twSternDraftInM` (IMO0622), `twForeDraftInM` and `twBowDraftInM` (IMO0621)
- PAV metadata (`pav:createdOn`, `pav:lastUpdateOn`, `pav:version`) in the statistics, weather-conditions and QUDT vocabulary modules, which had none; it replaces `owl:versionInfo` in the first two

### Changed
- The IMO licence note (`dcterms:rights`: quoted IMO definitions remain © IMO and are not covered by CC BY 4.0) also covers the operational context module; the README names all three modules
- The five ISO definitions in `vessel.ttl` (`twInletAirPressureMaxInHPa`, `twMeCoolingWaterTemperatureInDegC`, `twScavengerAirRecTemperatureInDegC`, `twShaftPowerMaxInKW`, `twShaftTorqueMaxInKnm`) are written in our own words, with the same meaning, because ISO text may not be released under CC BY 4.0; `model/README.md` says so
- Releases: each tag also gets a GitHub release with the tag's text, so releases can be archived (`CLAUDE.md`)

### Fixed
- `scripts/align_imo.py --apply` skipped a property when a later property in the file was already annotated; it now checks only the property's own block
- `scripts/load_test_instances.py` creates the test repository on GraphDB 10 (Turtle config, as the data pipeline does) and loads the merged ontology together with the test data, so the strict CQ run needs no manual loading
- Typo in the `rdfs:comment` of `twScavengerAirRecTemperatureInDegC`; unused `mcro:` prefix removed from the statistics module

## [0.2.0] - 2026-12-01

### Added
- **A secret scan in CI** (`.github/workflows/secret-scan.yml`): gitleaks over the commits of every pull request into `develop`, and over the whole history when started by hand.
- Fuel individuals `:HFO` (Heavy fuel oil), `:MDO` (Marine diesel oil) and `:MGO` (Marine gas oil), so data can refer to them without declaring them itself

### Changed
- **Breaking:** the electric motor, frequency converter, shore connection and ammonia fuel cell hold rated power, not energy: `twEMPowerInMWh` → `twEMPowerInMW`, `twOSPPowerInKWh` → `twOSPPowerInKW`, `twAMMCELLPowerCapacityInKWh` → `twAMMCELLPowerInKW` (and the new converter property is `twFCPowerInMW`); their classes are restricted with `hasQuantityPower` instead of `hasQuantityEnergy`. Shapes, CQ-14, CQ-26 and the test data follow
- **Breaking:** seven datatype properties renamed to the `In<unit>` suffix convention: `twSamplingIntervalMinutes` → `twSamplingIntervalInMinutes`, `twStateDurationHours` → `twStateDurationInHours`, `twVoyageDurationHours` → `twVoyageDurationInHours`, `twFuelDensityGrav15DegCKgPerLitre` → `twFuelDensityAt15DegCInKgPerLitre`, `twPropellerDiameterMm` → `twPropellerDiameterInMm`, `twPropellerSkewAngleDegree` → `twPropellerSkewAngleInDegrees`, `twRudderAngleDegree` → `twRudderAngleInDegrees`; shapes, CQ-07 and the test data follow
- **Breaking:** `twFuelVolLitrePerHr` and its six sub-properties (boiler, bow and stern thruster, composite exhaust gas boiler, emergency diesel generator, shaft generator) renamed to `…FuelVolInLitrePerHr`
- **Breaking:** electric motors and frequency converters have their own properties: `ElectricMotorSystem` uses `twEMPowerInMW`, `twEMVoltageInVolts` and `twEMFrequencyInHz` (two new), `FrequencyConverterSystem` uses `twFCPowerInMW` (new), `twFCVoltageInVolts` and `twFCFrequencyInHz`; the electric-propulsion shapes allow at most one `xsd:double` value for each of the six
- Seven extension competency-question queries (CQE-10, -20, -21, -22, -26, -27, -28) revised (#32)
- Every TwinShip datatype property declares its own `rdfs:range`; 87 had inherited it from their parent property (same datatypes)
- Paper figures: `scripts/generate_drawio.py` lays out the module diagrams with Graphviz, and `scripts/figures.toml` sets what each figure shows; the vessel figure is split into `vessel-systems` and `vessel-topology`, and `scripts/generate_figures.sh` exports them to PDF. Needs Graphviz and the draw.io desktop app.
- Pull-request review: the reviewer agent runs on the branch before the pull request is opened, and its report is posted as the pull request's first comment with how each finding was handled
- Pull-request review reports are short (findings of at most three lines, at most ten), the status line counts the findings and how they were handled, and a hook (`.claude/hooks/readonly-bash.sh`) limits the reviewer agent to commands that read.
- Pull-request review: a re-review covers only the fix commits, once; the read-only hook is stricter and tested (`tests/test_review_hook.py`)
- Agents: a commit guard (`.claude/hooks/commit-guard.sh`) lets a plain commit on a work branch through only when the mechanical conditions hold; CONTRIBUTING has a table of checks by change type, and the reviewer checks IDO and restriction-based modelling
- Releases: the version follows Semantic Versioning independently of the data pipeline, and a release is an annotated tag without a GitHub release (`CLAUDE.md`)

### Fixed
- Standards annotations that did not match their property were removed or corrected: IMO0647 (generator production, energy) on `twGeneratorPowerMaxInKW`, IMO0788 (bunker tanker fuel temperature) on `twShaftGeneratorFuelTempInDegC`, IMO0617 (average propeller speed) on `twShaftSpeedMaxInRevPerMin`, IMO0790 (bunker barge pumping rate) on `twFuelConsumptionRateInMTPerHr`; `dcterms:source` of `twShaftTorqueMaxInKnm` is now an IRI
- `twEMPowerInMWh`, `twOSPPowerInKWh` and `twAMMCELLPowerCapacityInKWh` (renamed in this release, see Changed) are no longer sub-properties of `twPowerMaxInKW`, whose unit they did not share; each has its own `xsd:double` range
- `scripts/requirements.txt` lists `openpyxl`, needed by `extract_imo_compendium.py`; the development tools are listed once, in `[dependency-groups]` of `pyproject.toml`

## [0.1.3] - 2026-11-23

### Added
- Pull-request review: a reviewer agent for Claude Code (`.claude/agents/pr-reviewer.md`, read-only, on Claude Fable), review guidelines (`docs/review-guidelines.md`), a pull-request template and a *Review* section in `CONTRIBUTING.md`
- `twMeanDraftInM` (mean draft in metres, `xsd:decimal`) on `DraftCondition`, for data that reports a single draft value, such as the futuristic vessel's voyages; `DraftCondition` already has the `hasQuantityLength` restriction
- Class restrictions for `hasVoyage` (on `VesselSystem`), `hasDraftCondition`, `hasTrimCondition` and `hasLoadingPreset` (on `Voyage` and `VoyageLeg`, like the draft and trim modes), and `twLoadingConditionLogged` (on `LoadingCondition`). `operational-context.ttl` now imports `vessel.ttl` for these restrictions (vessel imports only base, so there is no cycle)
- `CompositeExhaustGasBoiler` (subclass of `Boiler`) with class restrictions for the 11 `twCompositeExhaustGasBoiler…` properties, which had none; other boiler characteristics and QUDT restrictions are inherited from `Boiler`
- Draft and trim mode ranges in `operational-modes.ttl`: `twDraftModeReferenceDraftInM`, `twDraftModeLowerBoundInM`, `twDraftModeUpperBoundInM` on `DraftMode`, and `twTrimModeLowerBoundInM`, `twTrimModeUpperBoundInM` on `TrimMode` (trim as in `twTrimInM`: aft minus forward draft, positive = stern trim), with `hasQuantityLength` restrictions
- `twSpeedBinPropellerSpeedInRevPerMin` on `VesselSpeedBin` (optional representative propeller speed), with a `hasQuantityRotationalVelocity` restriction
- SHACL shapes for operational modes and bins (`shapes/operational_modes.ttl`): engine, draft and trim modes and vessel speed bins have at most one value per bound, non-negative where physical, and lower bound ≤ upper bound; draft–trim modes have exactly one draft and one trim mode; speed bins exactly one speed reference

### Changed
- Class restrictions for 41 datatype properties that had none, so the documentation shows their domains: bow-thruster, stern-thruster, boiler and emergency-diesel-generator fuel and flow properties on `BowThruster`, `Maneuvering`, `Boiler` and `EmergencyEquipment` (following their already-restricted siblings and the SHACL shapes); bow, stern, aft and fore draft on `DraftCondition`, `twTrimInM` on `TrimCondition`, `twDisplacementInMT` on `LoadingCondition`, `twGearboxEfficiency` on `GearboxSystem`. Matching QUDT restrictions added on `Maneuvering`, `Boiler` and `EmergencyEquipment`
- `tests/test_repository_rules.py`: every TwinShip property that is not a superproperty must have a class restriction; properties awaiting a modelling decision are allow-listed (now `ownedBy` and `twEmergencyMassRetInKgPerHr`), generic ones (`hasComponent`, `componentOf`) and unused QUDT ones (`hasQuantityForce`) are listed separately
- `operational-modes.ttl` comments and `examples/README.md` now point to the futuristic vessel's operational modes in twinship-data-pipeline (`data/RoRo Futuristic Vessel Operational Modes.ttl`); the `twinship-futuristic-vessel` generator is archived
- Repository workflow: `develop` is the default and integration branch, `main` holds releases; CI workflow `lint-and-test` (ruff, black, REUSE lint, module merge, pytest) required on pull requests into `develop`; `uv.lock` is tracked and CI installs with `uv sync --frozen`; dev dependencies moved to `[dependency-groups]`

### Fixed
- Website build: `generate_viz_ontology.py` now also derives documentation domains from qualified-cardinality and union restrictions, so the documentation shows domains for `hasSpeedReference` (`VesselSpeedBin`), `hasDraftMode` and `hasTrimMode` (`DraftTrimMode`) and `documentsModel` (`ModelCard`)
- `ElectricMotorShaft`: the QUDT restriction used `hasQuantityForce`/`TwinShipQuantityForce`, but its property `twEMSHTorqueInKN` holds a torque; now `hasQuantityTorque`/`TwinShipQuantityTorque`. The Force family stays in the vocabulary although no class uses it now; the restriction test lists `hasQuantityForce` as such
- `twFuelConsumptionRateInMTPerHr` is now also restricted on `EngineSystem`, so gensets and auxiliary engines are covered, not only `MainEngineSystem` (whose restriction is kept)
- Removed `rdfs:domain ido:InanimatePhysicalObject` from `ido:directlyConnectedTo` in `twinship-base.ttl`, the only `rdfs:domain` in a source module (restriction-based modelling rule); the range is kept, and since the property is symmetric in IDO, both ends are still typed as `ido:InanimatePhysicalObject`. The seven class restrictions on the property are unchanged: WebVOWL shows the same connections, and the generated documentation lists the restriction-derived domains (`MainEngineSystem`, `PropellerSystem`, `PTO`, `ElectricMotorSystem`, `ElectricMotorShaft`) without the generic `InanimatePhysicalObject` one

## [0.1.2] - 2026-10-29

### Added
- SHACL shapes (`shapes/`) as a closed-world validation profile for vessel component data, derived from twinship-data-pipeline (commit `16a7a97`) with corrections; pipeline-specific shapes stay in the pipeline. See `shapes/README.md`
- `tests/test_shapes.py`: checks that shapes reference existing ontology terms and that `sh:datatype` matches `rdfs:range`, and validates the synthetic test data against the shapes; `pyshacl` added as a development dependency
- `scripts/merge_shapes.py`: merges `shapes/` into `build/twinship-shapes.ttl`; `generate_website.sh` runs it and publishes the file on the website
- `GenSetSystem`: `owl:someValuesFrom xsd:integer` restriction on `twCommonFuelMode`, as on `MainEngineSystem`
- `shapes/genset.ttl`: `twCommonFuelMode` must be `0` or `1`; `shapes/ess.ttl`: `twESSCycleLife` must be non-negative (both previously let `-1` through)
- `docs/ontology/competency-questions.md`: 32 extension competency questions (CQE-01 to CQE-32) for the statistical extension, marked where no test query exists yet

### Changed
- Unknown values are now omitted instead of encoded as `-1`: removed "Value -1 indicates unknown" and the `-1 (unknown)` codes from 168 `rdfs:comment`s in `vessel.ttl`, and documented the convention in `model/README.md`
- `tests/data/twinship-test-instances.ttl`: numeric values of `xsd:double` properties are now typed `xsd:double` (were `xsd:decimal`)

## [0.1.1] - 2026-10-21

### Changed
- Licensing: the ontology, examples, queries, and documentation are now CC BY 4.0 (root `LICENSE`); code and tooling stay MIT. Added `REUSE.toml` and `LICENSES/`, and `dcterms:license` / `dcterms:rightsHolder` in every TwinShip ontology header (`weather-conditions.ttl` previously stated MIT)
- IMO Compendium definitions quoted in `vessel.ttl` and `weather-conditions.ttl` are excluded from CC BY 4.0 (© IMO), stated in `dcterms:rights` and the README

### Removed
- Local VesselAI copy (`model/external/vesselai/`), its catalog entry, and the VesselAI reuse audits (`docs/ontology/vesselai-*-reuse-audit.txt`); VesselAI was not imported and is still referenced by IRI via `rdfs:seeAlso`
- IMO Compendium CSV (`model/external/imo/imo_compendium_all.csv`) from version control; the IMO terms of use do not permit open redistribution. Generate it locally with `scripts/extract_imo_compendium.py`

### Fixed
- WebVOWL entity links: the patched `webvowl.app.js` is now renamed to a content-hashed file (`webvowl.app.<hash>.js`), because the host served a stale Brotli copy of the old script after the 0.1.0 deploy and links still pointed to `https://twin-ship.eu/twinship#X`

## [0.1.0] - 2026-10-16

### Added
- `tests/kg/` retrieval queries (`kg01`–`kg05`: voyages, legs, waypoints, weather) with runner `tests/test_kg_queries.py`; they are not competency questions, run only with `--graphdb-url`, and pass when they return at least one row
- `tests/` GraphDB access without authentication (omit `KEYCLOAK_*` / `GRAPHDB_TOKEN`), documented for local Docker instances
- `operational-modes.ttl` module: categorical operating states and modes (`OperatingState`, `EngineMode`, `DraftMode`, `TrimMode`, `DraftTrimMode`) with named individuals (`CruiseState`, `PortState`, `ManeuveringState`, `DriftState`, etc.)
- `operational-context.ttl` module: voyage, port, and operational profile concepts (`Voyage`, `VoyageLeg`, `Route`, `Port`, `OperationalProfile`, `VesselSpeedBin`, `FrequencyDistribution`, `FuelConsumptionObservation`, `FuelConsumptionSummary`, `FuelConsumptionEstimate`, `FuelConsumptionGapAnalysis`, `PerformanceDeviation`)
- Naming conventions documented in `CLAUDE.md` and `model/README.md` (data property `tw` prefix, `"twinship <name>"` label pattern, unit suffix conventions)
- VesselAI full reuse audit (`docs/ontology/vesselai-full-reuse-audit.txt`)
- MIT license
- Ontology statistics
- `statistics.ttl` module (estimation, prediction, statistical models, and Model Card documentation aligned to MCRO) with competency question tests `CQE-01`–`CQE-31` (incl. `cqe28_prediction_engine_mode.rq`)

### Changed
- Declared `hasPerformanceDeviation` (range `PerformanceDeviation`), added `rdfs:range` to `componentOf`, `hasComponent` and `ownedBy`, and pointed the `statistics.ttl` section restrictions at `ido:hasPart` instead of an undeclared `:hasPart`
- Relabelled the `PortState` and `ManeuveringState` individuals ("Port state", "Maneuvering state") so they no longer share labels with the `Port` and `Maneuvering` classes
- `cq06`, `cq09`, `cq12`, `cq21`: match `GenSetSystem` as well as `MainEngineSystem`, so diesel-electric vessels return rows; `cq06` also reads `twShaftPowerMaxInKW` / `twShaftSpeedMaxInRevPerMin` when the `twDieselEngine*` properties are absent
- `statistics.ttl`: renamed Model Card data properties to the `tw` convention (`hasAlgorithm` → `twAlgorithm`, `hasConfidenceIntervalValue` → `twConfidenceIntervalValue`, `hasMetricValue` → `twMetricValue`, `hasEvaluationSlice` → `twEvaluationSlice`, `hasDocumentationSummary` → `twDocumentationSummary`); datatype ranges changed from `rdfs:Literal` to `xsd:string`; `documentsModel` range and restriction now use `owl:unionOf` / `owl:someValuesFrom`
- Added `EngineMode` kW range properties (`twEngineModeLowerBoundInKW`, `twEngineModeLowerBoundVariationInKW`, `twEngineModeUpperBoundInKW`) and `twEngineModeCount` on `EngineSystem`; `EngineMode` individuals are instantiated per engine in instance data, and an engine's roster is declared via `hasEngineMode`
- Renamed observed draft/loading properties in `vessel.ttl` to the `tw` + unit-suffix convention (`displacementTonnes` → `twDisplacementInMT`, `bowDraftValue` → `twBowDraftInM`, `sternDraftValue` → `twSternDraftInM`, `aftDraftValue` → `twAftDraftInM`, `foreDraftValue` → `twForeDraftInM`, `trimValue` → `twTrimInM`)
- Added optional `twEngineModeLowerBoundInRevPerMin` / `twEngineModeUpperBoundInRevPerMin` to `EngineMode` (engine RPM bounds for modes the statistical model bins on engine speed); model-internal mean/deviation are not stored on the mode. `EngineMode` comment now notes that a model re-fit should mint new individuals. Also added QUDT `hasQuantityPower` / `hasQuantityRotationalVelocity` restrictions on `EngineMode` (covering both the kW and RPM bounds).
- Tightened `VesselSpeedBin`'s `hasSpeedReference` restriction from `someValuesFrom` to `owl:onClass :SpeedReference ; owl:qualifiedCardinality "1"` (exactly one of SOG/STW required), now that both reference frames are populated side by side in real data; same pattern as `DraftTrimMode`'s `hasDraftMode`/`hasTrimMode` restrictions.
- Removed the `EngineSpeedBin1`-`4`, `DraftMode1`-`3`, `TrimMode1`-`3` named individuals (and their `owl:AllDifferent` blocks) from `operational-modes.ttl` — their meaning is vessel-/engine-specific, not shared across vessel types, same reasoning already applied to `EngineMode`. Futuristic vessel demonstrator placeholders now live in `twinship-futuristic-vessel/data/futuristic-vessel-individuals.ttl`, pending merge into `examples/futuristic-vessel.ttl`.
- Removed VesselAI import from `twinship-base.ttl` (DUL/DOLCE upper ontology incompatible with IDO; VesselAI files retained under `model/external/vesselai/` for reference only)
- Renamed all data properties in `weather-conditions.ttl` and `operational-context.ttl` to `tw` prefix convention (28 properties; e.g. `:windSpeed` → `:twWindSpeed`, `:voyageIdentifier` → `:twVoyageIdentifier`)
- Updated `rdfs:label` annotations to `"twinship <name>"` pattern throughout extension modules
- Added OWL `owl:someValuesFrom` restrictions to all classes in `weather-conditions.ttl` and `operational-context.ttl`, aligning with the design pattern established in `vessel.ttl`
- Added missing subject-side OWL restrictions for `hasEngineMode`, `hasDraftMode`, `hasTrimMode`, `hasDraftTrimMode`, `hasWeatherCondition` on `Voyage`/`VoyageLeg`
- Added `owl:imports <weather-conditions>` to `operational-context.ttl` (required for `hasWeatherCondition some WeatherCondition` restriction on `VoyageLeg`)
- `DraftTrimMode` is now a composed class (`hasDraftMode` + `hasTrimMode`, qualified cardinality 1 each) with no fixed enumerated individuals, following the same instantiation pattern as `VesselSpeedBin`
- Renamed `SpeedBin` to `VesselSpeedBin`; revised description to note SOG/STW divergence under weather/current influence
- Added `SpeedReference` class (`SOG`, `STW` individuals) and `hasSpeedReference` object property to `operational-modes.ttl`; applied as a qualifier restriction on `VesselSpeedBin` (made required, exactly one, see above)
- Added `twFuelCostInUsdPerMT` datatype property and restriction to `Fuel` (`vessel.ttl`)
- Documented a limitation on `EngineSpeedBin`: assumes mechanically-coupled propulsion
  (direct-drive/geared); may not apply to diesel-electric/hybrid vessels (e.g. the futuristic
  vessel), where engine (genset) speed is decoupled from propeller speed by the electrical
  system. Modeling this case is deferred pending domain expert input.
- Added `EngineSpeedBin` class and `hasEngineSpeedBin` object property to `operational-modes.ttl`, representing ordinal engine speed (RPM) regions from the engine-propeller combinator diagram; no individuals defined in the shared module, numeric RPM ranges deferred pending combinator diagram data
- Replaced ambiguous `twVoyageStartTime`/`twVoyageEndTime` with `twVoyageEstimatedStartTime`/`twVoyageActualStartTime` and `twVoyageEstimatedEndTime`/`twVoyageActualEndTime` (Estimated/Actual pattern, per DynaPort D2.3 ETD/ATD, ETA/ATA terminology)
- Added `twWayPointTimestamp` datatype property and restriction to `WayPoint`
- Added `twinship-core` as a node in the `modules.drawio` diagram (single entry point for the
  complete ontology, with import edges to `twinship-base` and all 5 domain modules); documented
  the "core stays minimal" principle in `model/README.md` — consumers needing a different subset
  should write their own small aggregate file rather than requesting an official package tier
- Explored then reverted having `vessel.ttl` import `operational-context.ttl` to add missing
  `VesselSystem` restrictions (`hasVoyage`, `hasOperatingState`, etc.). Reverted to keep `vessel.ttl`
  a lightweight `twinship-base`-only leaf module for modular/partial-ontology use; the gap (no
  formal restriction linking `VesselSystem` to `Voyage`/`OperatingState`/etc.) is reinstated as a
  known limitation
- Expanded `model/README.md` with corrected architecture diagram (import DAG), naming conventions reference, and design pattern documentation
- Updated `queries/weather-conditions-validation.rq` to reflect renamed properties

## [0.0.4] - 2026-03-03

### Changed
- Updated all version numbers to 0.0.4 across ontology files, project metadata, and documentation
- Fixed missing subPropertyOf for boiler DO return properties
- Filtered TwinShipInanimatePhysicalObject and partOf from WebVOWL visualization
- Added diesel-electric propulsion and green energy systems
- Added server deployment guide with redirect configuration
- Improved WebVOWL visualization and documentation pipelines
- Removed associatedEntity as it was not used in any restrictions, instances, or scripts

## [0.0.3] - 2026-02-25

### Changed
- Separated WIDOCO documentation and WebVOWL visualization into two distinct pipelines
- Improved WebVOWL visualization by filtering external ontologies and using virtual properties to eliminate blank union nodes
- Switched to WIDOCO's built-in OWL2VOWL converter for WebVOWL generation
- Fixed WIDOCO HTML not displaying `skos:notation`, `skos:altLabel`, and `dcterms:description` annotation properties
- Fixed WebVOWL interactive visualization not displaying `skos:notation`, `skos:altLabel`, and `dcterms:description` annotations
- Enhanced visualization script to extract property ranges from OWL restrictions, enabling proper display of `directlyConnectedTo`, `connectedTo`, and `partOf` relationships in WebVOWL
- Fixed WebVOWL blank union nodes for multi-domain properties
- Added inter-component relationships to vessel ontology
- Specify UTF-8 when generating WebVOWL index.html

## [0.0.2] - 2026-02-06

### Changed
- **Namespace standardization**: All ontology files now use `https://twin-ship.eu/twinship#` as the main namespace prefix, with individual file URIs under `https://twin-ship.eu/twinship/` (e.g., `/base`, `/core`, `/vessel`, `/weatherconditions`)
- **Module consolidation**: Merged `engine.ttl` and `hull.ttl` into a single `vessel.ttl` module for simplified structure
- Updated `twinship-base.ttl`, `twinship-core.ttl`, and all module files to use consistent namespace patterns
- Fixed syntax errors in `twinship-core.ttl` imports
- Improved property annotations to explicitly reference ISO and IMO standards.

## [0.0.1] - 2026-02-04

### Added
- Initial repository structure with modular ontology architecture
- TwinShip base ontology with OWL restriction-based modeling approach
- Engine module (propulsion, fuel types, gearbox systems)
- Hull module (vessel types and properties)
- Weather conditions module
- Documentation generation pipeline using WIDOCO and WebVOWL
- Automated build scripts for ontology merging and visualization conversion
