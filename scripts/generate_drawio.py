#!/usr/bin/env python3
"""
generate_drawio.py — Generate Graffoo-style draw.io diagrams of the TwinShip modules
for the paper.

What each figure shows is set in scripts/figures.toml (classes, data properties,
hidden edges). Graphviz (`dot`) computes the layout: box positions and edge routes,
so boxes don't overlap and edges avoid crossing where it can. The result is written
as editable .drawio files; scripts/generate_figures.sh exports them to PDF.

Requires the Graphviz `dot` program on the PATH (no Python dependency).

Usage:
    uv run python scripts/generate_drawio.py
    uv run python scripts/generate_drawio.py --out-dir diagrams --config scripts/figures.toml
"""

from __future__ import annotations

import argparse
import fnmatch
import html as _html
import json
import shutil
import subprocess
from collections import defaultdict
from dataclasses import dataclass, field
from pathlib import Path
from xml.etree import ElementTree as ET

from rdflib import BNode, Graph, Literal, Namespace, OWL, RDF, RDFS, URIRef

try:
    import tomllib
except ImportError:  # Python < 3.11
    tomllib = None

TW_NS = "https://twin-ship.eu/twinship#"
TW = Namespace(TW_NS)
MODULE_IRI = "https://twin-ship.eu/twinship/"

BASE_FILE = "model/twinship-base.ttl"
CORE_FILE = "model/twinship-core.ttl"
# Read for the modules figure only (imports, description); its classes stay external
QUDT_VOCAB_FILE = "model/twinship-qudt-vocabulary.ttl"
MODULE_DIR = "model/modules"
IDO_FILE = "model/external/IDO_20240503.ttl"

# ---------------------------------------------------------------------------
# Graffoo colours (fill, stroke) per module
# ---------------------------------------------------------------------------

MOD_CLR: dict[str, tuple[str, str]] = {
    "vessel": ("#DAE8FC", "#6C8EBF"),
    "operational-context": ("#D5E8D4", "#82B366"),
    "operational-modes": ("#FFE6CC", "#D79B00"),
    "weather-conditions": ("#E1D5E7", "#9673A6"),
    "statistics": ("#FFF2CC", "#D6B656"),
    "base": ("#F5F5F5", "#666666"),
    "core": ("#D4D4D4", "#333333"),
    "qudt-vocabulary": ("#F5F5F5", "#666666"),
}
CLR_EXTERNAL = ("#F5F5F5", "#666666")

# ---------------------------------------------------------------------------
# Text metrics (px); draw.io px ≈ PDF pt
# ---------------------------------------------------------------------------

FONT_NAME = 12  # class names
FONT_PROP = 11  # data properties, edge labels, module descriptions
CHAR_W_NAME = 7.4  # average bold Helvetica width at 12 px
CHAR_W_PROP = 6.1  # average Helvetica width at 11 px
LINE_H_NAME = 18
LINE_H_PROP = 14
BOX_PAD_X = 10
BOX_PAD_Y = 6
MARGIN = 10

# ---------------------------------------------------------------------------
# Ontology data
# ---------------------------------------------------------------------------


def _local(uri: URIRef) -> str:
    s = str(uri)
    return s.split("#")[-1] if "#" in s else s.rstrip("/").split("/")[-1]


@dataclass
class Ontology:
    """Classes, restrictions and imports of the TwinShip modules."""

    cls_module: dict[URIRef, str] = field(default_factory=dict)
    subclass: list[tuple[URIRef, URIRef]] = field(default_factory=list)  # (child, parent)
    obj_links: list[tuple[str, URIRef, URIRef]] = field(default_factory=list)  # (prop, s, t)
    data_props: dict[URIRef, list[tuple[str, str]]] = field(
        default_factory=lambda: defaultdict(list)
    )
    imports: dict[str, list[str]] = field(default_factory=dict)  # module -> imported modules
    descriptions: dict[str, str] = field(default_factory=dict)


