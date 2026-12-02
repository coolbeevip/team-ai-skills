import argparse
from collections import Counter
from dataclasses import dataclass, field, replace
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


@dataclass
class Diagram:
    caption: bool = False
    labels: list[str] = field(default_factory=list)
    connector: bool = False


@dataclass
class Entry:
    key: str
    kind: str
    anchor: str
    targets: set[str] = field(default_factory=set)
    title: bool = False
    body: bool = False
    links: list[str] = field(default_factory=list)
    diagrams: list[Diagram] = field(default_factory=list)


@dataclass
class Element:
    tag: str
    entry: Entry | None = None
    field: str = ""
    hidden: bool = False
    folded: bool = False
    diagram: Diagram | None = None
    in_graph: bool = False
    in_main: bool = False
    anchor: str = ""
    chapter: str = ""


class CapabilityReader(HTMLParser):
    void = set("area base br col embed hr img input link meta param source track wbr".split())
    uml_types = {
        "activity", "sequence", "state", "class", "component", "object", "use-case",
        "package", "deployment", "communication", "composite-structure", "timing",
        "interaction-overview", "profile",
    }

    def __init__(self):
        super().__init__()
        self.issues: list[str] = []
        self.entries: list[Entry] = []
        self.stack = [Element("")]
        self.ids = Counter()
        self.fragments = set()
        self.chapters = []
        self.object_links = set()
        self.index_rows = set()
        self.module_maps: list[Diagram] = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        anchor = attrs.get("id")
        if anchor:
            self.ids[anchor] += 1
        href = attrs.get("href") or ""
        if tag == "a" and href.startswith("#") and len(href) > 1:
            self.fragments.add(unquote(href[1:]))
        if tag in self.void:
            return
        parent = self.stack[-1]
        node = replace(parent, tag=tag)
        node.in_main = parent.in_main or tag == "main"
        node.hidden = parent.hidden or "hidden" in attrs or tag in ("template", "script", "style")
        node.folded = parent.folded or tag == "details"
        self.stack.append(node)
        if not node.in_main or node.hidden:
            return
        if tag == "details" and "sources" not in (attrs.get("class") or "").split():
            self.issues.append("only source evidence may be collapsible in main")
        if not node.folded:
            self.record_structure(node, attrs, anchor, href)
            self.record_diagram(node, attrs)
        if node.entry and tag == "a" and href:
            node.entry.links.append(href)

    def record_structure(self, node, attrs, anchor, href):
        if node.tag == "section" and "data-spkds" in attrs:
            node.chapter = attrs["data-spkds"]
            self.chapters.append((node.chapter, anchor))
        node.anchor = anchor or node.anchor
        if node.chapter == "12" and anchor and node.tag != "section":
            self.index_rows.add(anchor)

        if node.tag == "article":
            for kind, required_chapter in (("capability", "02"), ("module", "05")):
                attribute = f"data-{kind}"
                if attribute in attrs:
                    entry = Entry(attrs[attribute] or "", kind, anchor or "")
                    if node.chapter != required_chapter or not anchor or node.entry:
                        self.issues.append(f"{entry.key}: expected anchored {kind} in chapter {required_chapter}")
                    self.entries.append(entry)
                    node.entry = entry

        if node.tag == "a" and href.startswith("#"):
            target = unquote(href[1:])
            if node.chapter and node.anchor:
                self.object_links.add((node.anchor, target))
            if node.entry:
                node.entry.targets.add(target)
        if node.tag in ("h2", "h3", "h4"):
            node.field = "title"
        elif node.tag in ("p", "li", "dd"):
            node.field = "body"

    def record_diagram(self, node, attrs):
        if node.chapter != "05":
            return
        if node.tag == "figure":
            node.diagram = Diagram()
            diagrams = node.entry.diagrams if node.entry else self.module_maps
            diagrams.append(node.diagram)
        if node.diagram is None:
            return
        if node.tag == "svg":
            node.in_graph = node.entry is None or attrs.get("data-uml") in self.uml_types
        elif node.tag == "defs":
            node.in_graph = False
        elif node.in_graph and node.tag in {"line", "polyline", "path"}:
            node.diagram.connector = True

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                break

    def handle_data(self, data):
        node = self.stack[-1]
        if node.hidden or not data.strip():
            return
        if node.entry and node.field and not node.folded:
            setattr(node.entry, node.field, True)
        if node.diagram and not node.folded:
            tags = {el.tag for el in self.stack if el.diagram is node.diagram}
            if "figcaption" in tags:
                node.diagram.caption = True
            if node.in_graph and "text" in tags:
                node.diagram.labels.append(data.strip())


