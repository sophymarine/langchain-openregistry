"""Unit tests for the OpenRegistryToolkit construction.

Network-dependent tool listing is exercised through the upstream
``langchain-mcp-adapters`` test suite; here we only verify our wrapper
configures the underlying client correctly.
"""

import pytest

from langchain_openregistry import (
    OPENREGISTRY_MCP_URL,
    OpenRegistryToolkit,
    __version__,
)


def test_default_url_constant() -> None:
    assert OPENREGISTRY_MCP_URL == "https://openregistry.sophymarine.com/mcp"


def test_version_present() -> None:
    assert __version__ == "0.1.0"


def test_anonymous_init_uses_streamable_http() -> None:
    tk = OpenRegistryToolkit()
    conn = tk.client.connections["openregistry"]
    assert conn["url"] == OPENREGISTRY_MCP_URL
    assert conn["transport"] == "streamable_http"
    assert "headers" not in conn or conn.get("headers") is None
    assert tk.allowed_tools is None


def test_token_init_sets_bearer_header() -> None:
    tk = OpenRegistryToolkit(oauth_token="test-abc")
    conn = tk.client.connections["openregistry"]
    assert conn["headers"] == {"Authorization": "Bearer test-abc"}


def test_url_override() -> None:
    custom = "https://staging.openregistry.sophymarine.com/mcp"
    tk = OpenRegistryToolkit(url=custom)
    assert tk.client.connections["openregistry"]["url"] == custom


def test_allowed_tools_passthrough() -> None:
    allow = ["search_companies", "get_company_profile"]
    tk = OpenRegistryToolkit(allowed_tools=allow)
    assert tk.allowed_tools == allow


@pytest.mark.asyncio
async def test_aget_tools_filters_by_allowed_tools(monkeypatch: pytest.MonkeyPatch) -> None:
    """``aget_tools`` filters the underlying client's tool list when allowlisted."""

    class _StubTool:
        def __init__(self, name: str) -> None:
            self.name = name

    stubs = [_StubTool(n) for n in ("search_companies", "get_company_profile", "list_filings")]

    async def _fake_get_tools(self):  # noqa: ARG001
        return stubs

    monkeypatch.setattr(
        "langchain_mcp_adapters.client.MultiServerMCPClient.get_tools",
        _fake_get_tools,
    )

    # No allowlist → all
    all_ = await OpenRegistryToolkit().aget_tools()
    assert {t.name for t in all_} == {"search_companies", "get_company_profile", "list_filings"}

    # Allowlist of two
    filtered = await OpenRegistryToolkit(
        allowed_tools=["search_companies", "list_filings"]
    ).aget_tools()
    assert {t.name for t in filtered} == {"search_companies", "list_filings"}