def _module_name(iri: str) -> str:
    name = iri[len(MODULE_IRI) :] if iri.startswith(MODULE_IRI) else iri
    return name.split("/")[0] or "base"


def load_ontology() -> Ontology:
    """Parse base, core and the domain modules (IDO only for its object properties).

    The TwinShip QUDT vocabulary counts as a module for imports and descriptions only,
    so the module figures keep drawing its classes as external.
    """
    files = {"base": BASE_FILE, "core": CORE_FILE}
    for p in sorted(Path(MODULE_DIR).glob("*.ttl")):
        files[p.stem] = str(p)
    meta_files = {"qudt-vocabulary": QUDT_VOCAB_FILE}
    meta_graphs = {name: Graph().parse(path, format="turtle") for name, path in meta_files.items()}

    graphs = {name: Graph().parse(path, format="turtle") for name, path in files.items()}
    obj_props: set[URIRef] = set()
    data_props: set[URIRef] = set()
    for g in [*graphs.values(), Graph().parse(IDO_FILE, format="turtle")]:
        obj_props |= set(g.subjects(RDF.type, OWL.ObjectProperty))
        data_props |= set(g.subjects(RDF.type, OWL.DatatypeProperty))

    onto = Ontology()
    known = set(files) | set(meta_files)
    for name, g in [*graphs.items(), *meta_graphs.items()]:
        imported = [_module_name(str(o)) for o in g.objects(None, OWL.imports)]
        onto.imports[name] = sorted(m for m in imported if m in known and m != name)
        for ont in g.subjects(RDF.type, OWL.Ontology):
            desc = g.value(ont, RDFS.comment) or g.value(
                ont, URIRef("http://purl.org/dc/terms/description")
            )
            if isinstance(desc, Literal):
                onto.descriptions[name] = str(desc)
        if name in meta_graphs:
            continue
        for c in g.subjects(RDF.type, OWL.Class):
            if isinstance(c, URIRef) and str(c).startswith(TW_NS):
                onto.cls_module.setdefault(c, name)

    seen: set[tuple[str, URIRef, URIRef]] = set()
    for g in graphs.values():
        for child, parent in g.subject_objects(RDFS.subClassOf):
            if isinstance(parent, URIRef) and str(child).startswith(TW_NS):
                if str(parent).startswith(TW_NS) and (child, parent) not in onto.subclass:
                    onto.subclass.append((child, parent))
                continue
            if not isinstance(parent, BNode):
                continue
            prop = g.value(parent, OWL.onProperty)
            val = g.value(parent, OWL.someValuesFrom) or g.value(parent, OWL.allValuesFrom)
            val = val or g.value(parent, OWL.onClass) or g.value(parent, OWL.onDataRange)
            if prop is None or val is None or isinstance(val, BNode):
                continue
            if prop in data_props:
                entry = (_local(prop), _local(val))
                if entry not in onto.data_props[child]:
                    onto.data_props[child].append(entry)
            elif prop in obj_props:
                key = (_local(prop), child, val)
                if key not in seen:
                    seen.add(key)
                    onto.obj_links.append(key)
    return onto


# ---------------------------------------------------------------------------
# Figure configuration
# ---------------------------------------------------------------------------


@dataclass
class Figure:
    name: str
    kind: str = "module"  # module | overview | modules
    module: str = ""
    classes: list[str] = field(default_factory=list)  # empty = all classes of the module
    external: list[str] = field(default_factory=list)  # classes of other modules to show
    show_parents: bool = True  # draw external superclasses (e.g. TwinShipQuality)
    props: str = "few"  # none | count | few | all
    max_props: int = 3
    hide_edges: list[str] = field(default_factory=list)  # property name patterns
    inbound: bool = False  # also draw links from `external` classes into the module
    rankdir: str = "auto"  # TB | LR | auto (try both, keep the better fit)
    nodesep: float = 0.2
    ranksep: float = 0.35
    width: int = 900  # print area (px): figure* is 174 mm wide, so 900 px prints 12 px at ~6.6 pt
    height: int = 900
    stagger: int = -1  # rows to spread wide fan-outs over (Graphviz unflatten -l); -1 = try 0, 2, 3
    subclass_constraint: bool = True
    link_constraint: bool = True


