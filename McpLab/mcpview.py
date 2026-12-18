"""Call the fnotes MCP server from a notebook or test, over the MCP protocol in memory.

This is the same request path Claude or ChatGPT use, minus the network hop.
"""
import json
import logging
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mcp import Client  # noqa: E402
from fnotes_mcp.server import mcp  # noqa: E402

# Expected rejections are shown to the caller; keep the server's own log line out of notebook output.
logging.getLogger("mcp").setLevel(logging.CRITICAL)


async def call(name, **arguments):
    """Call one tool and return its JSON result. Tool errors raise RuntimeError with the message."""
    async with Client(mcp) as client:
        result = await client.call_tool(name, arguments)
    text = result.content[0].text
    if result.is_error:
        raise RuntimeError(text)
    return json.loads(text)


async def tools():
    async with Client(mcp) as client:
        return (await client.list_tools()).tools


def to_csv(frame):
    """Turn a Date-indexed frame into the csv_text a tool accepts."""
    out = frame.copy()
    out.index = out.index.strftime("%Y-%m-%d")
    return out.rename_axis("Date").to_csv()
