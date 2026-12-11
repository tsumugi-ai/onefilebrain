"""Traversal expansion over a Turn/Session Relate store.

This is the product API behind the graph conditions of the external
(LongMemEval) benchmark: BM25 seed turns are expanded by walking the
store — a +/-2 turn window over NEXT edges, the seeds' whole sessions
over IN_SESSION edges, or the whole sessions admitted under a hard
token budget. The benchmark runners hold no traversal logic of their
own; they call `graph_context` here, so what is measured externally
is exactly what ships.

Ordering is chronological: sessions by their position in
`session_order` (session id -> index), turns by index within the
session. All modes are deterministic.
"""

from .model import rows
from .tokens import estimate_tokens

DEFAULT_TOKEN_CAP = 3000


def graph_context(cur, seed_uids, mode, session_order, token_cap=None):
    """Expand seed turns by traversal; return ordered unique lines.

    Modes:
      "window"  — seeds plus turns within NEXT +/-2 of a seed.
      "session" — seeds plus every turn in a seed's session.
      "budget"  — session expansion admitted under a token cap
                  (see budgeted_graph_context); token_cap defaults
                  to DEFAULT_TOKEN_CAP.
    """
    if mode == "budget":
        cap = DEFAULT_TOKEN_CAP if token_cap is None else token_cap
        return budgeted_graph_context(cur, seed_uids, session_order,
                                      token_cap=cap)
    picked = {}
    for uid in seed_uids:
        if mode == "window":
            found = rows(cur,
                         "MATCH (t:Turn {uid:$uid}) "
                         "OPTIONAL MATCH (t)-[:NEXT*1..2]->(a:Turn) "
                         "OPTIONAL MATCH (t)<-[:NEXT*1..2]-(b:Turn) "
                         "RETURN t.uid AS u, t.line AS line, "
                         "a.uid AS au, a.line AS aline, "
                         "b.uid AS bu, b.line AS bline", {"uid": uid})
            for r in found:
                picked[r["u"]] = r["line"]
                if r["au"]:
                    picked[r["au"]] = r["aline"]
                if r["bu"]:
                    picked[r["bu"]] = r["bline"]
        else:  # session
            # NOTE: the chained pattern's two IN_SESSION edges must be
            # distinct relationships, so the seed turn itself is NOT
            # matched as `o` — fetch the seed's own line explicitly.
            seed = rows(cur, "MATCH (t:Turn {uid:$uid}) "
                             "RETURN t.line AS line", {"uid": uid})
            if seed:
                picked[uid] = seed[0]["line"]
            found = rows(cur,
                         "MATCH (t:Turn {uid:$uid})-[:IN_SESSION]->(s:Session)"
                         "<-[:IN_SESSION]-(o:Turn) "
                         "RETURN o.uid AS u, o.line AS line", {"uid": uid})
            for r in found:
                picked[r["u"]] = r["line"]

    def order_key(item):
        uid = item[0]
        sid, ti = uid.rsplit("#", 1)
        return (session_order[sid], int(ti))

    return [line for _, line in sorted(picked.items(), key=order_key)]


def budgeted_graph_context(cur, seed_uids, session_order,
                           token_cap=DEFAULT_TOKEN_CAP):
    """Session expansion under a hard token cap.

    Admission order: the seeds first (in the caller's seed order),
    then the seed sessions' remaining turns by distance from the
    nearest seed (ties: session order, then turn index). A turn is
    admitted only if the joined chronological context stays within
    `token_cap` under estimate_tokens; the returned context therefore
    never exceeds the cap. With a cap large enough to admit every
    turn of the seed sessions, the result equals mode="session".
    """
    line_by_uid = {}
    sess_turns = {}
    seed_tis = {}
    for uid in seed_uids:
        sid, ti = uid.rsplit("#", 1)
        seed_tis.setdefault(sid, []).append(int(ti))
    for sid in seed_tis:
        found = rows(cur, "MATCH (s:Session {id:$sid})<-[:IN_SESSION]-(o:Turn) "
                          "RETURN o.uid AS u, o.line AS line", {"sid": sid})
        for r in found:
            line_by_uid[r["u"]] = r["line"]
            s2, t2 = r["u"].rsplit("#", 1)
            sess_turns.setdefault(s2, []).append((int(t2), r["u"]))

    def order_key(uid):
        sid, ti = uid.rsplit("#", 1)
        return (session_order[sid], int(ti))

    admitted = []

    def fits(uid):
        trial = sorted(admitted + [uid], key=order_key)
        return estimate_tokens("\n".join(line_by_uid[u] for u in trial)) <= token_cap

    seed_set = set(seed_uids)
    for uid in seed_uids:
        if uid in line_by_uid and fits(uid):
            admitted.append(uid)
    cands = []
    for sid, turns in sess_turns.items():
        for ti, uid in turns:
            if uid in seed_set:
                continue
            dist = min(abs(ti - st) for st in seed_tis[sid])
            cands.append((dist, session_order[sid], ti, uid))
    for _, _, _, uid in sorted(cands):
        if fits(uid):
            admitted.append(uid)
    return [line_by_uid[u] for u in sorted(admitted, key=order_key)]


def session_order_from_store(cur):
    """Derive the session_order mapping (session id -> index) from a
    Turn/Session store itself: the Session nodes' `n` property, falling
    back to the order the store returns them in. This is the same
    mapping the benchmark runners build from the dataset; deriving it
    from the store is what lets the CLI / MCP surfaces call
    graph_context without a dataset at hand."""
    found = rows(cur, "MATCH (s:Session) RETURN s.id AS id, s.n AS n")
    found.sort(key=lambda r: (r["n"] is None,
                              r["n"] if r["n"] is not None else 0))
    return {r["id"]: i for i, r in enumerate(found)}


# -- CLI surface ------------------------------------------------------------
# `python -m onefilebrain.traversal --store turns.rl --seeds s1#3,s1#7
#   --mode budget [--token-cap 3000]`
# A thin call into graph_context above; the CLI holds no traversal
# logic of its own.

def main(argv=None):
    import argparse
    import sys

    from .model import connect

    ap = argparse.ArgumentParser(
        prog="onefilebrain.traversal",
        description="Expand seed turns over a Turn/Session Relate store "
                    "with the product traversal modes.")
    ap.add_argument("--store", required=True,
                    help="path to a Turn/Session .rl store")
    ap.add_argument("--seeds", required=True,
                    help="comma-separated seed turn uids, e.g. s1#3,s1#7")
    ap.add_argument("--mode", choices=["window", "session", "budget"],
                    default="session")
    ap.add_argument("--token-cap", type=int, default=None,
                    help="hard token cap for --mode budget "
                         f"(default {DEFAULT_TOKEN_CAP})")
    args = ap.parse_args(argv)

    conn = connect(args.store)
    try:
        cur = conn.cursor()
        order = session_order_from_store(cur)
        seeds = [s.strip() for s in args.seeds.split(",") if s.strip()]
        lines = graph_context(cur, seeds, args.mode, order,
                              token_cap=args.token_cap)
    finally:
        conn.close()
    for line in lines:
        print(line)
    print(f"[{args.mode}] {len(lines)} turns · "
          f"{estimate_tokens(chr(10).join(lines))} tokens", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