def load_config(path: Path) -> tuple[dict, list[Figure]]:
    if tomllib is None:
        raise SystemExit("generate_drawio.py needs Python 3.11 or later (tomllib).")
    with open(path, "rb") as f:
        cfg = tomllib.load(f)
    unknown = sorted(set(cfg) - {"defaults", "module_descriptions", "figure"})
    if unknown or not cfg.get("figure"):
        raise SystemExit(f"{path}: unknown tables {unknown} or no [[figure]] entries")
    defaults = cfg.get("defaults", {})
    modules = {p.stem for p in Path(MODULE_DIR).glob("*.ttl")}
    figures, names = [], set()
    for entry in cfg["figure"]:
        merged = {**defaults, **entry}
        name = entry.get("name", "?")
        unknown = sorted(k for k in merged if k not in Figure.__dataclass_fields__)
        if unknown:
            raise SystemExit(f"{path}: unknown keys for figure {name!r}: {unknown}")
        fig = Figure(**merged)
        problems = []
        if fig.kind not in ("module", "overview", "modules"):
            problems.append(f"kind {fig.kind!r}")
        if fig.props not in ("none", "count", "few", "all"):
            problems.append(f"props {fig.props!r}")
        if fig.kind == "module" and fig.module not in modules:
            problems.append(f"module {fig.module!r}")
        if fig.rankdir not in ("TB", "LR", "auto"):
            problems.append(f"rankdir {fig.rankdir!r}")
        if fig.name in names:
            problems.append("duplicate name")
        if problems:
            raise SystemExit(f"{path}: figure {name!r}: invalid {', '.join(problems)}")
        names.add(fig.name)
        figures.append(fig)
    return cfg, figures


# ---------------------------------------------------------------------------
# Diagram model
# ---------------------------------------------------------------------------


@dataclass
class Node:
    id: str
    title: str
    lines: list[str]
    fill: str
    stroke: str
    subtitle: str = ""
    cluster: str = ""
    w: float = 0
    h: float = 0
    x: float = 0
    y: float = 0


@dataclass
class Edge:
    src: str
    tgt: str
    label: str = ""
    kind: str = "link"  # link | subclass | import
    dashed: bool = False
    both: bool = False  # the same property also runs back: one line, two arrowheads
    points: list[tuple[float, float]] = field(default_factory=list)
    label_pos: tuple[float, float] | None = None


def _size(node: Node) -> None:
    widths = [len(node.title) * CHAR_W_NAME]
    widths += [len(line) * CHAR_W_PROP for line in node.lines]
    if node.subtitle:
        widths.append(len(node.subtitle) * CHAR_W_PROP)
    node.w = round(max(widths) + 2 * BOX_PAD_X)
    extra = len(node.lines) + (1 if node.subtitle else 0)
    node.h = round(LINE_H_NAME + extra * LINE_H_PROP + 2 * BOX_PAD_Y)


def _hidden(prop: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatchcase(prop, p) for p in patterns)


def _prop_lines(fig: Figure, props: list[tuple[str, str]]) -> list[str]:
    if fig.props == "none" or not props:
        return []
    props = sorted(props)
    lines = [f"{p} : {t}" for p, t in props]
    if fig.props == "count":
        return [f"{len(lines)} data properties" if len(lines) > 1 else "1 data property"]
    if fig.props == "few" and len(lines) > fig.max_props:
        rest = len(lines) - fig.max_props
        lines = lines[: fig.max_props] + [f"+{rest} more data properties"]
    return lines


