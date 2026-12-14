#!/usr/bin/env python3
"""Render a one-page or tabbed HTML document, in the brand given by its JSON content."""

import argparse
import base64
from functools import lru_cache
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from string import Template, punctuation
import unicodedata
from urllib.parse import quote, urlsplit
import xml.etree.ElementTree as ET


SKILL = Path(__file__).resolve().parents[1]
ASSETS = SKILL / "assets"
SLUG = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")
INVALID_TEXT = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff]")
INVALID_URL = re.compile(r'[\\\x00-\x20\x7f<>"{}|^`]|%(?![\da-fA-F]{2})')
LABELS = {
    "fr": {"one-page": "Page de synthèse", "tabs": "Synthèse par onglets", "nav": "Chapitres", "figure": "Schéma\u00a0: "},
    "en": {"one-page": "Overview", "tabs": "Tabbed overview", "nav": "Sections", "figure": "Diagram: "},
}

# Brand tokens are the ones of the slides chassis, so one brand kit serves both skills.
# Each value is checked against a narrow CSS grammar: nothing else reaches the <style> element.
BRAND_COLORS = ("bg", "surface", "ink", "ink-soft", "accent", "accent-ink", "line")
SYSTEM_FONTS = 'ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif'
GENERIC_FONTS = frozenset({"serif", "sans-serif", "monospace", "cursive", "fantasy", "system-ui", "ui-serif",
                           "ui-sans-serif", "ui-monospace", "ui-rounded"})
COLOR = re.compile(r"#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})|[a-zA-Z]{3,20}"
                   r"|(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch)\([0-9a-z.,%/ +-]{1,80}\)", re.ASCII)
_FAMILY = r"""(?:"[A-Za-z0-9 ._-]{1,60}"|'[A-Za-z0-9 ._-]{1,60}'|-?[A-Za-z][A-Za-z0-9_-]*(?: [A-Za-z0-9_-]+)*)"""
FONT_STACK = re.compile(rf"{_FAMILY}(?:\s*,\s*{_FAMILY}){{0,15}}", re.ASCII)
RADIUS = re.compile(r"0|(?:\d{1,3}(?:\.\d{1,3})?|\.\d{1,3})(?:px|rem|em)", re.ASCII)
# Web fonts are font files only: the page builds their @font-face rules, so no third-party CSS reaches it.
FONT_FAMILY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 ._-]{0,59}", re.ASCII)
FONT_WEIGHT = re.compile(r"normal|bold|[1-9]00(?: [1-9]00)?", re.ASCII)
FONT_FORMATS = {".woff2": "woff2", ".woff": "woff"}
FONT_FACES_MAX = 16
# The page's own markup fills the frame's ${head} and ${body}: a team frame never receives JSON text.
TEMPLATE = ASSETS / "template.html"
FRAME_SLOTS = ("lang", "head", "body")
# Elements whose content the browser does not read as the frame's own markup.
FRAME_OPAQUE = frozenset({"style", "script", "title", "textarea", "noscript", "template", "iframe", "xmp",
                          "noembed", "noframes", "plaintext", "svg", "math"})
FRAME_FOREIGN = frozenset({"svg", "math"})
FRAME_RESERVED_IDS = ("onepage-", "section-", "heading-", "tab-", "figure-")
FRAME_URL_ATTRIBUTES = frozenset({"src", "href", "xlink:href", "poster", "action", "formaction", "background"})
FRAME_SRCSET_ATTRIBUTES = frozenset({"srcset", "imagesrcset"})
FRAME_CSS_ATTRIBUTES = frozenset({"style", "fill", "stroke", "filter", "mask", "clip-path", "cursor",
                                  "marker-start", "marker-mid", "marker-end"})
FRAME_URL_ALLOWED = re.compile(r"\s*(?:$|https:|data:|#|mailto:|tel:)", re.I)
HTML_SPACE = " \t\n\f\r"
_CSS_STRING = r""""((?:[^"\\]|\\.)*)"|'((?:[^'\\]|\\.)*)'"""
CSS_COMMENT = re.compile(r"/\*.*?(?:\*/|\Z)", re.S)
CSS_URL = re.compile(rf"url\(\s*(?:{_CSS_STRING}|([^)]*?))\s*\)|@import\s+(?:{_CSS_STRING})", re.I | re.S)
CSS_STRING = re.compile(_CSS_STRING, re.S)
CSS_IMAGE_SET = re.compile(r"(?:-webkit-)?image-set\(", re.I)
CSS_TYPE = re.compile(r"type\([^)]*\)", re.I)
LOGO_TYPES = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
              ".webp": "image/webp"}
LOGO_MAX_BYTES = 512 * 1024

