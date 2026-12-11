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

## The product tools — OneFileBrain's own MCP server

The server above is Relate's generic surface: the caller writes the
Cypher. OneFileBrain also ships its own MCP server that exposes the
**product API as named tools** — the recall operations of
`onefilebrain.recall` and the traversal modes of
`onefilebrain.traversal`, each handler a thin call into those modules
(standard-library stdio JSON-RPC, no extra dependency, read-only):

```sh
python -m onefilebrain.mcp_server --store data/memory.rl --turns-store turns.rl
```

```json
{
  "mcpServers": {
    "onefilebrain-api": {
      "command": "python",
      "args": ["-m", "onefilebrain.mcp_server",
               "--store", "/ABS/PATH/data/memory.rl",
               "--turns-store", "/ABS/PATH/turns.rl"]
    }
  }
}
```

Tools over `--store` (a Fact store): `current_fact`, `fact_as_of`,
`fact_history`, `fact_supersession`, `fact_depends_on`, `fact_impact`,
`contradictions`, `fact_status`, `fact_source`. Over `--turns-store`
(a Turn/Session store): `graph_context` with `mode` = `window` /
`session` / `budget` and an optional `token_cap` — the same traversal
the external benchmark's graph conditions run. Either store flag may
be omitted; tools for the missing store answer with a tool error
saying which flag to add. Covered by `tests/test_surfaces.py`, which
asserts the tools' outputs equal the product API called directly.