def _link_edges(
    links: list[tuple[str, URIRef, URIRef]],
    nodes: dict[URIRef, Node],
    onto: Ontology,
    dash_cross: bool,
) -> list[Edge]:
    """One edge per pair and direction, labelled with all its properties.

    A property that runs both ways between two classes is drawn once, with two
    arrowheads; one-way properties between the same classes get their own edges.
    """
    props: dict[tuple[URIRef, URIRef], list[str]] = defaultdict(list)
    for p, s, t in links:
        if p not in props[(s, t)]:
            props[(s, t)].append(p)
    edges: list[Edge] = []
    done: set[frozenset] = set()
    for s, t in list(props):
        pair = frozenset((s, t))
        if pair in done:
            continue
        done.add(pair)
        fwd, back = props.get((s, t), []), props.get((t, s), []) if s != t else []
        both = [p for p in fwd if p in back]
        dashed = dash_cross and onto.cls_module.get(s) != onto.cls_module.get(t)
        if both:
            edges.append(Edge(nodes[s].id, nodes[t].id, ", ".join(both), dashed=dashed, both=True))
        rest = [p for p in fwd if p not in both]
        if rest:
            edges.append(Edge(nodes[s].id, nodes[t].id, ", ".join(rest), dashed=dashed))
        rest = [p for p in back if p not in both]
        if rest:
            edges.append(Edge(nodes[t].id, nodes[s].id, ", ".join(rest), dashed=dashed))
    return edges


def build_module_figure(fig: Figure, onto: Ontology) -> tuple[list[Node], list[Edge]]:
    by_name = {_local(c): c for c in onto.cls_module}
    own = [c for c, m in onto.cls_module.items() if m == fig.module]
    if fig.classes:
        missing = [n for n in fig.classes if n not in by_name]
        if missing:
            raise SystemExit(f"{fig.name}: unknown classes in figures.toml: {missing}")
        shown = [by_name[n] for n in fig.classes]
    else:
        shown = sorted(own, key=_local)
    external = [by_name[n] for n in fig.external if n in by_name]
    missing = [n for n in fig.external if n not in by_name]
    if missing:
        raise SystemExit(f"{fig.name}: unknown external classes in figures.toml: {missing}")

    fill, stroke = MOD_CLR.get(fig.module, CLR_EXTERNAL)
    nodes: dict[URIRef, Node] = {}

    def add(cls: URIRef, is_own: bool) -> None:
        if cls in nodes:
            return
        mod = onto.cls_module.get(cls, "base")
        if is_own:
            lines = _prop_lines(fig, onto.data_props.get(cls, []))
            node = Node(f"n{len(nodes)}", _local(cls), lines, fill, stroke)
        else:
            f, s = MOD_CLR.get(mod, CLR_EXTERNAL) if mod != "base" else CLR_EXTERNAL
            node = Node(f"n{len(nodes)}", _local(cls), [], f, s, subtitle=f"({mod})")
        _size(node)
        nodes[cls] = node

    for c in shown:
        add(c, onto.cls_module.get(c) == fig.module)
    for c in external:
        add(c, False)

    edges: list[Edge] = []
    shown_set = set(shown)
    if fig.show_parents:
        for child, parent in onto.subclass:
            if child in shown_set and parent not in nodes and onto.cls_module.get(parent):
                if onto.cls_module[parent] != fig.module:
                    add(parent, False)
    for child, parent in onto.subclass:
        if child in nodes and parent in nodes:
            edges.append(Edge(nodes[child].id, nodes[parent].id, kind="subclass"))

    links = [
        (prop, s, t)
        for prop, s, t in onto.obj_links
        if not _hidden(prop, fig.hide_edges)
        and s in nodes
        and t in nodes
        and (s in shown_set or (fig.inbound and t in shown_set))
    ]
    edges += _link_edges(links, nodes, onto, dash_cross=True)
    return list(nodes.values()), edges


