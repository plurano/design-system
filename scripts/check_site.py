#!/usr/bin/env python3
"""Verify decided brand values and self-hosted output of the documentation site.

Brand checks use the standard library. Site checks also use tinycss2 and Pygments.
1. ``check_brand_values`` verifies ``docs/reference/brands.json`` against
   ``docs/brand/*.md``, ``docs/reference/index.md``, WCAG 2.2 contrast >= 4.5:1
   and ``docs/assets/fonts/*/vendor.json`` file hashes.
2. ``check_site_external_loads`` verifies that a built ``site/`` directory
   exists and loads no stylesheet, script, font, image or frame from an
   external host.
"""

from __future__ import annotations

import argparse
from collections.abc import Iterator
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
from typing import Any
import re
import sys
from urllib.parse import urlsplit

MAX_SITE_FILES = 10_000
MAX_BRAND_LINES = 2_000
MAX_SRCSET_ITEMS = 256
SRCSET_URL = re.compile(r"[^,\t\n\f\r ]+[^\t\n\f\r ]*")
MIN_CONTRAST_RATIO = 4.5
DEFAULT_CANONICAL_PREFIX = "https://plurano.github.io/design-system/"

HEX_RE = re.compile(r"^#[0-9A-F]{6}$")
LEDGER_SUFFIX_RE = re.compile(r"\s*\(ledger:[^)]+\)\s*$")
STATUS_RE = re.compile(r"^Status:\s*decided record as of (\d{4}-\d{2}-\d{2})\.$")
ROLE_RE = re.compile(r"^([A-Za-z]+)\s+is\s+the\s+(.+?)\s+of\s+the\s+fleet\.")
MARK_RE = re.compile(r"^Mark concept\s+(\S+):\s*(.+)$")
ACCENT_RE = re.compile(
    r"^Accent colour:\s*`(#[0-9A-Fa-f]{6})`\s*in light mode,\s*`(#[0-9A-Fa-f]{6})`\s*in dark mode\.$"
)
TYPE_RE = re.compile(r"^Type:\s*(.+?)\s+with\s+(?:a\s+)?(.+?)\.$")
ENTRY_RE = re.compile(r"^([A-Za-z][A-Za-z0-9-]*)(?:\s+\(working name\))?[,;]")

CSS_LOADING_FUNCTIONS = frozenset({"url", "src", "image", "image-set", "-webkit-image-set"})
META_REFRESH_URL_RE = re.compile(r"url\s*=\s*(['\"]?)([^'\";\s]+)\1", re.IGNORECASE)
# A string that starts with an address. A slash may be written `/`, `\/` or as an escaped backslash.
# A template string in backticks may run over several lines, the other two may not.
# Without a scheme it must start on the line of the quote: a `//` on a later line is a comment.
JS_ADDRESS_START = (
    r"(?:\s*(?=https?:)|[^\S\n]*)((?:https?:)?(?:\\?/|\\\\){2}(?=[^\s'\"`])"
)
JS_ADDRESS_RE = re.compile(JS_ADDRESS_START + r".*)", re.IGNORECASE | re.DOTALL)

TAG_URL_ATTRS: dict[str, tuple[str, ...]] = {
    "script": ("src", "href", "xlink:href"),
    "img": ("src",),
    "source": ("src",),
    "iframe": ("src",),
    "frame": ("src",),
    "embed": ("src",),
    "video": ("src", "poster"),
    "audio": ("src",),
    "track": ("src",),
    "input": ("src",),
    "object": ("data", "archive"),
    "applet": ("code", "codebase", "archive"),
    "image": ("href", "xlink:href"),
    "use": ("href", "xlink:href"),
    "feimage": ("href", "xlink:href"),
    "body": ("background",),
    "table": ("background",),
    "td": ("background",),
    "th": ("background",),
}
SRCSET_TAGS = frozenset({"img", "source"})
NON_LOADING_LINK_RELS = frozenset({"canonical", "prev", "next", "alternate", "author", "license"})
ALLOWED_JS_NAMESPACES = frozenset(
    {
        "http://www.w3.org/2000/svg",
        "http://www.w3.org/1999/xlink",
        "http://www.w3.org/1999/xhtml",
    }
)


