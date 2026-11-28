import argparse
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


@dataclass
class Diagram:
    caption: bool = False
    labels: list[str] = field(default_factory=list)
    connector: bool = False


@dataclass
class Capability:
    key: str
    title: bool = False
    body: bool = False
    links: list[str] = field(default_factory=list)
    diagrams: list[Diagram] = field(default_factory=list)


@dataclass
class Element:
    tag: str
    entry: Capability | None = None
    field: str = ""
    hidden: bool = False
    folded: bool = False
    diagram: Diagram | None = None
    uml: bool = False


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
        self.entries: list[Capability] = []
        self.stack = [Element("")]

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in self.void:
            return
        parent = self.stack[-1]
        hidden = parent.hidden or "hidden" in attrs or tag in ("template", "script", "style")
        folded = parent.folded or tag == "details"
        if tag == "details" and any(el.tag == "main" for el in self.stack):
            if "sources" not in attrs.get("class", "").split():
                self.issues.append("only source evidence may be collapsible in main")
        entry = parent.entry
        if tag == "article" and "data-capability" in attrs and not hidden and not folded:
            entry = Capability(attrs["data-capability"] or "")
            self.entries.append(entry)
        text_field = parent.field
        if tag in ("h2", "h3", "h4"):
            text_field = "title"
        elif tag in ("p", "li", "dd"):
            text_field = "body"
        if entry and not hidden and tag == "a" and attrs.get("href"):
            entry.links.append(attrs["href"])
        diagram = parent.diagram
        uml = parent.uml
        if entry and not hidden and not folded:
            if tag == "figure":
                diagram = Diagram()
                entry.diagrams.append(diagram)
            if diagram and tag == "svg":
                uml = attrs.get("data-uml") in self.uml_types
            if uml and diagram and tag in {"line", "polyline", "path"} and not any(
                el.tag == "defs" for el in self.stack
            ):
                diagram.connector = True
        self.stack.append(Element(tag, entry, text_field, hidden, folded, diagram, uml))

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
            if node.uml and "text" in tags:
                node.diagram.labels.append(data.strip())


def evidence_link(report, href):
    link = urlsplit(href)
    if link.scheme in ("http", "https"):
        return bool(link.netloc and link.path.strip("/"))
    if link.scheme or link.netloc or not link.path:
        return False
    target = (report.parent / unquote(link.path)).resolve()
    return target != report.resolve() and target.is_file()


def main():
    parser = argparse.ArgumentParser(description="Check report coverage against independently identified core capabilities.")
    parser.add_argument("report", type=Path)
    parser.add_argument("--core", action="append", required=True, metavar="KEY")
    args = parser.parse_args()
    reader = CapabilityReader()
    try:
        reader.feed(args.report.read_text(encoding="utf-8"))
        reader.close()
    except (OSError, UnicodeError) as error:
        parser.error(str(error))
    expected = set(args.core)
    counts = Counter(entry.key for entry in reader.entries)
    issues = reader.issues + [f"{key}: missing from report" for key in sorted(expected - counts.keys())]
    issues.extend(f"{key}: reconcile with inventory" for key in sorted(counts.keys() - expected))
    for entry in reader.entries:
        key = entry.key
        if counts[key] > 1:
            issues.append(f"{key}: duplicate entry")
        if not entry.title or not entry.body:
            issues.append(f"{key}: missing heading or visible explanation")
        if not any(evidence_link(args.report, href) for href in entry.links):
            issues.append(f"{key}: missing source link")
        if not any(
            diagram.caption and diagram.connector and len(set(diagram.labels)) >= 2
            for diagram in entry.diagrams
        ):
            issues.append(f"{key}: missing visible captioned UML")
    if issues:
        print("\n".join(dict.fromkeys(issues)))
        return 1
    print(f"Structural coverage: {len(expected)} capabilities. Semantic review required.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