def build_overview(fig: Figure, onto: Ontology) -> tuple[list[Node], list[Edge]]:
    domain = {m for m in onto.cls_module.values() if m not in ("base", "core")}
    cross = [
        (p, s, t)
        for p, s, t in onto.obj_links
        if not _hidden(p, fig.hide_edges)
        and onto.cls_module.get(s) in domain
        and onto.cls_module.get(t) in domain
        and onto.cls_module[s] != onto.cls_module[t]
    ]
    if fig.classes:  # exactly these classes, and all links among them
        known = {_local(c) for c in onto.cls_module}
        missing = [n for n in fig.classes if n not in known]
        if missing:
            raise SystemExit(f"{fig.name}: unknown classes in figures.toml: {missing}")
        classes = {c for c in onto.cls_module if _local(c) in fig.classes}
        cross = [
            (p, s, t)
            for p, s, t in onto.obj_links
            if s in classes and t in classes and not _hidden(p, fig.hide_edges)
        ]
    else:
        classes = {c for _, s, t in cross for c in (s, t)}
    nodes: dict[URIRef, Node] = {}
    for c in sorted(classes, key=_local):
        mod = onto.cls_module[c]
        f, s = MOD_CLR.get(mod, CLR_EXTERNAL)
        node = Node(f"n{len(nodes)}", _local(c), [], f, s, cluster=mod)
        _size(node)
        nodes[c] = node
    return list(nodes.values()), _link_edges(cross, nodes, onto, dash_cross=False)


def build_modules(fig: Figure, onto: Ontology, cfg: dict) -> tuple[list[Node], list[Edge]]:
    desc = cfg.get("module_descriptions", {})
    nodes: dict[str, Node] = {}
    infra = ("base", "qudt-vocabulary", "core")  # file-name titles, grey
    names = ["base", "qudt-vocabulary", *sorted(m for m in onto.imports if m not in infra), "core"]
    for m in [n for n in names if n in onto.imports]:
        f, s = MOD_CLR.get(m, CLR_EXTERNAL)
        title = f"twinship-{m}" if m in infra else m
        lines = [desc[m]] if m in desc else []
        node = Node(f"m_{m.replace('-', '_')}", title, lines, f, s)
        _size(node)
        nodes[m] = node
    edges: list[Edge] = []
    for m, imported in onto.imports.items():
        for dep in imported:
            if m in nodes and dep in nodes:
                edges.append(Edge(nodes[m].id, nodes[dep].id, "", kind="import", dashed=True))
    return list(nodes.values()), edges


# ---------------------------------------------------------------------------
# Layout with Graphviz
# ---------------------------------------------------------------------------


def _q(s: str) -> str:
    return '"' + s.replace('"', '\\"') + '"'


def layout(fig: Figure, nodes: list[Node], edges: list[Edge]) -> tuple[float, float]:
    """Try the configured (or every) direction and stagger; keep the best fit.

    Fit = the scale needed to print the canvas within `width` × `height` px; the
    layout that needs the least shrinking wins.
    """
    dirs = ["TB", "LR"] if fig.rankdir == "auto" else [fig.rankdir]
    staggers = sorted({0, 2, 3}) if fig.stagger < 0 else [fig.stagger]
    best = None
    for rankdir in dirs:
        for stagger in staggers:
            trial_nodes = [Node(**vars(n)) for n in nodes if n.cluster != "__boundary__"]
            trial_edges = [Edge(**vars(e)) for e in edges]
            size = _layout_once(fig, trial_nodes, trial_edges, rankdir, stagger)
            fit = max(size[0] / fig.width, size[1] / fig.height)
            if best is None or fit < best[0] - 0.01:
                best = (fit, size, trial_nodes, trial_edges, rankdir, stagger)
    fit, size, best_nodes, best_edges, rankdir, stagger = best
    nodes[:] = best_nodes
    edges[:] = best_edges
    note = f"{rankdir}, stagger {stagger}"
    if fit > 1.01:
        print(
            f"  ! {fig.name}: {size[0]:.0f} × {size[1]:.0f} px ({note}) exceeds {fig.width} × {fig.height}"
        )
    return size


