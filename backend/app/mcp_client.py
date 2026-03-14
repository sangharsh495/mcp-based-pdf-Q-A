from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Path to the compiled MCP server
MCP_SERVER_PATH = str(
    (Path(__file__).resolve().parent.parent.parent / "mcp-server" / "dist" / "index.js")
)

SERVER_PARAMS = StdioServerParameters(
    command="node",
    args=[MCP_SERVER_PATH],
)


async def extract_pdf_text(file_path: str) -> str:
    """Connect to MCP server via stdio, call read_pdf_text tool, return extracted text."""
    async with stdio_client(SERVER_PARAMS) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            result = await session.call_tool("read_pdf_text", {"path": file_path})

            if result.isError:
                raise RuntimeError(f"MCP tool error: {result.content[0].text}")

            return result.content[0].text