# Figure blocks inline an SVG drawn with the classes of figure.css: an allowlist of shapes,
# text and geometry. No CSS, script, link, image or external reference reaches the page.
FIGURE_CSS = ASSETS / "figure.css"
SVG_NS = "http://www.w3.org/2000/svg"
SVG_MAX_BYTES = 512 * 1024
SVG_MAX_ELEMENTS = 5000
SVG_MAX_DEPTH = 64
SVG_TEXT_ELEMENTS = frozenset({"text", "tspan", "title", "desc"})
SVG_ELEMENTS = SVG_TEXT_ELEMENTS | {"svg", "g", "defs", "marker", "path", "line", "polyline", "polygon", "rect",
                                    "circle", "ellipse"}
_NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?"
_SEPARATOR = r"(?:\s*,\s*|\s+)"
_NUMBERS = rf"\s*{_NUMBER}(?:{_SEPARATOR}{_NUMBER})*\s*"
_LENGTH = rf"{_NUMBER}(?:px|em|%)?"
_ID = r"[A-Za-z][A-Za-z0-9_-]{0,63}"
SVG_VALUES = {kind: re.compile(pattern, re.ASCII) for kind, pattern in {
    "lengths": rf"\s*{_LENGTH}(?:{_SEPARATOR}{_LENGTH})*\s*",
    "numbers": _NUMBERS,
    "path": r"[-+.,0-9eEMmLlHhVvCcSsQqTtAaZz\s]*",
    "transform": rf"\s*(?:(?:matrix|translate|scale|rotate|skewX|skewY)\s*\({_NUMBERS}\)[\s,]*)*",
    "id": _ID,
    "class": r"\s*[a-z][a-z0-9-]*(?:\s+[a-z][a-z0-9-]*)*\s*",
    "paint": r"none|currentColor",
    "marker": rf"none|url\(#{_ID}\)",
    "anchor": r"start|middle|end",
    "baseline": r"auto|middle|central|hanging|alphabetic",
    "weight": r"normal|bold|[1-9]00",
    "cap": r"butt|round|square",
    "join": r"miter|round|bevel",
    "orient": rf"auto|auto-start-reverse|{_NUMBER}",
    "units": r"strokeWidth|userSpaceOnUse",
    "aspect": r"none|x(?:Min|Mid|Max)Y(?:Min|Mid|Max)(?: (?:meet|slice))?",
}.items()}
SVG_ATTRIBUTES = {
    **dict.fromkeys(("x", "y", "dx", "dy", "x1", "y1", "x2", "y2", "cx", "cy", "r", "rx", "ry", "width", "height",
                     "refX", "refY", "markerWidth", "markerHeight", "pathLength", "stroke-width", "font-size",
                     "letter-spacing", "opacity", "fill-opacity", "stroke-opacity"), "lengths"),
    **dict.fromkeys(("viewBox", "points", "stroke-dasharray"), "numbers"),
    **dict.fromkeys(("marker-start", "marker-mid", "marker-end"), "marker"),
    "d": "path", "transform": "transform", "id": "id", "class": "class", "fill": "paint", "stroke": "paint",
    "text-anchor": "anchor", "dominant-baseline": "baseline", "font-weight": "weight", "stroke-linecap": "cap",
    "stroke-linejoin": "join", "orient": "orient", "markerUnits": "units", "preserveAspectRatio": "aspect",
}


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def fields(value, path, required, optional=()):
    if not isinstance(value, dict):
        raise ValueError(f"{path}: expected an object")
    for key in required:
        if key not in value:
            raise ValueError(f"{path}.{key}: required field is missing")
    for key in value:
        if key not in required and key not in optional:
            raise ValueError(f"{path}: unknown field {key!r}")


def text(value, path):
    if not isinstance(value, str) or not value.strip() or INVALID_TEXT.search(value):
        raise ValueError(f"{path}: expected non-empty plain text")
    return value


def array(value, path, *, nonempty=False):
    if not isinstance(value, list) or (nonempty and not value):
        raise ValueError(f"{path}: expected {'a non-empty' if nonempty else 'an'} array")
    return value


def https_url(value, path):
    value = text(value, path)
    try:
        parts = urlsplit(value)
        parts.port  # urlsplit validates a port only when it is accessed.
        valid = (parts.scheme == "https" and parts.hostname and parts.username is None
                 and not INVALID_URL.search(value))
    except ValueError:
        valid = False
    if not valid:
        raise ValueError(f"{path}: expected an absolute HTTPS URL without user info")
    return value


def srcset_urls(value):
    """URLs of a srcset, split as the HTML standard does: a URL may contain commas."""
    urls, i, n = [], 0, len(value)
    while True:
        while i < n and (value[i] in HTML_SPACE or value[i] == ","):
            i += 1
        if i == n:
            return urls
        start = i
        while i < n and value[i] not in HTML_SPACE:
            i += 1
        url = value[start:i]
        if url.endswith(","):
            urls.append(url.rstrip(","))
            continue
        urls.append(url)
        in_parens = False
        while i < n:
            char = value[i]
            i += 1
            if char == "(":
                in_parens = True
            elif char == ")":
                in_parens = False
            elif char == "," and not in_parens:
                break