def _layout_once(
    fig: Figure, nodes: list[Node], edges: list[Edge], rankdir: str, stagger: int
) -> tuple[float, float]:
    """Place nodes and route edges with `dot`; returns the canvas size."""
    out = [
        "digraph G {",
        f"graph [rankdir={rankdir}, splines=polyline, nodesep={fig.nodesep}, "
        f"ranksep={fig.ranksep}, compound=true];",
        'node [shape=box, fixedsize=true, label=""];',
        f"edge [fontname=Helvetica, fontsize={FONT_PROP}];",
    ]
    clusters: dict[str, list[Node]] = defaultdict(list)
    for n in nodes:
        clusters[n.cluster].append(n)
    for cname, members in sorted(clusters.items()):
        if cname:
            out.append(
                f"subgraph {_q('cluster_' + cname)} {{ label={_q(cname)}; fontsize=12; margin=12;"
            )
        for n in members:
            out.append(f"{n.id} [width={n.w / 72:.3f}, height={n.h / 72:.3f}];")
        if cname:
            out.append("}")
    for i, e in enumerate(edges):
        attrs = [f"id=e{i}"]
        if e.kind == "subclass":
            # parent above child: lay the edge out parent -> child
            line = f"{e.tgt} -> {e.src}"
            if not fig.subclass_constraint:
                attrs.append("constraint=false")
        else:
            line = f"{e.src} -> {e.tgt}"
            if e.kind == "link" and not fig.link_constraint:
                attrs.append("constraint=false")
            if e.label:
                attrs.append(f"label={_q(e.label)}")
        out.append(f"{line} [{', '.join(attrs)}];")
    out.append("}")
    dot = shutil.which("dot")
    if not dot:
        raise SystemExit("Graphviz `dot` not found; install it (e.g. `brew install graphviz`).")
    source = "\n".join(out)
    if stagger > 0:
        unflatten = shutil.which("unflatten")
        if unflatten:
            source = subprocess.run(
                [unflatten, "-f", "-l", str(stagger), "-c", str(stagger)],
                input=source,
                capture_output=True,
                text=True,
                check=True,
            ).stdout
    res = subprocess.run([dot, "-Tjson"], input=source, capture_output=True, text=True, check=True)
    data = json.loads(res.stdout)
    _, _, bw, bh = (float(v) for v in data["bb"].split(","))

    def pt(s: str) -> tuple[float, float]:
        x, y = s.split(",")[:2]
        return float(x) + MARGIN, bh - float(y) + MARGIN

    by_id = {n.id: n for n in nodes}
    gvid: dict[int, Node] = {}
    for obj in data.get("objects", []):
        n = by_id.get(obj.get("name"))
        if n is not None:
            cx, cy = pt(obj["pos"])
            n.x, n.y = cx - n.w / 2, cy - n.h / 2
            gvid[obj["_gvid"]] = n
        elif "bb" in obj:  # cluster
            x0, y0, x1, y1 = (float(v) for v in obj["bb"].split(","))
            obj_node = Node(
                f"c_{obj['name']}", obj.get("label", ""), [], "", "", cluster="__boundary__"
            )
            obj_node.x, obj_node.y = x0 + MARGIN, bh - y1 + MARGIN
            obj_node.w, obj_node.h = x1 - x0, y1 - y0
            nodes.insert(0, obj_node)

    by_edge = {gv.get("id"): gv for gv in data.get("edges", []) if gv.get("id")}
    for i, e in enumerate(edges):
        gv = by_edge.get(f"e{i}", {})
        raw = gv.get("pos", "").split()
        end = None
        pts = []
        for tok in raw:
            if tok.startswith("e,"):
                end = pt(tok[2:])
            elif tok.startswith("s,"):
                continue
            else:
                pts.append(pt(tok))
        poly = pts[::3] if pts else []
        if end:
            poly.append(end)
        if e.kind == "subclass":
            poly.reverse()
        e.points = poly
        if "lp" in gv:
            e.label_pos = pt(gv["lp"])
    return bw + 2 * MARGIN, bh + 2 * MARGIN


