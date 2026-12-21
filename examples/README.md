# examples/

Public, synthetic (non-proprietary) instance data for the TwinShip ontology.

Datasets here are fictional and safe to publish, e.g. demonstrator vessels or data used in documentation and papers. They are withheld via `.gitignore` until published; only this README is tracked. Real or proprietary vessel data belongs in the gitignored [`data/`](../data/README.md) folder.

## Structure

One `.ttl` file per example dataset, named `<example-name>.ttl`, documented in
its own section below.

## Datasets

### `futuristic-vessel.ttl`

Synthetic component graph for the futuristic (diesel-electric) RoRo vessel
demonstrator: gensets, electric motors, CPP, ammonia fuel cells, ESS, and
related components, linked via `ido:connectedTo`/`ido:partOf`.

- **Source**: generated from a synthetic spreadsheet (`RoRo Futuristic Vessel
  KG Working File.xlsx`) matching the component structure used by
  `twinship-data-pipeline`'s futuristic-vessel extraction, plus a synthetic
  Rotterdam-Immingham time series (`RoRo Futuristic Vessel Voyages.dat`:
  positions, speed, wind and waves every 3 h) mapped to `Voyage`, `VoyageLeg`,
  `WayPoint` and weather individuals.
- **Inputs and conversion**: [`twinship-data-pipeline`](https://github.com/twinship-eu/twinship-data-pipeline) (`data/`, `docs/futuristic-vessel.md`).
- **Scope/limitations**: component/mechanical specs and one simulated voyage
  series (timestamps are `Estimated`, not logged operation). Propeller/shaft
  power, fuel and emission rates are not mapped (no matching ontology
  property); draft and trim are not mapped either (the voyage file has a mean
  draft only), nor are VesselSpeedBin or SpeedReference individuals.
  Hand-authored placeholder individuals for EngineMode (per genset),
  EngineSpeedBin, DraftMode and TrimMode come from the pipeline's
  `RoRo Futuristic Vessel Operational Modes.ttl`; all their numeric values are
  zero placeholders pending the statistical model output, so treat them as
  structure demonstration only.
