import argparse
import asyncio
import json
import os
import sys

from fastmcp import Client


def resolve_url(flag_value: str | None) -> str:
    if flag_value:
        return flag_value
    return os.environ.get("MCP_SERVER_URL", "http://localhost:8000/mcp")


async def call(url: str, tool: str, args: dict):
    async with Client(url) as client:
        result = await client.call_tool(tool, args)
        return result


def main():
    parser = argparse.ArgumentParser(description="MCP client for postgres-mcp server")
    parser.add_argument("--url", help="Server URL (overrides MCP_SERVER_URL env var)")

    sub = parser.add_subparsers(dest="tool", required=True)

    p = sub.add_parser("list_tables", help="List tables in a schema")
    p.add_argument("--schema", default="public")

    p = sub.add_parser("describe_table", help="Describe columns of a table")
    p.add_argument("--table", required=True)
    p.add_argument("--schema", default="public")

    p = sub.add_parser("execute_query", help="Run a SELECT query")
    p.add_argument("--query", required=True)

    sub.add_parser("list_schemas", help="List all schemas")

    args = parser.parse_args()
    url = resolve_url(args.url)
    tool = args.tool

    tool_args = {k: v for k, v in vars(args).items() if k not in ("url", "tool")}

    try:
        print('url - ', url)
        print('tool - ', tool)
        print('tool_args - ', tool_args)
        result = asyncio.run(call(url, tool, tool_args))
        # FastMCP returns a list of content items; extract text or dump as-is
        if hasattr(result, "__iter__") and not isinstance(result, (str, dict)):
            items = list(result)
            if len(items) == 1 and hasattr(items[0], "text"):
                try:
                    parsed = json.loads(items[0].text)
                    print(json.dumps(parsed, indent=2, default=str))
                    return
                except (json.JSONDecodeError, AttributeError):
                    print(items[0].text if hasattr(items[0], "text") else items[0])
                    return
        print(json.dumps(result, indent=2, default=str))
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