# ---------------------------------------------------------------------------
# draw.io output
# ---------------------------------------------------------------------------


def _label(n: Node) -> str:
    out = f"<b>{_html.escape(n.title)}</b>"
    if n.subtitle:
        out += f"<br/><font style='font-size:{FONT_PROP}px;'>{_html.escape(n.subtitle)}</font>"
    for line in n.lines:
        out += f"<br/><font style='font-size:{FONT_PROP}px;'>{_html.escape(line)}</font>"
    return out


def _rel(n: Node, p: tuple[float, float]) -> tuple[float, float]:
    rx = min(1.0, max(0.0, (p[0] - n.x) / n.w)) if n.w else 0.5
    ry = min(1.0, max(0.0, (p[1] - n.y) / n.h)) if n.h else 0.5
    return round(rx, 3), round(ry, 3)


def _closest(
    points: list[tuple[float, float]], p: tuple[float, float]
) -> tuple[float, tuple[float, float]]:
    """Fraction along the polyline of the point closest to p, and that point."""
    segs = list(zip(points, points[1:]))
    lengths = [((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5 for a, b in segs]
    total = sum(lengths) or 1.0
    best = (float("inf"), 0.5, points[0] if points else p)
    walked = 0.0
    for (a, b), seg_len in zip(segs, lengths):
        if seg_len == 0:
            continue
        t = ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / seg_len**2
        t = min(1.0, max(0.0, t))
        q = (a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]))
        d = (q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2
        if d < best[0]:
            best = (d, (walked + t * seg_len) / total, q)
        walked += seg_len
    return best[1], best[2]


def write_drawio(
    fig: Figure, nodes: list[Node], edges: list[Edge], size: tuple[float, float], out: Path
) -> None:
    mxfile = ET.Element("mxfile")
    diagram = ET.SubElement(mxfile, "diagram", name=fig.name)
    model = ET.SubElement(
        diagram,
        "mxGraphModel",
        grid="1",
        gridSize="10",
        guides="1",
        connect="1",
        arrows="1",
        page="1",
        pageScale="1",
        pageWidth=str(round(size[0])),
        pageHeight=str(round(size[1])),
        math="0",
        shadow="0",
    )
    root = ET.SubElement(model, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    def geo(cell: ET.Element, x: float, y: float, w: float, h: float) -> None:
        ET.SubElement(
            cell,
            "mxGeometry",
            x=f"{x:.1f}",
            y=f"{y:.1f}",
            width=f"{w:.1f}",
            height=f"{h:.1f}",
            **{"as": "geometry"},
        )

    by_id = {n.id: n for n in nodes}
    for n in nodes:
        if n.cluster == "__boundary__":
            f, s = MOD_CLR.get(n.title, CLR_EXTERNAL)
            style = (
                f"rounded=1;arcSize=4;whiteSpace=wrap;html=1;dashed=1;dashPattern=8 4;"
                f"fillColor={f};strokeColor={s};strokeWidth=2;opacity=60;"
                f"fontStyle=1;fontSize={FONT_NAME};verticalAlign=top;align=left;spacingLeft=8;"
            )
            cell = ET.SubElement(
                root,
                "mxCell",
                id=n.id,
                value=_html.escape(n.title),
                style=style,
                vertex="1",
                parent="1",
            )
            geo(cell, n.x, n.y, n.w, n.h)
    for n in nodes:
        if n.cluster == "__boundary__":
            continue
        style = (
            f"rounded=1;arcSize=10;whiteSpace=wrap;html=1;fillColor={n.fill};strokeColor={n.stroke};"
            f"fontSize={FONT_NAME};verticalAlign=middle;align=center;spacing=4;"
        )
        cell = ET.SubElement(
            root, "mxCell", id=n.id, value=_label(n), style=style, vertex="1", parent="1"
        )
        geo(cell, n.x, n.y, n.w, n.h)

    for i, e in enumerate(edges):
        src, tgt = by_id[e.src], by_id[e.tgt]
        if e.kind == "subclass":
            head = "endArrow=block;endFill=0;endSize=10;"
        else:
            head = "endArrow=open;endSize=8;"
        dash = "dashed=1;" if e.dashed else ""
        if e.both:
            head += "startArrow=open;startSize=8;"
        style = f"{head}{dash}html=1;rounded=0;strokeColor=#333333;fontSize={FONT_PROP};labelBackgroundColor=#FFFFFF;"
        if len(e.points) >= 2:
            ex, ey = _rel(src, e.points[0])
            nx, ny = _rel(tgt, e.points[-1])
            style += (
                f"exitX={ex};exitY={ey};exitPerimeter=0;entryX={nx};entryY={ny};entryPerimeter=0;"
            )
        cell = ET.SubElement(
            root,
            "mxCell",
            id=f"e{i}",
            value=_html.escape(e.label),
            style=style,
            edge="1",
            source=e.src,
            target=e.tgt,
            parent="1",
        )
        g = ET.SubElement(cell, "mxGeometry", relative="1", **{"as": "geometry"})
        inner = e.points[1:-1]
        if inner:
            arr = ET.SubElement(g, "Array", **{"as": "points"})
            for x, y in inner:
                ET.SubElement(arr, "mxPoint", x=f"{x:.1f}", y=f"{y:.1f}")
        if e.label and e.label_pos and len(e.points) >= 2:
            frac, q = _closest(e.points, e.label_pos)
            g.set("x", f"{2 * frac - 1:.3f}")
            ET.SubElement(
                g,
                "mxPoint",
                x=f"{e.label_pos[0] - q[0]:.1f}",
                y=f"{e.label_pos[1] - q[1]:.1f}",
                **{"as": "offset"},
            )

    ET.indent(mxfile, space="  ")
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n')
        ET.ElementTree(mxfile).write(f, encoding="unicode", xml_declaration=False)
    print(f"  ✓ {out} ({size[0]:.0f} × {size[1]:.0f} px)")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


@dataclass
class Result:
    path: Path
    size: tuple[float, float]
    fit: float  # scale needed to print within the figure's width × height (≤ 1: fits)


def generate(config: Path, out_dir: Path, only: list[str] | None = None) -> list[Result]:
    cfg, figures = load_config(config)
    onto = load_ontology()
    written = []
    for fig in figures:
        if only and fig.name not in only:
            continue
        if fig.kind == "modules":
            nodes, edges = build_modules(fig, onto, cfg)
        elif fig.kind == "overview":
            nodes, edges = build_overview(fig, onto)
        else:
            nodes, edges = build_module_figure(fig, onto)
        size = layout(fig, nodes, edges)
        path = out_dir / f"{fig.name}.drawio"
        write_drawio(fig, nodes, edges, size, path)
        written.append(Result(path, size, max(size[0] / fig.width, size[1] / fig.height)))
    return written


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--out-dir", default="diagrams", help="Output directory (default: diagrams)"
    )
    parser.add_argument(
        "--config", default="scripts/figures.toml", help="Figure configuration (TOML)"
    )
    parser.add_argument("--only", nargs="*", help="Generate only these figures")
    parser.add_argument(
        "--paths-file", help="Also write the paths of the generated files to this file"
    )
    args = parser.parse_args()
    print(f"Generating diagrams → {args.out_dir}/")
    written = generate(Path(args.config), Path(args.out_dir), args.only)
    if args.paths_file:
        Path(args.paths_file).write_text("".join(f"{r.path}\n" for r in written), encoding="utf-8")
    print(f"Done — {len(written)} files written.")


if __name__ == "__main__":
    main()
