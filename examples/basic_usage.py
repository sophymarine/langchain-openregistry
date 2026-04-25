"""Walk a UK company's officers + persons with significant control via the
OpenRegistry MCP server.

Run with:

    pip install langchain-openregistry langchain langchain-openai
    export OPENAI_API_KEY=sk-...
    python examples/basic_usage.py

Uses the free anonymous tier — no OpenRegistry signup needed.
"""

import asyncio

from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

from langchain_openregistry import OpenRegistryToolkit


async def main() -> None:
    toolkit = OpenRegistryToolkit(
        # For lower latency, allowlist just the tools the agent needs:
        allowed_tools=[
            "search_companies",
            "get_company_profile",
            "get_officers",
            "get_persons_with_significant_control",
        ],
    )
    tools = await toolkit.aget_tools()

    agent = create_agent(ChatOpenAI(model="gpt-4.1"), tools)

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        "Find Tesco PLC on Companies House (jurisdiction gb). Pull"
                        " its current directors and persons with significant control,"
                        " and quote the upstream `nature_of_control` strings exactly"
                        " as the registry returns them."
                    ),
                }
            ]
        }
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
