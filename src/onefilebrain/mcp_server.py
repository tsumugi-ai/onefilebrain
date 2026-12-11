"""OneFileBrain's own MCP server: the product API as MCP tools.

Relate's built-in MCP server (see mcp/README.md) exposes the generic
`read_cypher` surface — powerful, but the caller has to know the schema
and write the queries. This server exposes the *product* operations
instead: the recall operations of `onefilebrain.recall` (current /
as-of / history / supersession / depends-on / impact / contradictions /
status / source) and the traversal modes of `onefilebrain.traversal`
(window / session / budget) as named MCP tools with typed arguments.
Every handler is a thin call into those modules; the server holds no
query or traversal logic of its own, so what an agent gets over MCP is
exactly what the benchmarks measure.

Transport: MCP over stdio, newline-delimited JSON-RPC 2.0, implemented
with the standard library only (no extra dependency). Read-only: no
tool mutates a store.

Run it:

    python -m onefilebrain.mcp_server --store data/memory.rl \
        [--turns-store path/to/turns.rl]

`--store` is a Fact store (data/memory.rl, data/real_memory.rl, ...);
`--turns-store` is a Turn/Session store for the graph_context tool.
"""

import argparse
import json
import sys

from .model import connect
from .recall import Memory
from .traversal import graph_context, session_order_from_store

PROTOCOL_VERSION = "2024-11-05"
SERVER_INFO = {"name": "onefilebrain", "version": "0.1.0"}


def _schema(properties, required):
    return {"type": "object", "properties": properties, "required": required}


_STR = {"type": "string"}

TOOLS = [
    {
        "name": "current_fact",
        "description": "The fact about (entity, predicate) that is valid now.",
        "inputSchema": _schema(
            {"entity": _STR, "predicate": _STR}, ["entity", "predicate"]),
    },
    {
        "name": "fact_as_of",
        "description": "Bi-temporal recall: the fact about (entity, "
                       "predicate) that was valid on the given date "
                       "(YYYY-MM-DD).",
        "inputSchema": _schema(
            {"entity": _STR, "predicate": _STR, "date": _STR},
            ["entity", "predicate", "date"]),
    },
    {
        "name": "fact_history",
        "description": "Full supersession chain for (entity, predicate), "
                       "newest first.",
        "inputSchema": _schema(
            {"entity": _STR, "predicate": _STR}, ["entity", "predicate"]),
    },
    {
        "name": "fact_supersession",
        "description": "Current fact for (entity, predicate), what it "
                       "superseded, and the recorded reason.",
        "inputSchema": _schema(
            {"entity": _STR, "predicate": _STR}, ["entity", "predicate"]),
    },
    {
        "name": "fact_depends_on",
        "description": "Facts the given fact was based on (direct, or "
                       "the full transitive closure).",
        "inputSchema": _schema(
            {"fact_id": _STR,
             "transitive": {"type": "boolean", "default": False}},
            ["fact_id"]),
    },
    {
        "name": "fact_impact",
        "description": "Everything that transitively depends on a fact: "
                       "what breaks if it changes.",
        "inputSchema": _schema({"fact_id": _STR}, ["fact_id"]),
    },
    {
        "name": "contradictions",
        "description": "Contradiction pairs in the memory. With `date`, "
                       "only pairs whose conflict was open on that date.",
        "inputSchema": _schema(
            {"date": {"type": "string",
                      "description": "optional YYYY-MM-DD"}}, []),
    },
    {
        "name": "fact_status",
        "description": "Is this fact current, superseded, or retracted "
                       "— and by what?",
        "inputSchema": _schema({"fact_id": _STR}, ["fact_id"]),
    },
    {
        "name": "fact_source",
        "description": "Provenance of one fact: its source note, the "
                       "episode that recorded it, and the agent that ran "
                       "that episode.",
        "inputSchema": _schema({"fact_id": _STR}, ["fact_id"]),
    },
    {
        "name": "graph_context",
        "description": "Traversal expansion over the Turn/Session store: "
                       "expand seed turns by a +/-2 turn window, by their "
                       "whole sessions, or by sessions admitted under a "
                       "hard token cap (modes: window / session / budget).",
        "inputSchema": _schema(
            {"seeds": {"type": "array", "items": _STR,
                       "description": "seed turn uids, e.g. ['s1#3']"},
             "mode": {"type": "string",
                      "enum": ["window", "session", "budget"],
                      "default": "session"},
             "token_cap": {"type": "integer",
                           "description": "cap for mode=budget "
                                          "(default 3000)"}},
            ["seeds"]),
    },
]

_FACT_TOOLS = {t["name"] for t in TOOLS} - {"graph_context"}


