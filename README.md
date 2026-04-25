# postgres-mcp

A read-only MCP server that exposes a PostgreSQL database to AI agents.

## Tools

| Tool | Description |
|------|-------------|
| `execute_query` | Run a SELECT query, returns rows as a list of dicts |
| `list_tables` | List all tables in a schema (default: `public`) |
| `describe_table` | Get columns, types, nullability, and defaults for a table |
| `list_schemas` | List all schemas in the database |

## Configuration

Set the `DATABASE_URL` environment variable before starting the server.
If `DATABASE_URL` is not set, the server will default to `postgresql://localhost:5432/postgres`.

Examples:

```
DATABASE_URL=postgresql://user:password@host:5432/dbname
```

Or for a localhost host-only value:

```
DATABASE_URL=localhost
```
## Installation

```bash
cd postgres-mcp
pip install -e .
```

## Running

```bash
DATABASE_URL=postgresql://... python server.py
```

## Claude Desktop / Claude Code Configuration

Add to your MCP config (`~/.claude/claude_desktop_config.json` or `.claude/settings.json`):

```json
{
  "mcpServers": {
    "postgres": {
      "command": "python",
      "args": ["/path/to/postgres-mcp/server.py"],
      "env": {
        "DATABASE_URL": "postgresql://user:password@host:5432/dbname"
      }
    }
  }
}
```