def srgb_channel_to_linear(channel_byte: int) -> float:
    """Convert an 8-bit sRGB channel (0..255) to WCAG 2.2 linear light."""
    srgb = channel_byte / 255.0
    if srgb <= 0.04045:
        return srgb / 12.92
    return ((srgb + 0.055) / 1.055) ** 2.4


def relative_luminance(hex_colour: str) -> float:
    """Return WCAG 2.2 relative luminance for a ``#RRGGBB`` hex colour."""
    raw = hex_colour.lstrip("#")
    red = srgb_channel_to_linear(int(raw[0:2], 16))
    green = srgb_channel_to_linear(int(raw[2:4], 16))
    blue = srgb_channel_to_linear(int(raw[4:6], 16))
    return 0.2126 * red + 0.7152 * green + 0.0722 * blue


def contrast_ratio(hex_a: str, hex_b: str) -> float:
    """Compute WCAG 2.2 contrast ratio between two ``#RRGGBB`` colours."""
    lum_a = relative_luminance(hex_a)
    lum_b = relative_luminance(hex_b)
    lighter = max(lum_a, lum_b)
    darker = min(lum_a, lum_b)
    return (lighter + 0.05) / (darker + 0.05)


def strip_ledger_tag(line: str) -> str:
    """Remove a trailing ``(ledger: ...)`` reference from a brand bullet."""
    return LEDGER_SUFFIX_RE.sub("", line.strip()).strip()


def parse_brand_markdown(md_path: Path) -> dict[str, object]:
    """Extract structured sections and intro lines from ``docs/brand/*.md``."""
    lines = md_path.read_text(encoding="utf-8").splitlines()
    if len(lines) > MAX_BRAND_LINES:
        raise ValueError(f"{md_path}: exceeds {MAX_BRAND_LINES} line bound")
    sections: dict[str, list[str]] = {}
    intro: list[str] = []
    current: str | None = None
    for raw in lines[:MAX_BRAND_LINES]:
        stripped = raw.strip()
        if not stripped or stripped.startswith("# "):
            continue
        if stripped.startswith("## "):
            current = stripped[3:].strip()
            sections.setdefault(current, [])
        elif current is None:
            intro.append(stripped)
        elif stripped.startswith("- "):
            sections[current].append(strip_ledger_tag(stripped[2:]))
    return {"intro": intro, "sections": sections, "raw_text": "\n".join(lines)}


def extract_visual_direction(bullets: list[str]) -> dict[str, str]:
    """Parse mark, accent and typeface fields from ``## Visual direction``."""
    parsed: dict[str, str] = {}
    for item in bullets:
        mark_match = MARK_RE.match(item)
        accent_match = ACCENT_RE.match(item)
        type_match = TYPE_RE.match(item)
        if mark_match:
            parsed["mark_name"] = mark_match.group(1)
            parsed["mark_description"] = mark_match.group(2)
        elif accent_match:
            parsed["accent_light"] = accent_match.group(1).upper()
            parsed["accent_dark"] = accent_match.group(2).upper()
        elif type_match:
            parsed["type_primary"] = type_match.group(1)
            parsed["type_companion"] = type_match.group(2)
        elif "wordmarks" in item.lower():
            parsed["mark_status"] = item
    return parsed


