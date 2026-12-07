# OneFileBrain over MCP

**Adopt this memory in under a minute.** The same `data/memory.rl`
file can be served read-only to any MCP-capable coding agent with
Relate's built-in MCP server. No OneFileBrain code is involved: this
is Relate's own `serve` surface pointed at the memory file. Paste this
into your MCP host's config, replace the path, restart the host —
your agent now answers from the project's memory, with provenance:

```json
{
  "mcpServers": {
    "onefilebrain": {
      "command": "relate",
      "args": ["serve", "--database", "/ABS/PATH/data/memory.rl", "--mcp", "stdio", "--read-only"]
    }
  }
}
```

(Requires the Relate CLI from https://relatedb.ai on your PATH.)

Verified end-to-end against Relate v1.5.0 (2026-12-08): a raw MCP
client completed `initialize` (server: `relate-mcp` 1.5.0),
`tools/list`, a `read_cypher` call returning the current database
fact, and `get_schema`. In read-only mode the server exposes two
tools:

- `read_cypher` — execute one read-only Cypher statement (argument name: `statement`)
- `get_schema` — inferred schema of the memory graph

## Run it by hand

```sh
relate serve --database data/memory.rl --mcp stdio --read-only
```

## Claude Code

```sh
claude mcp add onefilebrain -- relate serve --database /ABS/PATH/data/memory.rl --mcp stdio --read-only
```

## Example questions an agent can answer through MCP

```cypher
-- What is true now about the database?
MATCH (f:Fact)-[:ABOUT]->(e:Entity {id: 'database'})
WHERE f.predicate = 'engine' AND f.valid_to IS NULL
RETURN f.value

-- Why was it changed? (rationale chain + provenance)
MATCH (f:Fact {id: 'f16'})-[:DEPENDS_ON]->(d:Fact)
RETURN d.statement

-- What would be affected if the EU-segment fact were wrong?
MATCH (d:Fact)-[:DEPENDS_ON*1..]->(f:Fact {id: 'f05'})
RETURN DISTINCT d.id, d.value
```

Because the server is read-only and the memory is one file, handing an
agent this MCP config *is* handing it the project's memory — the third
surface (after the Python API and the browser WASM demo) reading the
identical graph.
