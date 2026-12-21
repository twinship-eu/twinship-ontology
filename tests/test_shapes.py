"""Consistency tests for the SHACL shapes in shapes/ against the merged ontology."""

from pathlib import Path

import pytest
from rdflib import Graph, Namespace, URIRef
from rdflib.namespace import RDF, RDFS

ROOT = Path(__file__).parent.parent
SHAPES_DIR = ROOT / "shapes"
ONTOLOGY_PATH = ROOT / "build" / "twinship-core-complete.ttl"
TEST_DATA_PATH = Path(__file__).parent / "data" / "twinship-test-instances.ttl"

SH = Namespace("http://www.w3.org/ns/shacl#")
TWS = "https://twin-ship.eu/twinship#"
IDO = "http://rds.posccaesar.org/ontology/lis14/rdl/"
SHAPES_NS = "https://twin-ship.eu/twinship/shapes#"
SHAPE_FILES = sorted(SHAPES_DIR.glob("*.ttl"))


@pytest.fixture(scope="module")
def ontology() -> Graph:
    if not ONTOLOGY_PATH.exists():
        pytest.skip(
            f"Merged ontology not found at {ONTOLOGY_PATH}. Run 'uv run python "
            "scripts/merge_modules.py --catalog model/catalog-v001.xml "
            "model/twinship-core.ttl build/twinship-core-complete.ttl' first."
        )
    return Graph().parse(ONTOLOGY_PATH, format="turtle")


@pytest.fixture(scope="module")
def shapes() -> Graph:
    graph = Graph()
    for path in SHAPE_FILES:
        graph.parse(path, format="turtle")
    return graph


def _range_of(ontology: Graph, prop: URIRef) -> set[URIRef]:
    """Return rdfs:range of prop, inherited from the nearest super-property if absent."""
    queue, seen = [prop], set()
    while queue:
        current = queue.pop(0)
        if current in seen:
            continue
        seen.add(current)
        ranges = set(ontology.objects(current, RDFS.range))
        if ranges:
            return ranges
        queue.extend(ontology.objects(current, RDFS.subPropertyOf))
    return set()


def test_shape_files_exist():
    assert SHAPE_FILES, f"No shape files found in {SHAPES_DIR}"


@pytest.mark.parametrize("path", SHAPE_FILES, ids=lambda p: p.name)
def test_shape_file_parses(path: Path):
    Graph().parse(path, format="turtle")


def test_shapes_use_shapes_namespace(shapes: Graph):
    outside = [
        str(s) for s in shapes.subjects(RDF.type, SH.NodeShape) if not str(s).startswith(SHAPES_NS)
    ]
    assert not outside, f"Node shapes outside {SHAPES_NS}: {outside}"


def test_referenced_terms_exist(ontology: Graph, shapes: Graph):
    referenced = {
        term
        for predicate in (SH.path, SH.targetClass, SH["class"])
        for term in shapes.objects(None, predicate)
        if isinstance(term, URIRef) and str(term).startswith((TWS, IDO))
    }
    missing = sorted(str(t) for t in referenced if (t, RDF.type, None) not in ontology)
    assert not missing, f"Terms used in shapes but not declared in the ontology: {missing}"


def test_datatypes_match_ranges(ontology: Graph, shapes: Graph):
    mismatches = []
    for prop_shape in shapes.subjects(SH.datatype, None):
        path = shapes.value(prop_shape, SH.path)
        if not isinstance(path, URIRef) or not str(path).startswith(TWS):
            continue
        datatype = shapes.value(prop_shape, SH.datatype)
        ranges = _range_of(ontology, path)
        if datatype not in ranges:
            mismatches.append(f"{path}: sh:datatype {datatype}, rdfs:range {sorted(ranges)}")
    assert not mismatches, "sh:datatype differs from rdfs:range:\n" + "\n".join(mismatches)


def test_test_instances_conform(ontology: Graph, shapes: Graph):
    from pyshacl import validate

    data = Graph().parse(TEST_DATA_PATH, format="turtle")
    conforms, _, report = validate(
        data, shacl_graph=shapes, ont_graph=ontology, inference="rdfs", abort_on_first=False
    )
    assert conforms, report