def compare_single_brand(repo_root: Path, brand: dict[str, object]) -> list[str]:
    """Compare one brand object from ``brands.json`` against its Markdown source."""
    errors: list[str] = []
    label = str(brand.get("id", "<unknown>"))
    md_path = repo_root / str(brand.get("source", ""))
    if not md_path.is_file():
        return [f"{label}: missing source file {md_path}"]
    parsed = parse_brand_markdown(md_path)
    if "the private repository that holds this page" in str(parsed["raw_text"]):
        errors.append(f"{md_path}: still describes design-system as a private repository")
    errors.extend(_compare_brand_intro_and_text(label, brand, parsed))
    errors.extend(_compare_brand_visual_and_entries(label, brand, parsed))
    return errors


def _extract_intro_role_and_date(
    intro_lines: list[str], expected_name: str
) -> tuple[str | None, str | None]:
    """Extract the organisation role and decided date from brand intro lines."""
    role_found: str | None = None
    date_found: str | None = None
    for line in intro_lines:
        role_m = ROLE_RE.match(line)
        status_m = STATUS_RE.match(line)
        if role_m and role_m.group(1) == expected_name:
            role_found = role_m.group(2)
        if status_m:
            date_found = status_m.group(1)
    return role_found, date_found


def _compare_brand_intro_and_text(
    label: str, brand: dict[str, object], parsed: dict[str, object]
) -> list[str]:
    """Check status date, role, name origin, tagline and focus fields."""
    intro = list(parsed["intro"])  # type: ignore[arg-type]
    sections: dict[str, list[str]] = parsed["sections"]  # type: ignore[assignment]
    role_found, date_found = _extract_intro_role_and_date(intro, str(brand.get("name", "")))
    md_name = sections.get("Name", [None])[0] if "Name" in sections else None
    pairs = (
        ("role", brand.get("role"), role_found),
        ("decided_date", brand.get("decided_date"), date_found),
        ("name_origin", brand.get("name_origin"), md_name),
        ("tagline", brand.get("tagline"), sections.get("Tagline", [None])[0]),
        ("focus", brand.get("focus"), sections.get("Focus", [None])[0]),
    )
    return [
        f"{label}: {field} {actual!r} != {expected!r}"
        for field, actual, expected in pairs
        if actual != expected
    ]


def _compare_brand_visual_and_entries(
    label: str, brand: dict[str, object], parsed: dict[str, object]
) -> list[str]:
    """Check visual direction fields and listed library/product names."""
    errors: list[str] = []
    sections: dict[str, list[str]] = parsed["sections"]  # type: ignore[assignment]
    vis = extract_visual_direction(sections.get("Visual direction", []))
    accent: dict[str, str] = brand.get("accent", {})  # type: ignore[assignment]
    btype: dict[str, object] = brand.get("type", {})  # type: ignore[assignment]
    mark: dict[str, str] = brand.get("mark", {})  # type: ignore[assignment]
    checks = (
        ("accent.light", accent.get("light"), vis.get("accent_light")),
        ("accent.dark", accent.get("dark"), vis.get("accent_dark")),
        ("type.primary", btype.get("primary"), vis.get("type_primary")),
        ("type.companion", btype.get("companion"), vis.get("type_companion")),
        ("mark.name", mark.get("name"), vis.get("mark_name")),
        ("mark.description", mark.get("description"), vis.get("mark_description")),
        ("mark.status", mark.get("status"), vis.get("mark_status")),
    )
    for field_name, actual, expected in checks:
        if actual != expected:
            errors.append(f"{label}: {field_name} {actual!r} != {expected!r}")
    heading = str(brand.get("entries_heading", ""))
    md_entries = [
        m.group(1)
        for item in sections.get(heading, [])
        for m in (ENTRY_RE.match(item),)
        if m is not None
    ]
    if md_entries != brand.get("entries"):
        errors.append(f"{label}: entries {brand.get('entries')!r} != {md_entries!r}")
    return errors


