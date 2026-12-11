"""RSS 2.0 and Atom XML parser and live feed fetcher."""

from __future__ import annotations

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import html
import logging
import re
import xml.etree.ElementTree as ET

import httpx

from ruleradar.models import FeedSource, RawFeedItem

logger = logging.getLogger(__name__)

ATOM_NS = "{http://www.w3.org/2005/Atom}"
CONTENT_NS = "{http://purl.org/rss/1.0/modules/content/}"
DC_NS = "{http://purl.org/dc/elements/1.1/}"

_TAG_RE = re.compile(r"<[^>]+>")
_WS_RE = re.compile(r"\s+")


def clean_html_text(raw: str | None, max_len: int = 1200) -> str:
    """Strip HTML tags, unescape entities, and collapse whitespace."""
    if not raw:
        return ""
    unescaped = html.unescape(raw)
    stripped = _TAG_RE.sub(" ", unescaped)
    collapsed = _WS_RE.sub(" ", stripped).strip()
    if len(collapsed) > max_len:
        return collapsed[: max_len - 3].rstrip() + "..."
    return collapsed


def normalize_date(date_str: str | None) -> str:
    """Parse RFC-2822 or ISO-8601 date strings into YYYY-MM-DD."""
    if not date_str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")
    candidate = date_str.strip()
    try:
        dt = parsedate_to_datetime(candidate)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        pass
    try:
        iso = candidate.replace("Z", "+00:00")
        dt = datetime.fromisoformat(iso)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")
    except ValueError:
        match = re.search(r"(\d{4}-\d{2}-\d{2})", candidate)
        if match:
            return match.group(1)
        return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def make_item_id(source_id: str, identifier: str) -> str:
    """Create a deterministic short SHA-256 ID from source and guid/link."""
    digest = hashlib.sha256(f"{source_id}::{identifier}".encode("utf-8")).hexdigest()
    return digest[:16]


def _child_text(element: ET.Element, *tags: str) -> str:
    for tag in tags:
        child = element.find(tag)
        if child is not None and child.text:
            return child.text.strip()
    return ""


def _atom_link(entry: ET.Element) -> str:
    links = entry.findall(f"{ATOM_NS}link")
    for link in links:
        rel = link.attrib.get("rel", "alternate")
        if rel == "alternate" and link.attrib.get("href"):
            return link.attrib["href"].strip()
    for link in links:
        if link.attrib.get("href"):
            return link.attrib["href"].strip()
    return ""


def parse_feed_xml(xml_text: str, source: FeedSource, limit: int = 5) -> list[RawFeedItem]:
    """Parse RSS 2.0 or Atom XML text into normalized RawFeedItem records."""
    root = ET.fromstring(xml_text.lstrip("\ufeff").strip())
    items: list[RawFeedItem] = []

    # RSS 2.0: <rss><channel><item>...</item></channel></rss>
    rss_items = root.findall(".//item")
    if rss_items:
        for node in rss_items[:limit]:
            title = clean_html_text(_child_text(node, "title"), max_len=240)
            link = _child_text(node, "link")
            guid = _child_text(node, "guid") or link or title
            pub_date = normalize_date(_child_text(node, "pubDate", f"{DC_NS}date"))
            raw_desc = _child_text(node, "description", f"{CONTENT_NS}encoded")
            summary = clean_html_text(raw_desc, max_len=1200)
            if not title:
                continue
            items.append(
                RawFeedItem(
                    item_id=make_item_id(source.id, guid),
                    source_id=source.id,
                    platform=source.platform,
                    title=title,
                    link=link or source.url,
                    published_at=pub_date,
                    summary_raw=summary or title,
                )
            )
        return items

    # Atom: <feed xmlns="http://www.w3.org/2005/Atom"><entry>...</entry></feed>
    atom_entries = root.findall(f".//{ATOM_NS}entry")
    for entry in atom_entries[:limit]:
        title = clean_html_text(_child_text(entry, f"{ATOM_NS}title"), max_len=240)
        link = _atom_link(entry)
        entry_id = _child_text(entry, f"{ATOM_NS}id") or link or title
        pub_date = normalize_date(
            _child_text(entry, f"{ATOM_NS}updated", f"{ATOM_NS}published")
        )
        raw_desc = _child_text(entry, f"{ATOM_NS}content", f"{ATOM_NS}summary")
        summary = clean_html_text(raw_desc, max_len=1200)
        if not title:
            continue
        items.append(
            RawFeedItem(
                item_id=make_item_id(source.id, entry_id),
                source_id=source.id,
                platform=source.platform,
                title=title,
                link=link or source.url,
                published_at=pub_date,
                summary_raw=summary or title,
            )
        )

    return items


def fetch_all_sources(
    sources: list[FeedSource],
    limit_per_source: int = 4,
    timeout: float = 12.0,
) -> list[RawFeedItem]:
    """Fetch all configured feeds synchronously; never crashes on single-source failure."""
    collected: list[RawFeedItem] = []
    headers = {"User-Agent": "RuleRadar-ComplianceBot/1.0 (+https://github.com)"}
    with httpx.Client(follow_redirects=True, timeout=timeout, headers=headers) as client:
        for src in sources:
            try:
                resp = client.get(src.url)
                resp.raise_for_status()
                parsed = parse_feed_xml(resp.text, src, limit=limit_per_source)
                collected.extend(parsed)
                logger.info("Fetched %d items from %s", len(parsed), src.id)
            except Exception as exc:
                logger.warning("Failed to fetch %s (%s): %s", src.id, src.url, exc)
    return collected