def css_urls(css):
    css = CSS_COMMENT.sub(" ", css)
    for match in CSS_URL.finditer(css):
        yield next(group for group in match.groups() if group is not None)
    for match in CSS_IMAGE_SET.finditer(css):
        depth, end = 1, match.end()
        while end < len(css) and depth:
            depth += {"(": 1, ")": -1}.get(css[end], 0)
            end += 1
        for string in CSS_STRING.finditer(CSS_TYPE.sub(" ", css[match.end():end])):
            yield next(group for group in string.groups() if group is not None)


class FrameCheck(HTMLParser):
    """Read a team frame as a browser does: where its text sits, and which ids and URLs it uses."""

    def __init__(self, source):
        super().__init__(convert_charrefs=False)  # Keep each text chunk verbatim, at its source offset.
        self.lines = [0] + [index + 1 for index, char in enumerate(source) if char == "\n"]
        self.section = None
        self.opaque = []
        self.style = None
        self.spans = []
        self.problem = None
        self.feed(source)
        self.close()
        if self.style is not None:
            self.check_css("".join(self.style))

    def report(self, message):
        if self.problem is None:
            self.problem = message

    def check_url(self, url):
        if not FRAME_URL_ALLOWED.match(url):
            self.report(f"{url[:80]!r}: use an absolute HTTPS URL or a data: URI, so the page renders from any folder")

    def check_css(self, css):
        for url in css_urls(css):
            self.check_url(url)

    def check_attributes(self, tag, attrs):
        if tag == "base":
            self.report("a <base> element would break the page's links")
        for name, value in attrs:
            if value is None:
                continue
            if name == "id" and value.startswith(FRAME_RESERVED_IDS):
                self.report("ids starting with onepage-, section-, heading-, tab- or figure- are reserved for the page")
            elif name in FRAME_URL_ATTRIBUTES or (name == "data" and tag == "object"):
                self.check_url(value)
            elif name in FRAME_SRCSET_ATTRIBUTES:
                for url in srcset_urls(value):
                    self.check_url(url)
            elif name in FRAME_CSS_ATTRIBUTES:
                self.check_css(value)

    def handle_starttag(self, tag, attrs):
        self.check_attributes(tag, attrs)
        if tag in FRAME_OPAQUE:
            self.opaque.append(tag)
            if tag == "style":
                self.style = []
        elif tag in ("head", "body") and not self.opaque:
            self.section = tag

    def handle_startendtag(self, tag, attrs):
        # A browser ignores "/>" on an HTML element; only svg and math content closes that way.
        if tag in FRAME_FOREIGN or FRAME_FOREIGN.intersection(self.opaque):
            self.check_attributes(tag, attrs)
        else:
            self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in self.opaque:
            del self.opaque[len(self.opaque) - 1 - self.opaque[::-1].index(tag):]
            if tag == "style" and self.style is not None:
                self.check_css("".join(self.style))
                self.style = None
        elif tag == self.section and not self.opaque:
            self.section = None

    def handle_data(self, data):
        if self.opaque:
            if self.opaque[-1] == "style" and self.style is not None:
                self.style.append(data)
        elif self.section and not data.startswith("<"):
            # Older Python versions hand an unfinished tag back as text; a browser swallows it instead.
            line, column = self.getpos()
            start = self.lines[line - 1] + column
            self.spans.append((start, start + len(data), self.section))


def frame_problem(source):
    """Describe why a team frame cannot hold the page, or return None."""
    slots = [(match.group("named") or match.group("braced"), match.start(), match.end())
             for match in Template.pattern.finditer(source) if match.group("named") or match.group("braced")]
    names = [name for name, _, _ in slots]
    for name in names:
        if name not in FRAME_SLOTS:
            return f"unknown placeholder ${{{name}}}; a frame holds only ${{lang}}, ${{head}} and ${{body}}"
    for name in FRAME_SLOTS:
        if names.count(name) != 1:
            return f"expected ${{{name}}} exactly once"
    frame = FrameCheck(source)
    for name, start, end in slots:
        if name != "lang" and not any(first <= start and end <= last and section == name
                                      for first, last, section in frame.spans):
            return (f"${{{name}}} must sit as text inside <{name}>, outside any tag, style, script, comment "
                    f"or embedded element")
    return frame.problem


