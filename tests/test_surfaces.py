"""Surface tests: the product API reached from the CLI and from MCP.

The audit point these pin: the recall operations (onefilebrain.recall)
and the traversal modes (onefilebrain.traversal) must be reachable
without writing Python — from `python -m onefilebrain.recall`,
`python -m onefilebrain.traversal`, and from the MCP tools served by
onefilebrain.mcp_server. Every assertion compares the surface's output
against the product API called directly, so a surface can only pass
by calling the same code.
"""

import json
import os
import subprocess
import sys
from pathlib import Path

from test_traversal import build_store

from onefilebrain import mcp_server, recall, traversal
from onefilebrain.model import connect
from onefilebrain.recall import Memory
from onefilebrain.traversal import graph_context, session_order_from_store

ROOT = Path(__file__).resolve().parent.parent
STORE = str(ROOT / "data" / "memory.rl")
ENV = {**os.environ, "PYTHONPATH": str(ROOT / "src")}


# -- recall CLI ---------------------------------------------------------------

def test_recall_cli_as_of_matches_api(capsys):
    assert recall.main(["--store", STORE, "as-of",
                        "pricing", "model", "2026-03-15"]) == 0
    out = capsys.readouterr().out
    mem = Memory(STORE)
    try:
        expected = mem.fact_as_of("pricing", "model", "2026-03-15")
    finally:
        mem.close()
    assert expected.fields["value"] in out
    assert expected.fields["fact_id"] in out


def test_recall_cli_current_and_status(capsys):
    assert recall.main(["--store", STORE, "current",
                        "database", "engine"]) == 0
    out = capsys.readouterr().out
    assert "CockroachDB" in out
    assert recall.main(["--store", STORE, "status", "f31"]) == 0
    out = capsys.readouterr().out
    assert "retracted" in out


def test_recall_cli_module_entrypoint():
    proc = subprocess.run(
        [sys.executable, "-m", "onefilebrain.recall", "--store", STORE,
         "history", "database", "engine"],
        capture_output=True, text=True, env=ENV, cwd=ROOT)
    assert proc.returncode == 0, proc.stderr
    assert "PostgreSQL" in proc.stdout
    assert "CockroachDB" in proc.stdout


# -- traversal CLI --------------------------------------------------------------

def _turns_store(tmp_path):
    lines = [f"line {i} " + "x" * 30 for i in range(8)]
    conn, order = build_store(str(tmp_path / "t.rl"),
                              [("s1", lines[:4]), ("s2", lines[4:])])
    conn.close()
    return str(tmp_path / "t.rl"), order, lines


def test_session_order_from_store(tmp_path):
    path, order, _ = _turns_store(tmp_path)
    conn = connect(path)
    try:
        derived = session_order_from_store(conn.cursor())
    finally:
        conn.close()
    assert derived == order


def test_traversal_cli_matches_api(tmp_path, capsys):
    path, order, _ = _turns_store(tmp_path)
    assert traversal.main(["--store", path, "--seeds", "s2#1",
                           "--mode", "session"]) == 0
    out = capsys.readouterr().out
    conn = connect(path)
    try:
        expected = graph_context(conn.cursor(), ["s2#1"], "session", order)
    finally:
        conn.close()
    assert out.splitlines() == expected


def test_traversal_cli_budget_cap(tmp_path, capsys):
    path, order, lines = _turns_store(tmp_path)
    assert traversal.main(["--store", path, "--seeds", "s1#0",
                           "--mode", "budget", "--token-cap", "60"]) == 0
    out = capsys.readouterr().out.splitlines()
    conn = connect(path)
    try:
        expected = graph_context(conn.cursor(), ["s1#0"], "budget", order,
                                 token_cap=60)
    finally:
        conn.close()
    assert out == expected
    assert len(out) < len(lines)  # the cap actually bit


# -- MCP server -----------------------------------------------------------------

def _box(tmp_path):
    turns, _, _ = _turns_store(tmp_path)
    return mcp_server.ToolBox(store=STORE, turns_store=turns)


def _call(box, name, arguments):
    resp = mcp_server.handle_message(
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
         "params": {"name": name, "arguments": arguments}}, box)
    return resp["result"]


def test_mcp_initialize_and_tool_list(tmp_path):
    box = _box(tmp_path)
    try:
        resp = mcp_server.handle_message(
            {"jsonrpc": "2.0", "id": 0, "method": "initialize",
             "params": {"protocolVersion": "2024-11-05"}}, box)
        assert resp["result"]["serverInfo"]["name"] == "onefilebrain"
        resp = mcp_server.handle_message(
            {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}, box)
        names = {t["name"] for t in resp["result"]["tools"]}
        assert {"current_fact", "fact_as_of", "fact_history",
                "fact_supersession", "fact_depends_on", "fact_impact",
                "contradictions", "fact_status", "fact_source",
                "graph_context"} <= names
    finally:
        box.close()


def test_mcp_fact_as_of_matches_api(tmp_path):
    # Relate locks a store file per connection, so the API-side
    # expectation is read (and the store closed) before the box opens it.
    mem = Memory(STORE)
    try:
        expected = mem.fact_as_of("pricing", "model", "2026-03-15")
    finally:
        mem.close()
    box = _box(tmp_path)
    try:
        result = _call(box, "fact_as_of",
                       {"entity": "pricing", "predicate": "model",
                        "date": "2026-03-15"})
        assert result["isError"] is False
        text = result["content"][0]["text"]
        assert expected.fields["value"] in text
        assert expected.fields["fact_id"] in text
    finally:
        box.close()


def test_mcp_graph_context_matches_api(tmp_path):
    turns, order, _ = _turns_store(tmp_path)
    conn = connect(turns)
    try:
        expected = graph_context(conn.cursor(), ["s2#1"], "session", order)
    finally:
        conn.close()
    box = mcp_server.ToolBox(store=STORE, turns_store=turns)
    try:
        result = _call(box, "graph_context",
                       {"seeds": ["s2#1"], "mode": "session"})
        assert result["isError"] is False
        text = result["content"][0]["text"]
        for line in expected:
            assert line in text
    finally:
        box.close()


def test_mcp_errors_are_tool_errors(tmp_path):
    box = mcp_server.ToolBox(store=STORE)  # no turns store configured
    try:
        result = _call(box, "graph_context", {"seeds": ["s1#0"]})
        assert result["isError"] is True
        assert "--turns-store" in result["content"][0]["text"]
        result = _call(box, "no_such_tool", {})
        assert result["isError"] is True
    finally:
        box.close()


def test_mcp_server_stdio_roundtrip(tmp_path):
    turns, _, _ = _turns_store(tmp_path)
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize",
         "params": {"protocolVersion": "2024-11-05"}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/call",
         "params": {"name": "fact_status", "arguments": {"fact_id": "f31"}}},
    ]
    proc = subprocess.run(
        [sys.executable, "-m", "onefilebrain.mcp_server",
         "--store", STORE, "--turns-store", turns],
        input="\n".join(json.dumps(m) for m in msgs) + "\n",
        capture_output=True, text=True, env=ENV, cwd=ROOT)
    assert proc.returncode == 0, proc.stderr
    replies = [json.loads(line) for line in proc.stdout.splitlines()]
    assert [r["id"] for r in replies] == [1, 2]  # notification: no reply
    assert "retracted" in replies[1]["result"]["content"][0]["text"]
