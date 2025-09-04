from __future__ import annotations

from typing import Dict, Optional

import httpx


DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0.0.0 Safari/537.36"
    ),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
    "Connection": "keep-alive",
}


def parse_cookie_string(cookie_string: Optional[str]) -> Optional[Dict[str, str]]:
    if not cookie_string:
        return None
    cookie_map: Dict[str, str] = {}
    for part in cookie_string.split(";"):
        if not part.strip():
            continue
        if "=" not in part:
            continue
        name, value = part.split("=", 1)
        cookie_map[name.strip()] = value.strip()
    return cookie_map or None


def create_http_client(cookies: Optional[Dict[str, str]] = None) -> httpx.AsyncClient:
    return httpx.AsyncClient(
        headers=DEFAULT_HEADERS,
        cookies=cookies,
        timeout=httpx.Timeout(20.0, connect=10.0),
        follow_redirects=True,
        http2=True,
    )
