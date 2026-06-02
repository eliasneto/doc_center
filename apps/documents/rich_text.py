from __future__ import annotations

import re
from html import escape
from html.parser import HTMLParser
from urllib.parse import urlparse

ALLOWED_TAGS = {
    "a",
    "blockquote",
    "br",
    "div",
    "em",
    "h1",
    "h2",
    "h3",
    "img",
    "li",
    "ol",
    "p",
    "span",
    "strong",
    "table",
    "tbody",
    "td",
    "th",
    "thead",
    "tr",
    "u",
    "ul",
}
VOID_TAGS = {"br", "img"}
DROP_CONTENT_TAGS = {"embed", "iframe", "object", "script", "style"}
TAG_ALIASES = {
    "b": "strong",
    "i": "em",
}
ALLOWED_CLASSES = {
    "dc-doc-attachment",
    "dc-doc-callout",
    "dc-doc-callout--danger",
    "dc-doc-callout--success",
    "dc-doc-callout--warning",
    "dc-doc-image",
    "dc-doc-table",
}
ALLOWED_ALIGNMENTS = {"center", "justify", "left", "right"}
TEXT_ALIGN_RE = re.compile(r"text-align\s*:\s*(left|center|right|justify)", re.IGNORECASE)


def _sanitize_url(value: str, *, allow_mailto: bool) -> str:
    cleaned = (value or "").strip()
    if not cleaned:
        return ""

    parsed = urlparse(cleaned)
    if parsed.scheme:
        allowed_schemes = {"http", "https"}
        if allow_mailto:
            allowed_schemes.update({"mailto", "tel"})
        if parsed.scheme.lower() not in allowed_schemes:
            return ""
        return cleaned

    if cleaned.startswith(("/", "#")):
        return cleaned

    return ""


def _sanitize_style(value: str) -> str:
    match = TEXT_ALIGN_RE.search(value or "")
    if not match:
        return ""
    alignment = match.group(1).lower()
    if alignment not in ALLOWED_ALIGNMENTS:
        return ""
    return f"text-align: {alignment};"


def _sanitize_table_span(value: str) -> str:
    try:
        numeric_value = int(value)
    except (TypeError, ValueError):
        return ""
    if numeric_value < 1:
        return ""
    return str(min(numeric_value, 12))


class _RichTextSanitizer(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.drop_stack: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        normalized_tag = TAG_ALIASES.get(tag.lower(), tag.lower())
        if normalized_tag in DROP_CONTENT_TAGS:
            self.drop_stack.append(normalized_tag)
            return
        if self.drop_stack or normalized_tag not in ALLOWED_TAGS:
            return

        safe_attrs = self._sanitize_attrs(normalized_tag, attrs)
        self.parts.append(self._build_start_tag(normalized_tag, safe_attrs))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        normalized_tag = TAG_ALIASES.get(tag.lower(), tag.lower())
        if normalized_tag in DROP_CONTENT_TAGS or self.drop_stack or normalized_tag not in ALLOWED_TAGS:
            return
        safe_attrs = self._sanitize_attrs(normalized_tag, attrs)
        self.parts.append(self._build_start_tag(normalized_tag, safe_attrs))

    def handle_endtag(self, tag: str) -> None:
        normalized_tag = TAG_ALIASES.get(tag.lower(), tag.lower())
        if self.drop_stack:
            if normalized_tag == self.drop_stack[-1]:
                self.drop_stack.pop()
            return
        if normalized_tag in ALLOWED_TAGS and normalized_tag not in VOID_TAGS:
            self.parts.append(f"</{normalized_tag}>")

    def handle_data(self, data: str) -> None:
        if self.drop_stack:
            return
        self.parts.append(escape(data))

    def handle_comment(self, data: str) -> None:
        return

    def _build_start_tag(self, tag: str, attrs: dict[str, str]) -> str:
        if attrs:
            rendered_attrs = " ".join(
                f'{key}="{escape(value, quote=True)}"' for key, value in attrs.items()
            )
            return f"<{tag} {rendered_attrs}>"
        return f"<{tag}>"

    def _sanitize_attrs(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> dict[str, str]:
        safe_attrs: dict[str, str] = {}
        for raw_name, raw_value in attrs:
            attr_name = (raw_name or "").lower()
            attr_value = raw_value or ""
            if attr_name == "class":
                safe_classes = [token for token in attr_value.split() if token in ALLOWED_CLASSES]
                if safe_classes:
                    safe_attrs["class"] = " ".join(safe_classes)
                continue

            if attr_name == "align":
                normalized_alignment = attr_value.strip().lower()
                if normalized_alignment in ALLOWED_ALIGNMENTS:
                    safe_attrs["align"] = normalized_alignment
                continue

            if attr_name == "style":
                safe_style = _sanitize_style(attr_value)
                if safe_style:
                    safe_attrs["style"] = safe_style
                continue

            if attr_name == "href" and tag == "a":
                safe_href = _sanitize_url(attr_value, allow_mailto=True)
                if safe_href:
                    safe_attrs["href"] = safe_href
                continue

            if attr_name == "src" and tag == "img":
                safe_src = _sanitize_url(attr_value, allow_mailto=False)
                if safe_src:
                    safe_attrs["src"] = safe_src
                continue

            if attr_name in {"alt", "title"} and tag == "img":
                trimmed_value = attr_value.strip()
                if trimmed_value:
                    safe_attrs[attr_name] = trimmed_value[:255]
                continue

            if attr_name == "target" and tag == "a":
                target = attr_value.strip().lower()
                if target in {"_blank", "_self"}:
                    safe_attrs["target"] = target
                continue

            if attr_name == "rel" and tag == "a":
                continue

            if attr_name in {"colspan", "rowspan"} and tag in {"td", "th"}:
                safe_span = _sanitize_table_span(attr_value)
                if safe_span:
                    safe_attrs[attr_name] = safe_span
                continue

        if tag == "a" and safe_attrs.get("href") and safe_attrs.get("target") == "_blank":
            safe_attrs["rel"] = "noopener noreferrer"

        return safe_attrs


def sanitize_html_content(raw_html: str) -> str:
    if not raw_html:
        return ""

    sanitizer = _RichTextSanitizer()
    sanitizer.feed(raw_html)
    sanitizer.close()
    return "".join(sanitizer.parts).strip()