def valid_diagram(diagram):
    return diagram.caption and diagram.connector and len(set(diagram.labels)) >= 2


def evidence_link(report, href):
    link = urlsplit(href)
    path = Path(unquote(link.path).lower())
    if (path.suffix in {".md", ".mdx", ".rst", ".adoc", ".pdf", ".txt"}
            or path.name.startswith("readme") or {"doc", "docs", "documentation"} & set(path.parts)):
        return False
    if link.scheme in ("http", "https"):
        return bool(link.netloc and link.path.strip("/"))
    if link.scheme or link.netloc or not link.path:
        return False
    target = (report.parent / unquote(link.path)).resolve()
    return target != report.resolve() and target.is_file()


def inventory_issues(reader, core, modules):
    issues = []
    for kind, expected in (("capability", set(core)), ("module", set(modules))):
        counts = Counter(entry.key for entry in reader.entries if entry.kind == kind)
        issues.extend(f"{kind} {key}: missing from report" for key in sorted(expected - counts.keys()))
        issues.extend(f"{kind} {key}: reconcile with inventory" for key in sorted(counts.keys() - expected))
        issues.extend(f"{kind} {key}: duplicate entry" for key, count in counts.items() if count > 1)
    return issues


def navigation_issues(reader, template):
    issues = []
    if reader.chapters != template.chapters:
        issues.append("expected all 18 SPKDS chapters in order with stable anchors")
    chapters = {anchor for _, anchor in reader.chapters}
    if not any(
        source in reader.index_rows and target not in reader.index_rows | chapters
        and (target, source) in reader.object_links
        for source, target in reader.object_links
    ):
        issues.append("missing two-way link between a code index entry and a knowledge object")
    for fragment in sorted(reader.fragments - reader.ids.keys()):
        issues.append(f"broken internal link: #{fragment}")
    for anchor, count in reader.ids.items():
        if count > 1:
            issues.append(f"duplicate anchor: #{anchor}")
    return issues


def content_issues(reader, report):
    issues = []
    module_anchors = {entry.anchor for entry in reader.entries if entry.kind == "module"}
    if not any(valid_diagram(diagram) for diagram in reader.module_maps):
        issues.append("chapter 05: missing module relationship diagram")
    for entry in reader.entries:
        key = entry.key
        if entry.kind == "capability" and not entry.targets & module_anchors:
            issues.append(f"{key}: missing link to a module entry")
        if not entry.title or not entry.body:
            issues.append(f"{key}: missing heading or visible explanation")
        if not any(evidence_link(report, href) for href in entry.links):
            issues.append(f"{key}: missing source link")
        if entry.kind == "module" and not any(valid_diagram(diagram) for diagram in entry.diagrams):
            issues.append(f"{key}: missing visible captioned UML")
    return issues


def read_report(path):
    reader = CapabilityReader()
    reader.feed(path.read_text(encoding="utf-8"))
    reader.close()
    return reader


def main():
    parser = argparse.ArgumentParser(description="Check report coverage against independent capability and module inventories.")
    parser.add_argument("report", type=Path)
    parser.add_argument("--core", action="append", required=True, metavar="KEY")
    parser.add_argument("--module", action="append", required=True, metavar="KEY")
    args = parser.parse_args()
    try:
        reader = read_report(args.report)
        template = read_report(Path(__file__).resolve().parents[1] / "assets/engineering.html")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    issues = [
        *reader.issues,
        *inventory_issues(reader, args.core, args.module),
        *navigation_issues(reader, template),
        *content_issues(reader, args.report),
    ]
    if issues:
        print("\n".join(dict.fromkeys(issues)))
        return 1
    print(f"Structural coverage: {len(set(args.core))} capabilities, {len(set(args.module))} modules. Semantic review required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