# A synthetic voyage with one leg, linked from the voyage only (hasVoyageLeg).
VOYAGE_DATA = """
@prefix : <https://twin-ship.eu/twinship#> .
@prefix td: <https://twin-ship.eu/twinship/test-data#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

td:voyage a :Voyage ;
    :hasDeparturePort td:portA ;
    :hasArrivalPort td:portB ;
    :hasVoyageLeg td:leg ;
    :twVoyageEstimatedStartTime "2026-01-01T06:00:00Z"^^xsd:dateTime ;
    :twVoyageEstimatedEndTime "2026-01-02T06:00:00Z"^^xsd:dateTime ;
    :twDistanceInNm "120.5"^^xsd:decimal .
td:portA a :Port .
td:portB a :Port .
td:leg a :VoyageLeg ;
    :hasStartWayPoint td:wp1 ;
    :hasEndWayPoint td:wp2 ;
    :hasWeatherCondition td:wind ;
    :twTimeSharePercentage "40"^^xsd:decimal ;
    :twEngineLoadPercentage "105"^^xsd:decimal .
td:wp1 a :WayPoint ;
    :twWayPointLatitude "59.9"^^xsd:decimal ;
    :twWayPointLongitude "10.7"^^xsd:decimal ;
    :twWayPointTimestamp "2026-01-01T06:00:00Z"^^xsd:dateTime .
td:wp2 a :WayPoint ;
    :twWayPointLatitude "57.7"^^xsd:decimal ;
    :twWayPointLongitude "11.9"^^xsd:decimal .
td:wind a :WindCondition ;
    :twWindDirectionInDegrees "270"^^xsd:decimal .
td:draft a :DraftCondition ;
    :twBowDraftInM "6.1"^^xsd:decimal .
"""

# (case, text to replace, replacement, expected message fragment)
VOYAGE_FAULTS = [
    ("no-arrival-port", ":hasArrivalPort td:portB ;", "", "exactly one arrival port"),
    ("leg-without-voyage", ":hasVoyageLeg td:leg ;", "", "exactly one voyage"),
    (
        "leg-in-two-voyages",
        "td:portA a :Port .",
        "td:portA a :Port .\ntd:other a :Voyage ; :hasDeparturePort td:portA ;"
        " :hasArrivalPort td:portB ; :hasVoyageLeg td:leg .",
        "exactly one voyage",
    ),
    (
        "leg-in-two-voyages-both-sides",
        "td:leg a :VoyageLeg ;",
        "td:other a :Voyage ; :hasDeparturePort td:portA ; :hasArrivalPort td:portB .\n"
        "td:leg a :VoyageLeg ;\n    :observedDuringVoyage td:other ;",
        "exactly one voyage",
    ),
    ("no-end-waypoint", ":hasEndWayPoint td:wp2 ;", "", "exactly one end waypoint"),
    ("latitude-out-of-range", '"59.9"', '"95.0"', "latitude between -90 and 90"),
    ("longitude-out-of-range", '"10.7"', '"-181"', "longitude between -180 and 180"),
    ("wind-direction-over-360", '"270"', '"400"', "Wind direction"),
    ("negative-distance", '"120.5"', '"-1"', "Voyage distance"),
    ("time-share-over-100", '"40"', '"140"', "Leg time share"),
    ("negative-engine-load", '"105"', '"-5"', "Leg engine load"),
    ("negative-bow-draft", '"6.1"', '"-1"', "Bow draft"),
    ("start-after-end", '"2026-01-02T06:00:00Z"', '"2025-12-31T06:00:00Z"', "not after"),
    (
        "no-timezone",
        '"2026-01-02T06:00:00Z"',
        '"2026-01-02T06:00:00"',
        "Estimated end time must be",
    ),
]


def _validate(ontology: Graph, shapes: Graph, text: str):
    from pyshacl import validate

    data = Graph().parse(data=text, format="turtle")
    return validate(
        data, shacl_graph=shapes, ont_graph=ontology, inference="rdfs", abort_on_first=False
    )


def test_voyage_conforms(ontology: Graph, shapes: Graph):
    conforms, _, report = _validate(ontology, shapes, VOYAGE_DATA)
    assert conforms, report


def test_voyage_leg_linked_from_leg_conforms(ontology: Graph, shapes: Graph):
    text = VOYAGE_DATA.replace(":hasVoyageLeg td:leg ;", "").replace(
        "td:leg a :VoyageLeg ;", "td:leg a :VoyageLeg ;\n    :observedDuringVoyage td:voyage ;"
    )
    conforms, _, report = _validate(ontology, shapes, text)
    assert conforms, report


@pytest.mark.parametrize(
    "old, new, message", [f[1:] for f in VOYAGE_FAULTS], ids=[f[0] for f in VOYAGE_FAULTS]
)
def test_voyage_fault_is_reported(ontology: Graph, shapes: Graph, old: str, new: str, message):
    assert VOYAGE_DATA.count(old) == 1, f"fault case does not match the data once: {old}"
    conforms, _, report = _validate(ontology, shapes, VOYAGE_DATA.replace(old, new))
    assert not conforms
    assert message in report, report
