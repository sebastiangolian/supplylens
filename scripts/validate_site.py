#!/usr/bin/env python3
"""Validate repository Markdown links and the built static Pages site."""
from __future__ import annotations
import argparse, html, re, sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK = re.compile(r"!?\[[^\]]*\]\((?:<([^>]+)>|([^\s)]+))(?:\s+[^)]*)?\)")
REF = re.compile(r"^\s*\[([^\]]+)\]:\s*(\S+)", re.MULTILINE)

def slug_heading(value: str) -> str:
    value = re.sub(r"`([^`]*)`", r"\1", value)
    value = re.sub(r"<[^>]+>", "", value).strip().lower()
    value = re.sub(r"[^\w\- ]", "", value, flags=re.UNICODE)
    return re.sub(r"\s+", "-", value)

def markdown_anchors(path: Path) -> set[str]:
    anchors, counts = set(), {}
    for line in path.read_text(encoding="utf-8").splitlines():
        match = re.match(r"^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if match:
            base = slug_heading(match.group(1))
            count = counts.get(base, 0)
            counts[base] = count + 1
            anchors.add(base if count == 0 else f"{base}-{count}")
    return anchors

class HtmlInventory(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids, self.references = set(), []
    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        for key in ("href", "src"):
            if values.get(key):
                self.references.append(values[key])

def validate_markdown():
    errors = []
    files = sorted(p for p in ROOT.rglob("*.md") if not any(x in {".git","node_modules","dist"} for x in p.parts))
    anchors = {p: markdown_anchors(p) for p in files}
    for source in files:
        content = source.read_text(encoding="utf-8")
        content = re.sub(r"`+[^`]*`+", "", content)
        definitions = {label.lower(): target for label, target in REF.findall(content)}
        for label, target in re.findall(r"\[([^\]]+)\]\[([^\]]*)\]", content):
            if (target or label).lower() not in definitions:
                errors.append(f"{source.relative_to(ROOT)}: undefined reference link [{label}]")
        for match in LINK.finditer(content):
            raw = match.group(1) or match.group(2)
            target = html.unescape(raw)
            if not target or target.startswith(("http://","https://","mailto:","tel:","data:")):
                continue
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc:
                continue
            path_part = unquote(parsed.path)
            dest = (source.parent / path_part).resolve() if path_part else source.resolve()
            try:
                dest.relative_to(ROOT)
            except ValueError:
                errors.append(f"{source.relative_to(ROOT)}: link escapes repository: {target}")
                continue
            if not dest.exists():
                errors.append(f"{source.relative_to(ROOT)}: missing local target: {target}")
            elif parsed.fragment and dest.suffix.lower() == ".md":
                if unquote(parsed.fragment).lower() not in anchors.get(dest, set()):
                    errors.append(f"{source.relative_to(ROOT)}: missing anchor: {target}")
    return errors

def validate_build(base_path):
    errors = []
    dist = ROOT / "apps/web/dist"
    index = dist / "index.html"
    if not index.is_file():
        return ["apps/web/dist/index.html: production build output is missing"]
    document = index.read_text(encoding="utf-8")
    inventory = HtmlInventory()
    inventory.feed(document)
    if not re.search(r'<html[^>]+lang=["\']en["\']', document):
        errors.append("built index.html: missing English document language")
    if "<title>SupplyLens" not in document:
        errors.append("built index.html: expected SupplyLens document title")
    for reference in inventory.references:
        parsed = urlsplit(html.unescape(reference))
        if parsed.scheme or parsed.netloc or reference.startswith(("data:","mailto:","#")):
            continue
        if not parsed.path.startswith(base_path):
            errors.append(f"asset does not use configured base path {base_path}: {reference}")
            continue
        relative = unquote(parsed.path[len(base_path):])
        target = (dist / relative).resolve()
        try:
            target.relative_to(dist.resolve())
        except ValueError:
            errors.append(f"asset escapes dist directory: {reference}")
            continue
        if not target.is_file():
            errors.append(f"built asset is missing: {reference}")
    if not (dist / "favicon.svg").is_file():
        errors.append("built favicon.svg is missing")
    return errors

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-path", default="/")
    args = parser.parse_args()
    base = args.base_path
    if not base.startswith("/") or not base.endswith("/") or base.startswith("//"):
        parser.error("--base-path must start and end with one slash")
    errors = validate_markdown() + validate_build(base)
    if errors:
        print("\n".join(f"::error::{error}" for error in errors))
        print(f"Site validation failed with {len(errors)} problem(s).")
        return 1
    print(f"Validated local Markdown links and production assets at base path {base}.")
    return 0

if __name__ == "__main__":
    sys.exit(main())