def _check_surface_palette(mode: str, palette: dict[str, str]) -> list[str]:
    """Verify both text colours on every preview background in this mode."""
    errors = [
        f"preview_surfaces.{mode}.{key}: invalid hex {palette.get(key, '')!r}"
        for key in ("page", "surface", "card", "ink", "muted", "on_accent")
        if not HEX_RE.match(palette.get(key, ""))
    ]
    if errors:
        return errors
    for text in ("ink", "muted"):
        for background in ("page", "surface", "card"):
            if contrast_ratio(palette[text], palette[background]) < MIN_CONTRAST_RATIO:
                errors.append(f"preview_surfaces.{mode}: {text} vs {background} below {MIN_CONTRAST_RATIO}")
    return errors


def _check_brand_mode_contrast(
    label: str, mode: str, hex_val: str, palette: dict[str, str]
) -> list[str]:
    """Verify one brand accent hex against all preview targets in ``mode``."""
    if not HEX_RE.match(hex_val):
        return [f"{label}: invalid {mode} hex {hex_val!r}"]
    errors: list[str] = []
    for target_key in ("page", "surface", "card", "on_accent"):
        ratio = contrast_ratio(hex_val, palette[target_key])
        if ratio < MIN_CONTRAST_RATIO:
            errors.append(
                f"{label} {mode} ({hex_val}) vs {target_key} ({palette[target_key]}): "
                f"contrast {ratio:.2f} < {MIN_CONTRAST_RATIO}"
            )
    return errors


def check_brand_contrasts(data: dict[str, object]) -> list[str]:
    """Verify hex syntax and WCAG 2.2 >= 4.5:1 contrast on preview surfaces."""
    surfaces: dict[str, dict[str, str]] = data.get("preview_surfaces", {})  # type: ignore[assignment]
    brands: list[dict[str, object]] = data.get("brands", [])  # type: ignore[assignment]
    errors: list[str] = []
    for mode in ("light", "dark"):
        errors.extend(_check_surface_palette(mode, surfaces.get(mode, {})))
    if errors:
        return errors
    for brand in brands:
        label = str(brand.get("id", "<unknown>"))
        accent: dict[str, str] = brand.get("accent", {})  # type: ignore[assignment]
        for mode in ("light", "dark"):
            errors.extend(
                _check_brand_mode_contrast(label, mode, str(accent.get(mode, "")), surfaces[mode])
            )
    return errors


def _check_summary_row(text: str, brand: dict[str, object]) -> list[str]:
    """Compare one brand's row of the summary table, column by column."""
    name = str(brand["name"])
    accent: dict[str, str] = brand["accent"]  # type: ignore[assignment]
    btype: dict[str, str] = brand["type"]  # type: ignore[assignment]
    mark: dict[str, str] = brand["mark"]  # type: ignore[assignment]
    rows = [
        [cell.strip() for cell in line.strip().strip("|").split("|")]
        for line in text.splitlines()
        if line.startswith(f"| [{name}](")
    ]
    summary = [row for row in rows if len(row) == 9]
    if len(summary) != 1:
        return [f"docs/reference/index.md: expected one summary row for {name}, found {len(summary)}"]
    row = summary[0]
    companion = f"`{btype.get('companion', '')}`"
    if btype.get("site_mono"):
        companion += f" (`{btype['site_mono']}` on this site)"
    expected = {
        "role": (row[1], str(brand.get("role", ""))),
        "tagline": (row[2], str(brand.get("tagline", ""))),
        "focus": (row[3], str(brand.get("focus", ""))),
        "light accent": (row[4], f"`{accent.get('light', '')}`"),
        "dark accent": (row[5], f"`{accent.get('dark', '')}`"),
        "primary type": (row[6], f"`{btype.get('primary', '')}`"),
        "companion type": (row[7], companion),
        "mark": (row[8].split(" ")[0], f"`{mark.get('name', '')}`"),
    }
    return [
        f"docs/reference/index.md: {name} {column}: {found!r} != {want!r}"
        for column, (found, want) in expected.items()
        if found != want
    ]