class ToolBox:
    """Opened stores + tool dispatch. Handlers call the product API
    (recall.Memory / traversal.graph_context) and nothing else."""

    def __init__(self, store=None, turns_store=None):
        self._mem = Memory(store) if store else None
        self._turns_conn = None
        self._turns_cur = None
        self._turns_order = None
        if turns_store:
            self._turns_conn = connect(turns_store)
            self._turns_cur = self._turns_conn.cursor()
            self._turns_order = session_order_from_store(self._turns_cur)

    def close(self):
        if self._mem:
            self._mem.close()
        if self._turns_conn:
            self._turns_conn.close()

    # -- result rendering ---------------------------------------------------
    @staticmethod
    def _answer_text(ans):
        parts = []
        if ans.context_text:
            parts.append(ans.context_text)
        elif ans.fields:
            parts.append("(no matching fact)")
        else:
            parts.append("(no matching fact)")
        if ans.paths:
            parts.append("proof: " + " | ".join(
                " -> ".join(p) for p in ans.paths if p))
        parts.append(f"context: {ans.context_tokens} tokens")
        return "\n".join(parts)

    # -- dispatch -------------------------------------------------------------
    def call(self, name, args):
        """Run one tool; return its text result. Raises ValueError for
        an unknown tool or an unconfigured store."""
        args = args or {}
        if name == "graph_context":
            if self._turns_cur is None:
                raise ValueError(
                    "graph_context needs a Turn/Session store: restart "
                    "the server with --turns-store")
            lines = graph_context(
                self._turns_cur, list(args.get("seeds") or []),
                args.get("mode", "session"), self._turns_order,
                token_cap=args.get("token_cap"))
            return "\n".join(lines) + \
                f"\n[{args.get('mode', 'session')}] {len(lines)} turns"
        if name not in _FACT_TOOLS:
            raise ValueError(f"unknown tool: {name}")
        if self._mem is None:
            raise ValueError(
                f"{name} needs a Fact store: restart the server "
                "with --store")
        mem = self._mem
        if name == "current_fact":
            ans = mem.current_fact(args["entity"], args["predicate"])
        elif name == "fact_as_of":
            ans = mem.fact_as_of(args["entity"], args["predicate"],
                                 args["date"])
        elif name == "fact_history":
            ans = mem.history(args["entity"], args["predicate"])
        elif name == "fact_supersession":
            ans = mem.supersession(args["entity"], args["predicate"])
        elif name == "fact_depends_on":
            ans = mem.depends_on(args["fact_id"],
                                 transitive=bool(args.get("transitive")))
        elif name == "fact_impact":
            ans = mem.impact(args["fact_id"])
        elif name == "contradictions":
            ans = mem.contradictions(args.get("date"))
        elif name == "fact_status":
            ans = mem.fact_status(args["fact_id"])
        elif name == "fact_source":
            ans = mem.fact_source(args["fact_id"])
        return self._answer_text(ans)


def handle_message(msg, box):
    """One JSON-RPC message in -> response dict out (None for
    notifications). Pure dispatch: no I/O, so tests drive this
    directly."""
    method = msg.get("method")
    mid = msg.get("id")
    if method == "initialize":
        params = msg.get("params") or {}
        version = params.get("protocolVersion") or PROTOCOL_VERSION
        return {"jsonrpc": "2.0", "id": mid, "result": {
            "protocolVersion": version,
            "capabilities": {"tools": {}},
            "serverInfo": SERVER_INFO}}
    if method == "ping":
        return {"jsonrpc": "2.0", "id": mid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": mid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = msg.get("params") or {}
        name = params.get("name")
        try:
            text = box.call(name, params.get("arguments"))
            result = {"content": [{"type": "text", "text": text}],
                      "isError": False}
        except Exception as exc:  # surfaced to the client as a tool error
            result = {"content": [{"type": "text",
                                   "text": f"{type(exc).__name__}: {exc}"}],
                      "isError": True}
        return {"jsonrpc": "2.0", "id": mid, "result": result}
    if mid is None:
        return None  # unknown notification: ignore
    return {"jsonrpc": "2.0", "id": mid,
            "error": {"code": -32601, "message": f"method not found: {method}"}}


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="onefilebrain.mcp_server",
        description="Serve the OneFileBrain product API as MCP tools "
                    "over stdio.")
    ap.add_argument("--store", default=None,
                    help="path to a Fact .rl store (recall tools)")
    ap.add_argument("--turns-store", default=None,
                    help="path to a Turn/Session .rl store "
                         "(graph_context tool)")
    args = ap.parse_args(argv)
    if not args.store and not args.turns_store:
        ap.error("give at least one of --store / --turns-store")

    box = ToolBox(store=args.store, turns_store=args.turns_store)
    try:
        for line in sys.stdin:
            line = line.strip()
            if not line:
                continue
            try:
                msg = json.loads(line)
            except json.JSONDecodeError:
                continue
            resp = handle_message(msg, box)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()
    finally:
        box.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