def font_faces(value, path):
    faces = array(value, path)
    if len(faces) > FONT_FACES_MAX:
        raise ValueError(f"{path}: at most {FONT_FACES_MAX} font files")
    rules = []
    for index, face in enumerate(faces):
        face_path = f"{path}[{index}]"
        fields(face, face_path, ("family", "url"), ("weight", "style"))
        family = text(face["family"], f"{face_path}.family").strip()
        if not FONT_FAMILY.fullmatch(family):
            raise ValueError(f"{face_path}.family: expected a font name such as Source Sans 3")
        url = https_url(face["url"], f"{face_path}.url")
        file = urlsplit(url).path.lower()
        font_format = next((name for suffix, name in FONT_FORMATS.items() if file.endswith(suffix)), None)
        if font_format is None:
            raise ValueError(f"{face_path}.url: expected the URL of a .woff2 or .woff font file")
        weight = text(face.get("weight", "normal"), f"{face_path}.weight").strip()
        if not FONT_WEIGHT.fullmatch(weight):
            raise ValueError(f"{face_path}.weight: expected normal, bold, a weight such as 400 "
                             f"or a range such as 100 900")
        style = text(face.get("style", "normal"), f"{face_path}.style").strip()
        if style not in ("normal", "italic"):
            raise ValueError(f"{face_path}.style: expected normal or italic")
        rules.append(f'@font-face {{ font-family: "{family}"; src: url("{url}") format("{font_format}"); '
                     f"font-weight: {weight}; font-style: {style}; font-display: swap; }}")
    return rules


def markdown_line(value, *, start=True):
    # Collapse only the whitespace the browser collapses; U+00A0 and U+202F stay.
    value = re.sub(r"[ \t\r\n]+", " ", value)
    if start:
        value = value.lstrip(" ")
    # Escape CommonMark block and inline syntax: https://spec.commonmark.org/0.31.2/
    value = re.sub(r"([\\`*_\[\]<>&~|#])", r"\\\1", value)
    if start:
        value = re.sub(r"^([-+=])", r"\\\1", value)
        value = re.sub(r"^([0-9]{1,9})([.)])", r"\1\\\2", value)
    return value


def delimiter_space(char):
    return not char or char in "\t\n\f\r" or unicodedata.category(char) == "Zs"


def delimiter_punctuation(char):
    return bool(char) and (char in punctuation or unicodedata.category(char)[0] in "PS")


def local_file(value, path, base, suffixes, max_bytes):
    value = text(value, path)
    parts = value.split("/")
    if "\\" in value or not value.lower().endswith(suffixes) or any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"{path}: expected a relative {' or '.join(suffixes)} path inside the JSON folder")
    source = base.joinpath(*parts)
    if not source.is_file():
        raise ValueError(f"{path}: file not found")
    if source.stat().st_size > max_bytes:
        raise ValueError(f"{path}: file larger than {max_bytes // 1024} KiB")
    return source.read_bytes()


def utf8_svg(data, path):
    try:
        source = data.decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError(f"{path}: expected a UTF-8 SVG") from None
    if re.search(r"<!(?:DOCTYPE|ENTITY)", source, re.IGNORECASE):
        raise ValueError(f"{path}: DOCTYPE and entity declarations are not allowed")
    return source


def svg_source(value, path, base):
    return utf8_svg(local_file(value, path, base, (".svg",), SVG_MAX_BYTES), path)


@lru_cache(maxsize=None)
def figure_classes():
    """The classes figure.css styles are the only ones a figure may use."""
    selectors = " ".join(re.findall(r"([^{}]+)\{", FIGURE_CSS.read_text(encoding="utf-8")))
    return frozenset(re.findall(r"\.([a-z][a-z0-9-]*)", selectors)) - {"figure", "figure-scroll"}


