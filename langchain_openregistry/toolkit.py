"""OpenRegistry toolkit for LangChain agents."""

from __future__ import annotations

import asyncio
from typing import Any

from langchain_core.tools import BaseTool
from langchain_mcp_adapters.client import MultiServerMCPClient

OPENREGISTRY_MCP_URL = "https://openregistry.sophymarine.com/mcp"

_SERVER_NAME = "openregistry"


class OpenRegistryToolkit:
    """LangChain toolkit preconfigured for the OpenRegistry MCP server.

    Wraps ``MultiServerMCPClient`` from ``langchain-mcp-adapters`` with the
    hosted OpenRegistry endpoint baked in, so the user does not have to know
    or configure the URL.

    Use the free anonymous tier with no arguments. For per-user rate limits or
    cross-border fan-out beyond 3 countries / 60s, complete the OAuth 2.1 flow
    against ``openregistry.sophymarine.com`` and pass the resulting bearer
    token to ``oauth_token``.

    Example:
        >>> from langchain_openregistry import OpenRegistryToolkit
        >>> from langchain.agents import create_agent
        >>> from langchain_openai import ChatOpenAI
        >>>
        >>> toolkit = OpenRegistryToolkit()
        >>> tools = await toolkit.aget_tools()
        >>>
        >>> agent = create_agent(ChatOpenAI(model="gpt-4.1"), tools)
        >>> # await agent.ainvoke({"messages": [{"role": "user", "content":
        >>> #     "Find Tesco PLC on Companies House"}]})

    Args:
        oauth_token: Optional OAuth 2.1 bearer token for authenticated tiers.
            Defaults to ``None`` — anonymous tier (20 calls/min/IP).
        url: Override the MCP endpoint. Defaults to the hosted production URL.
        allowed_tools: Optional allowlist of tool names. When set, only the
            named tools are returned by ``aget_tools`` / ``get_tools``.
        client_kwargs: Extra keyword arguments forwarded to
            ``MultiServerMCPClient``.

    """

    def __init__(
        self,
        oauth_token: str | None = None,
        url: str = OPENREGISTRY_MCP_URL,
        allowed_tools: list[str] | None = None,
        client_kwargs: dict[str, Any] | None = None,
    ) -> None:
        self.url = url
        self.oauth_token = oauth_token
        self.allowed_tools = allowed_tools

        connection: dict[str, Any] = {"url": url, "transport": "streamable_http"}
        if oauth_token:
            connection["headers"] = {"Authorization": f"Bearer {oauth_token}"}

        self._client = MultiServerMCPClient(
            {_SERVER_NAME: connection},
            **(client_kwargs or {}),
        )

    async def aget_tools(self) -> list[BaseTool]:
        """Async load the LangChain tool list from the MCP server."""
        tools = await self._client.get_tools()
        if not self.allowed_tools:
            return tools
        allow = set(self.allowed_tools)
        return [t for t in tools if t.name in allow]

    def get_tools(self) -> list[BaseTool]:
        """Sync wrapper around :meth:`aget_tools`.

        Use ``aget_tools`` directly inside an async context to avoid blocking.
        """
        return asyncio.run(self.aget_tools())

    @property
    def client(self) -> MultiServerMCPClient:
        """Underlying ``MultiServerMCPClient`` for advanced use cases.

        Use this when you need access to MCP prompts, resources, or want to
        manage the session lifecycle manually.
        """
        return self._client
