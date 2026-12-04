"""inject_annotations: the "already annotated" check looks only at the property's own block."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from align_imo import inject_annotations  # noqa: E402

TTL = """:twFirst a owl:DatatypeProperty ;
    rdfs:label "First" ;
    rdfs:comment "First property." ;
    rdfs:range xsd:string .

:twSecond a owl:DatatypeProperty ;
    rdfs:label "Second" ;
    rdfs:comment "Second property." ;
    skos:notation "IMO0002" ;
    rdfs:range xsd:string .
"""


def test_property_before_an_annotated_one_is_annotated():
    text, injected = inject_annotations(TTL, ":twFirst", "IMO0001", "Name", "Definition.")
    assert injected
    first_block = text.split("\n\n")[0]
    assert 'skos:notation "IMO0001"' in first_block
    assert "dcterms:source <https://www.imo.org/>" in first_block


def test_annotated_property_is_skipped():
    text, injected = inject_annotations(TTL, ":twSecond", "IMO0003", "Name", "Definition.")
    assert not injected
    assert text == TTL
