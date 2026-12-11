"""Unit tests for the product traversal API (onefilebrain.traversal).

The budgeted mode is the product form of the external benchmark's
graph-budget condition: session expansion admitted under a hard
token cap. These tests pin the cap, the admission priority
(nearest-to-seed first), determinism, and the exact consistency
condition with the uncapped session mode.
"""

from onefilebrain.model import connect, rows
from onefilebrain.tokens import estimate_tokens
from onefilebrain.traversal import budgeted_graph_context, graph_context


def build_store(path, sessions):
    """sessions: [(session_id, [line, ...]), ...] -> (conn, session_order)."""
    conn = connect(path)
    cur = conn.cursor()
    order = {}
    for si, (sid, lines) in enumerate(sessions):
        order[sid] = si
        rows(cur, "CREATE (n:Session {id:$id, n:$n, date:$date})",
             {"id": sid, "n": si, "date": "2023/05/20"})
        if si:
            rows(cur, "MATCH (a:Session {id:$a}), (b:Session {id:$b}) "
                      "CREATE (a)-[:NEXT_SESSION]->(b)",
                 {"a": sessions[si - 1][0], "b": sid})
        for ti, line in enumerate(lines):
            rows(cur, "CREATE (n:Turn {uid:$uid, n:$n, line:$line})",
                 {"uid": f"{sid}#{ti}", "n": ti, "line": line})
            rows(cur, "MATCH (t:Turn {uid:$uid}), (s:Session {id:$sid}) "
                      "CREATE (t)-[:IN_SESSION]->(s)",
                 {"uid": f"{sid}#{ti}", "sid": sid})
        for ti in range(len(lines) - 1):
            rows(cur, "MATCH (a:Turn {uid:$a}), (b:Turn {uid:$b}) "
                      "CREATE (a)-[:NEXT]->(b)",
                 {"a": f"{sid}#{ti}", "b": f"{sid}#{ti + 1}"})
    return conn, order


def _line(tag, n=40):
    """A line of exactly n characters."""
    base = f"turn {tag} "
    return (base + "x" * n)[:n]


def test_budget_respects_cap(tmp_path):
    lines = [_line(i) for i in range(12)]
    conn, order = build_store(str(tmp_path / "t.rl"), [("s1", lines)])
    cur = conn.cursor()
    out = graph_context(cur, ["s1#5"], "budget", order, token_cap=100)
    conn.close()
    assert out  # the seed itself fits
    assert estimate_tokens("\n".join(out)) <= 100
    assert len(out) < len(lines)  # the cap actually cut something


def test_budget_default_cap_is_3000(tmp_path):
    lines = [_line(i, n=400) for i in range(40)]  # 100 tok per line
    conn, order = build_store(str(tmp_path / "t.rl"), [("s1", lines)])
    cur = conn.cursor()
    out = budgeted_graph_context(cur, ["s1#0"], order)
    conn.close()
    assert estimate_tokens("\n".join(out)) <= 3000
    assert len(out) < len(lines)


def test_budget_admits_nearest_to_seed_first(tmp_path):
    # Each line is exactly 40 chars: k joined lines cost
    # ceil((41k - 1) / 4) tokens, so cap 31 admits exactly 3 lines.
    lines = [_line(i) for i in range(9)]
    conn, order = build_store(str(tmp_path / "t.rl"), [("s1", lines)])
    cur = conn.cursor()
    out = graph_context(cur, ["s1#5"], "budget", order, token_cap=31)
    conn.close()
    # Seed (#5) plus its two distance-1 neighbours, chronological.
    assert out == [lines[4], lines[5], lines[6]]


def test_budget_is_deterministic(tmp_path):
    lines = [_line(i) for i in range(10)]
    conn, order = build_store(str(tmp_path / "t.rl"),
                              [("s1", lines[:5]), ("s2", lines[5:])])
    cur = conn.cursor()
    a = graph_context(cur, ["s1#2", "s2#1"], "budget", order, token_cap=100)
    b = graph_context(cur, ["s1#2", "s2#1"], "budget", order, token_cap=100)
    conn.close()
    assert a == b


def test_budget_with_generous_cap_matches_session_mode(tmp_path):
    s1 = [_line(f"a{i}") for i in range(4)]
    s2 = [_line(f"b{i}") for i in range(3)]
    conn, order = build_store(str(tmp_path / "t.rl"),
                              [("s1", s1), ("s2", s2)])
    cur = conn.cursor()
    seeds = ["s2#1", "s1#0"]
    ses = graph_context(cur, seeds, "session", order)
    bud = graph_context(cur, seeds, "budget", order, token_cap=10 ** 9)
    conn.close()
    assert bud == ses
    assert bud == s1 + s2  # every turn of both seed sessions, in order
