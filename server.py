from __future__ import annotations

import asyncio
from typing import Any, Dict, List, Optional

import httpx
from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP

from nga_http import create_http_client, parse_cookie_string
from nga_parsers import (
    parse_latest_topics,
    parse_hot_topics,
    parse_sections,
    parse_topic_details,
    detect_login_requirement,
)


mcp = FastMCP("NGA MCP Server")

BASE_URL = "https://bbs.nga.cn"


@mcp.tool()
async def list_latest_topics(page: int = 1, cookie_string: Optional[str] = None) -> Dict[str, Any]:
    """获取NGA论坛最新话题列表，支持分页。

    Args:
        page: 页码，从1开始。
        cookie_string: 可选。浏览器复制的Cookie字符串，用于访问需要登录权限的内容。
    """
    cookies = parse_cookie_string(cookie_string)
    async with create_http_client(cookies=cookies) as client:
        url = f"{BASE_URL}/thread.php?fid=-7&page={page}"
        resp = await client.get(url)
        html = resp.text
        requires_login = detect_login_requirement(html)
        topics = parse_latest_topics(html, base_url=BASE_URL)
        return {
            "page": page,
            "requires_login": requires_login,
            "topics": topics,
        }


@mcp.tool()
async def list_hot_today(cookie_string: Optional[str] = None) -> Dict[str, Any]:
    """获取NGA论坛今日热门话题列表。"""
    cookies = parse_cookie_string(cookie_string)
    async with create_http_client(cookies=cookies) as client:
        url = f"{BASE_URL}/thread.php?fid=-7&order=hot"
        resp = await client.get(url)
        html = resp.text
        requires_login = detect_login_requirement(html)
        topics = parse_hot_topics(html, base_url=BASE_URL)
        return {
            "requires_login": requires_login,
            "topics": topics,
        }


@mcp.tool()
async def list_sections(cookie_string: Optional[str] = None) -> Dict[str, Any]:
    """获取NGA论坛的不同版块。"""
    cookies = parse_cookie_string(cookie_string)
    async with create_http_client(cookies=cookies) as client:
        resp = await client.get(f"{BASE_URL}/")
        html = resp.text
        requires_login = detect_login_requirement(html)
        sections = parse_sections(html, base_url=BASE_URL)
        return {
            "requires_login": requires_login,
            "sections": sections,
        }


@mcp.tool()
async def get_topic_details(topic_id: int, page: int = 1, cookie_string: Optional[str] = None) -> Dict[str, Any]:
    """根据话题ID获取详细信息，包括内容和回复。支持Cookie登录访问。

    Args:
        topic_id: 话题ID (tid)
        page: 页码，默认1
        cookie_string: 浏览器复制的Cookie字符串
    """
    cookies = parse_cookie_string(cookie_string)
    async with create_http_client(cookies=cookies) as client:
        url = f"{BASE_URL}/read.php?tid={topic_id}&page={page}"
        resp = await client.get(url)
        html = resp.text
        requires_login = detect_login_requirement(html)
        details = parse_topic_details(html, base_url=BASE_URL)
        details.update({
            "topic_id": topic_id,
            "page": page,
            "requires_login": requires_login,
        })
        return details


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