def svg_markup(source, path, prefix, label):
    """Re-serialize an allowlisted SVG; IDs get a per-figure prefix so figures can share a page."""
    try:
        root = ET.fromstring(source)
    except ET.ParseError as error:
        raise ValueError(f"{path}: invalid SVG ({error})") from None
    elements = list(root.iter())
    if len(elements) > SVG_MAX_ELEMENTS:
        raise ValueError(f"{path}: more than {SVG_MAX_ELEMENTS} elements")
    classes = figure_classes()
    ids = set()
    for element in elements:
        namespace, _, local = element.tag.rpartition("}")
        if namespace not in ("", "{" + SVG_NS) or local not in SVG_ELEMENTS:
            raise ValueError(f"{path}: unsupported element <{local}>")
        identifier = element.get("id")
        if identifier is not None:
            if not SVG_VALUES["id"].fullmatch(identifier) or identifier in ids:
                raise ValueError(f"{path}: invalid or duplicate id {identifier!r}")
            ids.add(identifier)
    if root.tag.rpartition("}")[2] != "svg" or "viewBox" not in root.attrib:
        raise ValueError(f"{path}: expected an <svg> root with a viewBox")

    def content(value, allowed):
        if value and not allowed and value.strip():
            raise ValueError(f"{path}: text outside <text>, <tspan>, <title> or <desc>")
        return escape(value, quote=False) if value and allowed else ""

    def render(element, depth):
        local = element.tag.rpartition("}")[2]
        if depth > SVG_MAX_DEPTH:
            raise ValueError(f"{path}: nested deeper than {SVG_MAX_DEPTH} levels")
        # HTML parses SVG title and desc as HTML: child elements there could close the root early.
        if local in ("title", "desc") and len(element):
            raise ValueError(f"{path}: <{local}> accepts text only")
        attributes = [f' xmlns="{SVG_NS}"'] if element is root else []
        for key, value in element.attrib.items():
            if element is root and key in ("width", "height"):
                continue  # the page sizes the figure
            kind = SVG_ATTRIBUTES.get(key)
            if kind is None or not SVG_VALUES[kind].fullmatch(value):
                raise ValueError(f"{path}: unsupported attribute {key.rpartition('}')[2]!r} on <{local}>")
            if kind == "class" and not classes.issuperset(value.split()):
                raise ValueError(f"{path}: unsupported class {sorted(set(value.split()) - classes)[0]!r} on <{local}>")
            if kind == "id":
                value = prefix + value
            elif kind == "marker" and value != "none":
                if value[5:-1] not in ids:
                    raise ValueError(f"{path}: {key} points to an unknown id")
                value = f"url(#{prefix}{value[5:-1]})"
            attributes.append(f' {key}="{escape(value)}"')
        if element is root:
            attributes.append(f' role="img" aria-label="{escape(label)}"')
        inner = [content(element.text, local in SVG_TEXT_ELEMENTS)]
        for child in element:
            inner.append(render(child, depth + 1))
            inner.append(content(child.tail, local in ("text", "tspan")))
        return f"<{local}{''.join(attributes)}>{''.join(inner)}</{local}>"

    return render(root, 0)


class Renderer:
    def __init__(self, base, lang):
        self.base = base
        self.lang = lang
        self.figures = 0
        self.has_inline = False
        self.list_kind = None
        self.list_marker = None

    def inline(self, value, *, table=False):
        html, markdown = [], []
        at_start = True
        # Tokenize code and delimiters once; match non-nested strong pairs per line.
        for line in value.splitlines(keepends=True):
            tokens = []
            i = start = 0
            while i < len(line):
                if line[i] == "`":
                    end = line.find("`", i + 1)
                    if end > i + 1 and "\n" not in line[i + 1:end] and "\r" not in line[i + 1:end]:
                        if start < i:
                            tokens.append(("plain", line[start:i]))
                        tokens.append(("code", line[i + 1:end]))
                        i = end + 1
                        start = i
                        continue
                if line.startswith("**", i):
                    if start < i:
                        tokens.append(("plain", line[start:i]))
                    before = line[i - 1] if i else ""
                    after = line[i + 2] if i + 2 < len(line) else ""
                    left = not delimiter_space(after) and (not delimiter_punctuation(after) or
                            delimiter_space(before) or delimiter_punctuation(before))
                    right = not delimiter_space(before) and (not delimiter_punctuation(before) or
                             delimiter_space(after) or delimiter_punctuation(after))
                    tokens.append(("star", "**", left, right))
                    i += 2
                    start = i
                    continue
                i += 1
            if start < len(line):
                tokens.append(("plain", line[start:]))

            pairs = {}
            opening = None
            for index, token in enumerate(tokens):
                if token[0] != "star":
                    continue
                if token[3] and opening is not None and index > opening + 1:
                    pairs[opening] = "open"
                    pairs[index] = "close"
                    opening = None
                elif token[2] and opening is None:
                    opening = index

            for index, token in enumerate(tokens):
                kind, content = token[:2]
                if index in pairs:
                    html.append("<strong>" if pairs[index] == "open" else "</strong>")
                    markdown.append("**")
                    self.has_inline = True
                    at_start = False
                elif kind == "code":
                    self.has_inline = True
                    if content.startswith(" ") and content.endswith(" ") and content.strip(" "):
                        content = content[1:-1]
                    html.append(f"<code>{escape(content)}</code>")
                    code = re.sub(r"[ \t\r\n]+", " ", content)
                    if code.startswith(" ") and code.endswith(" ") and code.strip(" "):
                        code = " " + code + " "
                    if table:
                        code = code.replace("|", r"\|")
                    markdown.append(f"`{code}`")
                    at_start = False
                else:
                    html.append(escape(content))
                    escaped = markdown_line(content, start=at_start)
                    if markdown and markdown[-1].endswith(" ") and escaped.startswith(" "):
                        escaped = escaped.lstrip(" ")
                    if escaped:
                        markdown.append(escaped)
                        at_start = False
        return "".join(html), "".join(markdown).strip(" ")

    def list(self, entries, kind):
        if kind == self.list_kind:
            marker = ("*" if self.list_marker == "-" else "-") if kind == "list" else (")" if self.list_marker == "." else ".")
        else:
            marker = "-" if kind == "list" else "."
        self.list_kind, self.list_marker = kind, marker
        return "\n".join(f"{marker if kind == 'list' else str(i + 1) + marker} {entry}"
                         for i, entry in enumerate(entries))

    def separate(self):
        self.list_kind = self.list_marker = None