def check_reference_page_and_fonts(repo_root: Path, brands: list[dict[str, object]]) -> list[str]:
    """Verify ``docs/reference/index.md`` values and vendored font SHA-256 hashes."""
    errors: list[str] = []
    ref_md = repo_root / "docs" / "reference" / "index.md"
    if ref_md.is_file():
        text = ref_md.read_text(encoding="utf-8")
        for brand in brands:
            errors.extend(_check_summary_row(text, brand))
    fonts_dir = repo_root / "docs" / "assets" / "fonts"
    if fonts_dir.is_dir():
        for vendor_file in sorted(fonts_dir.glob("*/vendor.json"))[:32]:
            errors.extend(_verify_vendor_manifest(vendor_file))
    return errors


def _verify_vendor_manifest(vendor_file: Path) -> list[str]:
    """Verify required fields and SHA-256 digests in one ``vendor.json``."""
    errors: list[str] = []
    manifest = json.loads(vendor_file.read_text(encoding="utf-8"))
    for req in ("name", "version", "source_url", "files"):
        if not manifest.get(req):
            errors.append(f"{vendor_file}: missing field {req!r}")
    if not (vendor_file.parent / "LICENSE").is_file():
        errors.append(f"{vendor_file.parent}: missing OFL LICENSE file")
    for entry in list(manifest.get("files", []))[:16]:
        target = vendor_file.parent / str(entry.get("file", ""))
        if not target.is_file():
            errors.append(f"{vendor_file}: missing vendored file {target.name}")
            continue
        digest = hashlib.sha256(target.read_bytes()).hexdigest()
        if digest != entry.get("sha256"):
            errors.append(f"{target}: sha256 {digest} != {entry.get('sha256')}")
    return errors


