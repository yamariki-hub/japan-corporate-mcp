"""Tests for japan-corporate-mcp server.

These tests verify:
1. Tool registration (all 8 tools present)
2. Error handling when env vars are missing
3. Response formatting
"""

import json
import os
import pytest

# Set dummy env vars before importing server
os.environ.setdefault("GBIZINFO_API_TOKEN", "test-token")
os.environ.setdefault("EDINET_SUBSCRIPTION_KEY", "test-key")
os.environ.setdefault("ESTAT_APP_ID", "test-app-id")

from japan_corporate_mcp.server import mcp


def test_server_has_correct_name():
    assert mcp.name == "japan-corporate-mcp"


def test_all_tools_registered():
    tools = mcp._tool_manager._tools
    expected = {
        "search_company",
        "get_company_info",
        "get_company_finance",
        "get_company_patents",
        "get_company_subsidies",
        "get_company_procurement",
        "get_edinet_reports",
        "get_statistics",
    }
    registered = set(tools.keys())
    assert expected == registered, f"Missing: {expected - registered}, Extra: {registered - expected}"


def test_tool_descriptions():
    tools = mcp._tool_manager._tools
    for name, tool in tools.items():
        assert tool.description, f"Tool '{name}' has no description"


@pytest.mark.asyncio
async def test_search_company_missing_token():
    """When GBIZINFO_API_TOKEN is empty, should return error message."""
    original = os.environ.get("GBIZINFO_API_TOKEN")
    os.environ["GBIZINFO_API_TOKEN"] = ""
    try:
        from japan_corporate_mcp.server import search_company
        result = await search_company("テスト")
        assert "Error" in result or "not set" in result
    finally:
        if original:
            os.environ["GBIZINFO_API_TOKEN"] = original


@pytest.mark.asyncio
async def test_get_statistics_missing_app_id():
    """When ESTAT_APP_ID is empty, should return error message."""
    original = os.environ.get("ESTAT_APP_ID")
    os.environ["ESTAT_APP_ID"] = ""
    try:
        from japan_corporate_mcp.server import get_statistics
        result = await get_statistics("人口")
        assert "Error" in result or "not set" in result
    finally:
        if original:
            os.environ["ESTAT_APP_ID"] = original