def render_block(block, path, renderer):
    kinds = ("heading", "text", "list", "steps", "table", "code", "figure")
    fields(block, path, (), kinds)
    if len(block) != 1:
        raise ValueError(f"{path}: expected exactly one block field")
    kind, value = next(iter(block.items()))
    field = f"{path}.{kind}"
    if kind in ("heading", "text", "code"):
        value = text(value, field)
        if kind == "heading":
            renderer.separate()
            return f"<h3>{escape(value)}</h3>", f"### {markdown_line(value).strip(' ')}"
        if kind == "text":
            renderer.separate()
            html, md = renderer.inline(value)
            return f"<p>{html}</p>", md
        renderer.separate()
        fence = "`" * max(3, max((len(m.group()) for m in re.finditer(r"`+", value)), default=0) + 1)
        code = value if value.endswith("\n") else value + "\n"
        return f"<pre><code>{escape(value)}</code></pre>", f"{fence}text\n{code}{fence}"
    if kind in ("list", "steps"):
        entries = [text(item, f"{field}[{i}]")
                   for i, item in enumerate(array(value, field, nonempty=True))]
        tag = "ul" if kind == "list" else "ol"
        rendered = [renderer.inline(item) for item in entries]
        html = f"<{tag}>" + "".join(f"<li>{item[0]}</li>" for item in rendered) + f"</{tag}>"
        return html, renderer.list([item[1] for item in rendered], kind)
    if kind == "figure":
        fields(value, field, ("svg", "alt"))
        alt = text(value["alt"], f"{field}.alt")
        renderer.figures += 1
        markup = svg_markup(svg_source(value["svg"], f"{field}.svg", renderer.base), f"{field}.svg",
                            f"figure-{renderer.figures}-", alt)
        renderer.separate()
        return (f'<figure class="figure"><div class="figure-scroll" tabindex="0">{markup}</div></figure>',
                LABELS[renderer.lang]["figure"] + markdown_line(alt, start=False).strip(" "))
    fields(value, field, ("columns", "rows"))
    columns = [text(item, f"{field}.columns[{i}]")
               for i, item in enumerate(array(value["columns"], f"{field}.columns", nonempty=True))]
    rows = []
    for i, row in enumerate(array(value["rows"], f"{field}.rows", nonempty=True)):
        row_path = f"{field}.rows[{i}]"
        array(row, row_path, nonempty=True)
        if len(row) != len(columns):
            raise ValueError(f"{row_path}: expected {len(columns)} cells")
        rows.append([text(cell, f"{row_path}[{j}]") for j, cell in enumerate(row)])
    renderer.separate()
    rendered_columns = [renderer.inline(cell, table=True) for cell in columns]
    rendered_rows = [[renderer.inline(cell, table=True) for cell in row] for row in rows]
    html = '<div class="table-scroll" tabindex="0"><table><thead><tr>'
    html += "".join(f'<th scope="col">{cell[0]}</th>' for cell in rendered_columns)
    html += "</tr></thead><tbody>"
    html += "".join("<tr>" + "".join(f"<td>{cell[0]}</td>" for cell in row) + "</tr>" for row in rendered_rows)
    html += "</tbody></table></div>"
    def md_row(row):
        return "| " + " | ".join(cell[1] for cell in row) + " |"
    md = "\n".join([md_row(rendered_columns), "|" + "|".join("---" for _ in columns) + "|"]
                   + [md_row(row) for row in rendered_rows])
    return html, md