def check_brand_values(repo_root: Path) -> list[str]:
    """Validate ``docs/reference/brands.json`` against ``docs/brand/*.md``."""
    data_path = repo_root / "docs" / "reference" / "brands.json"
    if not data_path.is_file():
        return [f"missing brand data file: {data_path}"]
    try:
        data = json.loads(data_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return [f"{data_path}: invalid JSON: {exc}"]
    brands = data.get("brands")
    if not isinstance(brands, list) or [b.get("id") for b in brands] != [
        "plurano",
        "tekmora",
        "vidiko",
    ]:
        return [f"{data_path}: brands must list plurano, tekmora and vidiko in order"]
    errors: list[str] = []
    for brand in brands:
        errors.extend(compare_single_brand(repo_root, brand))
    errors.extend(check_brand_contrasts(data))
    errors.extend(check_reference_page_and_fonts(repo_root, brands))
    return errors


def is_external_url(raw_url: str) -> bool:
    """Return True if ``raw_url`` points to a remote host or protocol-relative URL."""
    candidate = raw_url.strip().strip("'\"")
    if not candidate.lower().startswith("data:"):
        candidate = candidate.replace("\\", "/")  # browsers read a backslash as a slash
    if not candidate or candidate.startswith(("#", "data:", "blob:", "mailto:", "tel:")):
        return False
    if candidate.startswith("//"):
        return True
    parsed = urlsplit(candidate)
    if parsed.scheme.lower() in {"http", "https", "ftp", "ws", "wss"}:
        return True
    return bool(parsed.scheme and parsed.netloc)


def ends_at_rule(token: Any) -> bool:
    """A block terminates an at-rule even when a semicolon is missing."""
    return token.type == "{} block" or (token.type == "literal" and token.value == ";")


def css_addresses(css_text: str) -> Iterator[tuple[str, str]]:
    """Yield each address CSS loads, with the function or rule that loads it.

    tinycss2 reads the text by the rules of CSS Syntax Level 3, as a browser does. That covers
    escapes, comments and text that ends early.
    """
    # Imported here, so that ``--check-values`` runs with the standard library alone.
    import tinycss2

    open_lists = [(iter(tinycss2.parse_component_value_list(css_text, skip_comments=True)), "")]
    while open_lists:
        nodes, loader = open_lists.pop()
        for node in nodes:
            if node.type == "at-keyword" and node.lower_value in {"supports", "container", "media"}:
                # Only the declarations in the rule body can load resources.
                for part in nodes:
                    if part.type == "{} block":
                        open_lists += [(nodes, loader), (iter(part.content), "")]
                        break
                    if part.type == "literal" and part.value == ";":
                        open_lists.append((nodes, loader))
                        break
                break
            if node.type == "at-keyword" and node.lower_value == "import":
                # Only the first value supplies a URL. Everything after it is
                # a layer name or condition until the end of the at-rule.
                target = next((part for part in nodes if part.type != "whitespace"), None)
                if target is None or ends_at_rule(target):
                    continue
                if target.type in {"string", "url"}:
                    yield "@import", target.value
                elif target.type == "function" and target.lower_name == "url":
                    for arg in target.arguments:
                        if arg.type == "string":
                            yield "@import", arg.value
                for part in nodes:
                    if ends_at_rule(part):
                        break
            elif node.type == "url" or (node.type == "string" and loader):
                yield loader or "url", node.value
            elif node.type == "function":
                inner = node.lower_name if node.lower_name in CSS_LOADING_FUNCTIONS else loader
                open_lists += [(nodes, loader), (iter(node.arguments), inner)]
                break
            elif node.type in {"() block", "[] block", "{} block"}:
                open_lists += [(nodes, loader), (iter(node.content), "")]
                break


def scan_css_text(css_text: str, source_label: str) -> list[str]:
    """Find external addresses in ``@import``, ``url(...)`` and ``image-set(...)``."""
    return [
        f"{source_label}: external CSS {loader} {target!r}"
        for loader, target in css_addresses(css_text)
        if is_external_url(target)
    ]


def scan_js_text(js_text: str, source_label: str) -> list[str]:
    """Scan only literal strings and the leading text of each template."""
    from pygments.lexers.javascript import JavascriptLexer
    from pygments.token import String

    found: dict[str, None] = {}
    in_template = False
    start: int | None = None
    for offset, kind, value in JavascriptLexer().get_tokens_unprocessed(js_text):
        if kind in (String.Single, String.Double):
            literal = value[1:-1]
        elif kind is String.Interpol and value == "}":
            # Resume the template after an expression. Its suffix is not a new URL.
            in_template = True
            continue
        elif kind is String.Backtick and value == "`" and not in_template:
            in_template = True
            start = offset + 1
            continue
        elif kind is String.Interpol or (kind is String.Backtick and value == "`"):
            in_template = False
            if start is None:
                continue
            literal = js_text[start:offset]
            start = None
        else:
            continue
        if match := JS_ADDRESS_RE.match(literal):
            found[match.group(1).replace(r"\/", "/")] = None
    return [
        f"{source_label}: external URL in script {url!r}"
        for url in found
        if url not in ALLOWED_JS_NAMESPACES
    ]


def descriptor_separator(srcset: str, offset: int) -> int:
    """Find a separator outside parentheses in an HTML image descriptor."""
    in_parens = False
    for pos in range(offset, len(srcset)):
        char = srcset[pos]
        if char == "(":
            in_parens = True
        elif char == ")":
            in_parens = False
        elif char == "," and not in_parens:
            return pos
    return -1


class _ExternalLoadHTMLParser(HTMLParser):
    """HTML/SVG parser collecting external resource-loading attributes and blocks."""

    def __init__(self, source_label: str, canonical_prefix: str, *, embedded: bool = False) -> None:
        """Start with no errors; ``embedded`` marks a page that is itself held in ``srcdoc``."""
        super().__init__(convert_charrefs=True)
        self.source_label = source_label
        self.canonical_prefix = canonical_prefix
        self.embedded = embedded
        self.errors: list[str] = []
        self._active_block: str | None = None
        self._script_is_data = False
        self._buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Inspect start-tag attributes for external resource loads."""
        lower = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}
        self._check_tag_attrs(lower, attr_map)
        if "style" in attr_map:
            self.errors.extend(scan_css_text(attr_map["style"], f"{self.source_label} [style]"))
        if lower == "style":
            self._active_block = "style"
            self._buffer = []
        elif lower == "script":
            stype = attr_map.get("type", "").strip().lower()
            self._script_is_data = stype in {"application/json", "application/ld+json"}
            self._active_block = "script"
            self._buffer = []

    def _check_tag_attrs(self, tag: str, attr_map: dict[str, str]) -> None:
        """Check URL-bearing attributes and CDN-triggering classes on an element."""
        for attr_name in TAG_URL_ATTRS.get(tag, ()):
            val = attr_map.get(attr_name, "")
            if val and is_external_url(val):
                self.errors.append(f"{self.source_label}: external <{tag} {attr_name}={val!r}>")
        if "mermaid" in attr_map.get("class", "").split():
            self.errors.append(f"{self.source_label}: unbundled mermaid fence triggers unpkg CDN")
        if attr_map.get("data-md-component") == "source" and is_external_url(
            attr_map.get("href", "")
        ):
            self.errors.append(f"{self.source_label}: repository widget calls the forge API")
        self._check_srcset_and_special(tag, attr_map)

    def _check_srcset_and_special(self, tag: str, attr_map: dict[str, str]) -> None:
        """Inspect ``srcset``, ``<link>`` and ``<meta http-equiv='refresh'>`` tags."""
        if tag in SRCSET_TAGS and "srcset" in attr_map:
            self._check_srcset_value(tag, attr_map["srcset"])
        elif tag == "link":
            self._check_link_tag(attr_map)
            self._check_srcset_value(tag, attr_map.get("imagesrcset", ""))
        elif tag == "iframe" and attr_map.get("srcdoc"):
            self._check_srcdoc(attr_map["srcdoc"])
        elif tag == "meta" and attr_map.get("http-equiv", "").lower() == "refresh":
            m = META_REFRESH_URL_RE.search(attr_map.get("content", ""))
            if m and is_external_url(m.group(2)):
                self.errors.append(f"{self.source_label}: external meta refresh {m.group(2)!r}")

    def _check_srcset_value(self, tag: str, srcset: str) -> None:
        """Verify every image candidate URL in a ``srcset`` attribute is local."""
        # URLs end at ASCII whitespace. Commas within a URL are data, trailing
        # commas end a descriptorless candidate. Descriptors end at a comma.
        offset = 0
        for index in range(MAX_SRCSET_ITEMS + 1):
            token = SRCSET_URL.search(srcset, offset)
            if token is None:
                return
            if index == MAX_SRCSET_ITEMS:
                self.errors.append(f"{self.source_label}: <{tag}> srcset exceeds {MAX_SRCSET_ITEMS}")
                return
            candidate = token.group().rstrip(",")
            if is_external_url(candidate):
                self.errors.append(f"{self.source_label}: external <{tag} srcset={candidate!r}>")
            offset = token.end()
            if not token.group().endswith(","):
                separator = descriptor_separator(srcset, offset)
                if separator < 0:
                    return
                offset = separator + 1

    def _check_srcdoc(self, srcdoc: str) -> None:
        """Scan the page held in ``<iframe srcdoc>``; a second ``srcdoc`` inside it is refused."""
        label = f"{self.source_label} <iframe srcdoc>"
        if self.embedded:
            self.errors.append(f"{label}: nested srcdoc is not checked")
            return
        inner = _ExternalLoadHTMLParser(label, self.canonical_prefix, embedded=True)
        inner.feed(srcdoc)
        inner.close()
        self.errors.extend(inner.errors)

    def _check_link_tag(self, attr_map: dict[str, str]) -> None:
        """Reject external ``<link>`` loads while permitting own canonical URLs."""
        href = attr_map.get("href", "").strip()
        if not href or not is_external_url(href):
            return
        rels = frozenset(attr_map.get("rel", "").lower().split())
        if rels and rels.issubset(NON_LOADING_LINK_RELS) and href.startswith(self.canonical_prefix):
            return
        self.errors.append(
            f"{self.source_label}: external <link rel={attr_map.get('rel', '')!r} href={href!r}>"
        )

    def handle_data(self, data: str) -> None:
        """Buffer inline ``<style>`` and ``<script>`` contents."""
        if self._active_block is not None:
            self._buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        """Scan buffered inline ``<style>`` and ``<script>`` blocks on close."""
        lower = tag.lower()
        if lower == "style" and self._active_block == "style":
            self.errors.extend(scan_css_text("".join(self._buffer), f"{self.source_label} <style>"))
            self._active_block = None
        elif lower == "script" and self._active_block == "script":
            if not self._script_is_data:
                self.errors.extend(
                    scan_js_text("".join(self._buffer), f"{self.source_label} <script>")
                )
            self._active_block = None


def collect_site_files(site_dir: Path) -> tuple[list[Path], list[str]]:
    """Iteratively collect files under ``site_dir`` with an explicit upper bound."""
    if not site_dir.is_dir():
        return [], [f"site directory does not exist: {site_dir}"]
    files: list[Path] = []
    queue: list[Path] = [site_dir]
    for _ in range(MAX_SITE_FILES):
        if not queue:
            break
        current = queue.pop(0)
        for child in sorted(current.iterdir()):
            if child.is_dir():
                queue.append(child)
            elif child.is_file():
                files.append(child)
                if len(files) >= MAX_SITE_FILES:
                    return files, [f"{site_dir}: exceeds {MAX_SITE_FILES} files bound"]
    if queue:
        return files, [f"{site_dir}: directory traversal exceeded {MAX_SITE_FILES} entries"]
    return files, []


def check_site_external_loads(
    site_dir: Path, canonical_prefix: str = DEFAULT_CANONICAL_PREFIX
) -> list[str]:
    """Verify ``site_dir`` contains built HTML and zero external host loads."""
    files, errors = collect_site_files(site_dir)
    if errors:
        return errors
    html_count = 0
    for path in files:
        rel = str(path.relative_to(site_dir))
        suffix = path.suffix.lower()
        if suffix in {".html", ".htm", ".svg"}:
            if suffix in {".html", ".htm"}:
                html_count += 1
            parser = _ExternalLoadHTMLParser(rel, canonical_prefix)
            parser.feed(path.read_text(encoding="utf-8"))
            parser.close()
            errors.extend(parser.errors)
        elif suffix == ".css":
            errors.extend(scan_css_text(path.read_text(encoding="utf-8"), rel))
        elif suffix in {".js", ".mjs"} and not rel.startswith("assets/javascripts/"):
            errors.extend(scan_js_text(path.read_text(encoding="utf-8"), rel))
    if html_count == 0:
        errors.append(f"{site_dir}: contains zero built HTML pages")
    return errors


def build_arg_parser() -> argparse.ArgumentParser:
    """Create the command-line parser for ``check_site.py``."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root containing docs/ (default: parent of scripts/).",
    )
    parser.add_argument(
        "--check-values",
        action="store_true",
        help="Verify docs/reference/brands.json against docs/brand/*.md and contrast rules.",
    )
    parser.add_argument(
        "--check-site",
        type=Path,
        default=None,
        metavar="SITE_DIR",
        help="Verify built MkDocs site directory contains no external host loads.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Run requested site checks and return 0 on pass, 1 on violations."""
    args = build_arg_parser().parse_args(argv)
    run_values = args.check_values or args.check_site is None
    errors: list[str] = []
    if run_values:
        errors.extend(check_brand_values(args.repo_root))
    if args.check_site is not None:
        errors.extend(check_site_external_loads(args.check_site))
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    print("OK: site checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
