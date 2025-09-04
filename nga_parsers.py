from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from bs4 import BeautifulSoup


READ_TID_RE = re.compile(r"read\.php\?tid=(\d+)")
FID_RE = re.compile(r"thread\.php\?fid=(-?\d+)")


def _soup(html: str) -> BeautifulSoup:
    return BeautifulSoup(html, "lxml")


def detect_login_requirement(html: str) -> bool:
    text = html
    markers = [
        "请先登录",
        "需要登录",
        "无权访问",
        "权限不足",
        "用户登录",
    ]
    return any(marker in text for marker in markers)


def _extract_tid_from_href(href: Optional[str]) -> Optional[int]:
    if not href:
        return None
    m = READ_TID_RE.search(href)
    if m:
        try:
            return int(m.group(1))
        except ValueError:
            return None
    return None


def parse_latest_topics(html: str, base_url: str) -> List[Dict[str, Any]]:
    soup = _soup(html)
    topics: List[Dict[str, Any]] = []

    for a in soup.find_all("a", href=True):
        tid = _extract_tid_from_href(a.get("href"))
        if not tid:
            continue
        title = a.get_text(strip=True)
        if not title:
            continue
        topic = {
            "tid": tid,
            "title": title,
            "url": a.get("href"),
        }
        topics.append(topic)

    seen: set[int] = set()
    unique_topics: List[Dict[str, Any]] = []
    for t in topics:
        if t["tid"] in seen:
            continue
        seen.add(t["tid"])
        unique_topics.append(t)
    return unique_topics[:100]


def parse_hot_topics(html: str, base_url: str) -> List[Dict[str, Any]]:
    return parse_latest_topics(html, base_url)


def parse_sections(html: str, base_url: str) -> List[Dict[str, Any]]:
    soup = _soup(html)
    sections: List[Dict[str, Any]] = []

    for a in soup.find_all("a", href=True):
        href = a.get("href")
        m = FID_RE.search(href)
        if not m:
            continue
        name = a.get_text(strip=True)
        if not name:
            continue
        try:
            fid = int(m.group(1))
        except ValueError:
            continue
        sections.append({
            "fid": fid,
            "name": name,
            "url": href,
        })

    seen: set[tuple[int, str]] = set()
    unique_sections: List[Dict[str, Any]] = []
    for s in sections:
        key = (s["fid"], s["name"]) if isinstance(s["fid"], int) else (0, s["name"])
        if key in seen:
            continue
        seen.add(key)
        unique_sections.append(s)
    return unique_sections[:200]


def parse_topic_details(html: str, base_url: str) -> Dict[str, Any]:
    soup = _soup(html)

    title = None
    title_el = soup.find("title")
    if title_el:
        title_text = title_el.get_text(strip=True)
        title = re.sub(r"\s*-\s*NGA.*$", "", title_text)

    first_post_text: Optional[str] = None
    candidates = soup.select("div.postcontent, div#postcontent, td.t_f, div#message1, div.content")
    if candidates:
        first_post_text = candidates[0].get_text("\n", strip=True)
    else:
        paragraphs = [p.get_text("\n", strip=True) for p in soup.find_all("p")]
        first_post_text = max(paragraphs, key=len) if paragraphs else None

    replies: List[Dict[str, Any]] = []
    reply_blocks = soup.select("div.post, table.forum_post, div.reply")
    for block in reply_blocks[1:]:
        text = block.get_text("\n", strip=True)
        if not text:
            continue
        author = None
        author_el = block.find("a", class_=re.compile("author|username|name", re.I)) or block.find("span", class_=re.compile("author|username|name", re.I))
        if author_el:
            author = author_el.get_text(strip=True)
        replies.append({
            "author": author,
            "text": text,
        })

    return {
        "title": title,
        "first_post_text": first_post_text,
        "replies": replies[:50],
    }