def render_content(document, mode, base):
    fields(document, "$", ("lang", "brand", "title", "lead", "sections"), ("eyebrow", "markdown"))
    lang = document["lang"]
    if lang not in ("fr", "en"):
        raise ValueError("$.lang: expected 'fr' or 'en'")
    renderer = Renderer(base, lang)
    title = escape(text(document["title"], "$.title"))
    lead, md_lead = renderer.inline(text(document["lead"], "$.lead"))
    eyebrow = escape(text(document.get("eyebrow", LABELS[lang][mode]), "$.eyebrow"))
    filename = document.get("markdown")
    if "markdown" in document and (not isinstance(filename, str) or len(filename) > 100 or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]*\.md", filename)):
        raise ValueError("$.markdown: expected a Markdown filename of at most 100 characters")
    markdown = ([markdown_line(document["eyebrow"]).strip(" ")] if "eyebrow" in document else [])
    markdown.extend([f'# {markdown_line(document["title"]).strip(" ")}', md_lead])
    has_blocks = False
    nav_links, sections, seen = [], [], set()
    for index, section in enumerate(array(document["sections"], "$.sections", nonempty=True)):
        path = f"$.sections[{index}]"
        fields(section, path, ("id", "title", "paragraphs"), ("label", "items", "links", "blocks"))
        slug = text(section["id"], f"{path}.id")
        if not SLUG.fullmatch(slug):
            raise ValueError(f"{path}.id: expected a lowercase letter/digit slug (e.g. 'next-steps')")
        if slug in seen:
            raise ValueError(f"{path}.id: duplicate section ID {slug!r}")
        seen.add(slug)
        heading = text(section["title"], f"{path}.title")
        label = text(section.get("label", heading), f"{path}.label")
        renderer.separate()
        markdown.append(f"## {markdown_line(heading).strip(' ')}")
        nav_links.append(f'<a id="tab-{slug}" href="#section-{slug}">{escape(label)}</a>')

        paragraphs = array(section["paragraphs"], f"{path}.paragraphs", nonempty=True)
        rendered = [renderer.inline(text(value, f"{path}.paragraphs[{i}]")) for i, value in enumerate(paragraphs)]
        body = [f'<p>{html}</p>' for html, _ in rendered]
        markdown.extend(md for _, md in rendered)
        for i, block in enumerate(array(section.get("blocks", []), f"{path}.blocks")):
            html, md = render_block(block, f"{path}.blocks[{i}]", renderer)
            body.append(html)
            markdown.append(md)
            has_blocks = True
        items = array(section.get("items", []), f"{path}.items")
        if items:
            rendered = [renderer.inline(text(value, f"{path}.items[{i}]")) for i, value in enumerate(items)]
            body.append("<ul>")
            body.extend(f'<li>{html}</li>' for html, _ in rendered)
            body.append("</ul>")
            markdown.append(renderer.list([md for _, md in rendered], "list"))
        links = array(section.get("links", []), f"{path}.links")
        if links:
            body.append('<ul class="chapter-links">')
            md_links = []
            for i, link in enumerate(links):
                link_path = f"{path}.links[{i}]"
                fields(link, link_path, ("label", "url"))
                link_label = escape(text(link["label"], f"{link_path}.label"))
                href = escape(https_url(link["url"], f"{link_path}.url"))
                body.append(f'<li><a href="{href}">{link_label}</a></li>')
                # Entity, not backslash: cmark decodes entities before backslash escapes here.
                md_url = link["url"].replace("&", "&amp;")
                md_links.append(f'[{markdown_line(link["label"]).strip(" ")}](<{md_url}>)')
            body.append("</ul>")
            markdown.append(renderer.list(md_links, "list"))
        sections.append(
            f'<section class="chapter" id="section-{slug}" aria-labelledby="heading-{slug}">\n'
            '<header class="chapter-header">'
            f'<span class="chip" aria-hidden="true">{index + 1:02d}</span>'
            f'<h2 id="heading-{slug}">{escape(heading)}</h2></header>\n'
            f'<div class="chapter-body">{"".join(body)}</div>\n'
            '</section>'
        )
    return dict(lang=lang, title=title, lead=lead, eyebrow=eyebrow, navigation_label=LABELS[lang]["nav"],
                nav_links="\n".join(nav_links), sections="\n".join(sections),
                markdown="\n\n".join(markdown).rstrip("\n") + "\n", filename=filename, has_blocks=has_blocks,
                has_inline=renderer.has_inline, has_figures=renderer.figures > 0,
                **brand_values(document["brand"], base))


def logo_markup(value, path, base, name):
    data = local_file(value, path, base, tuple(LOGO_TYPES), LOGO_MAX_BYTES)
    kind = LOGO_TYPES["." + value.rsplit(".", 1)[1].lower()]
    if kind == "image/svg+xml":
        try:
            valid = ET.fromstring(utf8_svg(data, path)).tag.rpartition("}")[2] == "svg"
        except ET.ParseError:
            valid = False
    else:
        valid = (data.startswith(b"\x89PNG\r\n\x1a\n") if kind == "image/png" else
                 data.startswith(b"\xff\xd8\xff") if kind == "image/jpeg" else
                 data[:4] == b"RIFF" and data[8:12] == b"WEBP")
    if not valid:
        raise ValueError(f"{path}: file content does not match its {kind} extension")
    # An image element never runs scripts or loads references from an embedded SVG.
    return (f'<img class="brand-logo" src="data:{kind};base64,{base64.b64encode(data).decode("ascii")}" '
            f'alt="{escape(name)}">')


