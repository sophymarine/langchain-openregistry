"""LangChain toolkit preconfigured for the OpenRegistry MCP server.

OpenRegistry is a hosted Streamable HTTP MCP server that proxies 27 national
company registries (UK Companies House, France RNE, Germany Handelsregister,
Italy InfoCamere via EU BRIS, Spain BORME, Korea OpenDART, etc.). Every tool
call is a real-time query against the upstream government API.
"""

from langchain_openregistry.toolkit import (
    OPENREGISTRY_MCP_URL,
    OpenRegistryToolkit,
)

__all__ = ["OPENREGISTRY_MCP_URL", "OpenRegistryToolkit"]
__version__ = "0.1.0"