def brand_values(brand, base):
    fields(brand, "$.brand", ("name", "colors"), ("fonts", "radius", "logo"))
    name = text(brand["name"], "$.brand.name")
    fields(brand["colors"], "$.brand.colors", BRAND_COLORS)
    tokens = []
    for key in BRAND_COLORS:
        value = text(brand["colors"][key], f"$.brand.colors.{key}").strip()
        if not COLOR.fullmatch(value):
            raise ValueError(f"$.brand.colors.{key}: expected a CSS color such as #1f6f5c or rgb(31 111 92)")
        tokens.append(f"--{key}: {value};")
    fonts = brand.get("fonts", {})
    fields(fonts, "$.brand.fonts", (), ("display", "body", "faces"))
    rules = font_faces(fonts.get("faces", []), "$.brand.fonts.faces")
    for key in ("display", "body"):
        value = text(fonts.get(key, SYSTEM_FONTS), f"$.brand.fonts.{key}").strip()
        if not FONT_STACK.fullmatch(value) or value.rpartition(",")[2].strip() not in GENERIC_FONTS:
            raise ValueError(f'$.brand.fonts.{key}: expected a font-family list ending with a generic family, '
                             f'such as "Source Sans 3", sans-serif')
        tokens.append(f"--font-{key}: {value};")
    radius = text(brand.get("radius", "12px"), "$.brand.radius").strip()
    if not RADIUS.fullmatch(radius):
        raise ValueError("$.brand.radius: expected 0 or a length in px, rem or em, such as 12px")
    tokens.append(f"--radius: {radius};")
    logo = logo_markup(brand["logo"], "$.brand.logo", base, name) if "logo" in brand else ""
    return dict(brand_name=escape(name), brand_tokens="".join(rule + "\n" for rule in rules)
                + ":root {\n  " + "\n  ".join(tokens) + "\n}", brand_logo=logo)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON content file")
    parser.add_argument("--mode", choices=("one-page", "tabs"), default="one-page")
    parser.add_argument("-o", required=True, type=Path, help="absolute path to a new HTML file")
    parser.add_argument("--template", type=Path, default=TEMPLATE,
                        help="team-approved HTML frame derived from assets/template.html (default: that file)")
    args = parser.parse_args(argv)
    if not args.o.is_absolute():
        parser.error("-o must be an absolute path")

    try:
        try:
            content = json.loads(args.input.read_text(encoding="utf-8"), object_pairs_hook=unique_object)
            values = render_content(content, args.mode, args.input.parent)
        except (ValueError, RecursionError) as error:
            parser.exit(1, f"{args.input}: {error}\n")
        filename = values.pop("filename")
        markdown = values.pop("markdown")
        has_blocks = values.pop("has_blocks")
        has_inline = values.pop("has_inline")
        has_figures = values.pop("has_figures")
        values["extra_styles"] = (ASSETS / "blocks.css").read_text(encoding="utf-8") + "\n" if has_blocks or filename or has_inline else ""
        if has_figures:
            values["extra_styles"] += FIGURE_CSS.read_text(encoding="utf-8") + "\n"
        values["page_actions"] = ""
        copy_script = ""
        if filename:
            download, copy, copied, failed = (("Télécharger .md", "Copier", "Copié", "Copie impossible") if values["lang"] == "fr"
                                              else ("Download .md", "Copy", "Copied", "Copy failed"))
            values["page_actions"] = (f'\n    <div class="page-actions" id="onepage-actions"><a download="{filename}" '
                                      f'href="data:text/markdown;charset=utf-8,{quote(markdown, safe="")}">{download}</a>'
                                      f'<button type="button" hidden>{copy}</button>'
                                      f'<span aria-live="polite" data-copied="{copied}" data-failed="{failed}"></span></div>')
            copy_script = f'<script>\n{(ASSETS / "copy.js").read_text(encoding="utf-8")}\n</script>'
        values["tabs_script"] = ""
        if args.mode == "tabs":
            values["tabs_script"] = f'<script>\n{(ASSETS / "tabs.js").read_text(encoding="utf-8")}\n</script>'
        if copy_script:
            values["tabs_script"] += ("\n" if values["tabs_script"] else "") + copy_script
        head = Template((ASSETS / "head.html").read_text(encoding="utf-8")).substitute(values)
        body = Template((ASSETS / "body.html").read_text(encoding="utf-8")).substitute(values)
        template = args.template
        frame = template.read_text(encoding="utf-8")
        problem = frame_problem(frame) if template != TEMPLATE else None
        if problem:
            parser.exit(1, f"{template}: {problem}\n")
        try:
            page = Template(frame).substitute(lang=values["lang"], head=head, body=body).encode("utf-8")
        except ValueError as error:
            parser.exit(1, f"{template}: invalid template: {error}; write a literal $ as $$\n")
        with args.o.open("xb") as output:
            output.write(page)
    except FileExistsError:
        parser.exit(1, f"output already exists: {args.o}\n")
    except (OSError, ValueError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
