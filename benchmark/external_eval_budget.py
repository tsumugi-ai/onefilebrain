"""External benchmark: LongMemEval (third-party authored) — graph vs flat.

Protocol: benchmark/EXTERNAL.md, committed before this runner was
first executed. In short: LongMemEval `longmemeval_s` used as-is;
subset = every 5th instance by file order (N=100); all conditions
built from the same turns; flat = this repo's BM25 top-5; graph = a
Relate store of the same turns (Turn/Session nodes, IN_SESSION /
NEXT / NEXT_SESSION edges) with the same BM25 seeds expanded by
traversal (window +/-2 turns, or whole session). Scoring is
deterministic answer-evidence recall (see EXTERNAL.md) — no LLM.

Usage:
    python benchmark/external_eval_budget.py --data /path/to/longmemeval_s.json \
        [--out benchmark/external_results_budget.md] [--workdir DIR]

Run B of EXTERNAL-ADDENDUM-SCALEUP-2026-12-11.md: adds the
graph-budget condition (traversal admitted under a 3,000-token
cap, priority and accounting fixed in the addendum before this
runner was written).
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from onefilebrain.baseline import FlatMemory          # noqa: E402
from onefilebrain.model import connect, rows          # noqa: E402
from onefilebrain.tokens import estimate_tokens       # noqa: E402

PINNED_SHA256 = "08d8dad4be43ee2049a22ff5674eb86725d0ce5ff434cde2627e5e8e7e117894"
STRIDE = 5

_PUNCT = re.compile(r"[^a-z0-9 ]+")
_DIGIT_COMMA = re.compile(r"(?<=\d),(?=\d)")


def normalize(text):
    t = str(text).lower()
    t = _DIGIT_COMMA.sub("", t)
    t = _PUNCT.sub(" ", t)
    return " ".join(t.split())


def answer_key(answer):
    t = normalize(answer)
    for art in ("the ", "a ", "an "):
        if t.startswith(art):
            return t[len(art):]
    return t


def turn_lines(instance):
    """[(turn_uid, session_index, turn_index, line_text)] in order."""
    out = []
    for si, session in enumerate(instance["haystack_sessions"]):
        date = instance["haystack_dates"][si]
        sid = instance["haystack_session_ids"][si]
        for ti, turn in enumerate(session):
            line = f"[{date}] {turn['role']}: {turn['content']}"
            out.append((f"{sid}#{ti}", si, ti, line))
    return out


def build_flat(instance):
    turns = turn_lines(instance)
    facts = []
    for uid, si, ti, line in turns:
        # FlatMemory renders "[date] statement"; split our line back
        # into its parts so the baseline sees the identical text.
        date, rest = line[1:].split("] ", 1)
        facts.append({"id": uid, "date": date, "statement": rest})
    return FlatMemory(facts, people={}), turns


def build_store(instance, path):
    if os.path.exists(path):
        os.remove(path)
    conn = connect(path)
    cur = conn.cursor()
    turns = turn_lines(instance)
    for si, session in enumerate(instance["haystack_sessions"]):
        sid = instance["haystack_session_ids"][si]
        rows(cur, "CREATE (n:Session {id:$id, n:$n, date:$date})",
             {"id": sid, "n": si, "date": instance["haystack_dates"][si]})
        if si:
            rows(cur, "MATCH (a:Session {id:$a}), (b:Session {id:$b}) "
                      "CREATE (a)-[:NEXT_SESSION]->(b)",
                 {"a": instance["haystack_session_ids"][si - 1], "b": sid})
    line_by_uid = {}
    for uid, si, ti, line in turns:
        sid = instance["haystack_session_ids"][si]
        rows(cur, "CREATE (n:Turn {uid:$uid, n:$n, line:$line})",
             {"uid": uid, "n": ti, "line": line})
        rows(cur, "MATCH (t:Turn {uid:$uid}), (s:Session {id:$sid}) "
                  "CREATE (t)-[:IN_SESSION]->(s)", {"uid": uid, "sid": sid})
        line_by_uid[uid] = line
    for si, session in enumerate(instance["haystack_sessions"]):
        sid = instance["haystack_session_ids"][si]
        for ti in range(len(session) - 1):
            rows(cur, "MATCH (a:Turn {uid:$a}), (b:Turn {uid:$b}) "
                      "CREATE (a)-[:NEXT]->(b)",
                 {"a": f"{sid}#{ti}", "b": f"{sid}#{ti + 1}"})
    return conn, line_by_uid


def graph_context(cur, seed_uids, mode):
    """Expand seed turns by traversal; return ordered unique lines."""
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
        return (sid_order[sid], int(ti))
    return [line for _, line in sorted(picked.items(), key=order_key)]


BUDGET_CAP = 3000


def budget_lines(cur, seed_uids, cap=BUDGET_CAP):
    """graph-budget context, exactly as pre-registered in
    EXTERNAL-ADDENDUM-SCALEUP-2026-12-11.md: seeds first (BM25
    rank order), then the seed sessions' remaining turns by
    distance from the nearest seed (ties: session order, turn
    index); a turn is admitted only if the joined chronological
    context stays within cap under estimate_tokens."""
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
        return (sid_order[sid], int(ti))

    admitted = []

    def fits(uid):
        trial = sorted(admitted + [uid], key=order_key)
        return estimate_tokens("\n".join(line_by_uid[u] for u in trial)) <= cap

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
            cands.append((dist, sid_order[sid], ti, uid))
    for _, _, _, uid in sorted(cands):
        if fits(uid):
            admitted.append(uid)
    return [line_by_uid[u] for u in sorted(admitted, key=order_key)]


sid_order = {}


def score_instance(instance, workdir):
    global sid_order
    sid_order = {sid: i for i, sid in enumerate(instance["haystack_session_ids"])}
    flat, turns = build_flat(instance)
    retrieved = flat.retrieve(instance["question"], k=5)
    flat_ctx = flat.context_text(retrieved)
    seed_uids = [uid for uid, _, _ in retrieved]

    store = os.path.join(workdir, f"ext_{instance['question_id']}.rl")
    conn, _ = build_store(instance, store)
    cur = conn.cursor()
    win_lines = graph_context(cur, seed_uids, "window")
    ses_lines = graph_context(cur, seed_uids, "session")
    bud_lines = budget_lines(cur, seed_uids)
    conn.close()
    os.remove(store)

    key = answer_key(instance["answer"])
    def hit(ctx):
        return bool(key) and key in normalize(ctx)
    win_ctx = "\n".join(win_lines)
    ses_ctx = "\n".join(ses_lines)
    bud_ctx = "\n".join(bud_lines)
    return {
        "id": instance["question_id"], "type": instance["question_type"],
        "question": instance["question"], "answer": instance["answer"],
        "flat_ok": hit(flat_ctx), "win_ok": hit(win_ctx), "ses_ok": hit(ses_ctx),
        "bud_ok": hit(bud_ctx),
        "flat_tokens": estimate_tokens(flat_ctx),
        "win_tokens": estimate_tokens(win_ctx),
        "ses_tokens": estimate_tokens(ses_ctx),
        "bud_tokens": estimate_tokens(bud_ctx),
        "n_turns": len(turns),
    }


def render(results, dsha):
    n = len(results)
    tot = {k: sum(1 for r in results if r[k]) for k in ("flat_ok", "win_ok", "ses_ok", "bud_ok")}
    tok = {k: sum(r[k] for r in results) for k in ("flat_tokens", "win_tokens", "ses_tokens", "bud_tokens")}
    types = []
    seen = []
    for r in results:
        if r["type"] not in seen:
            seen.append(r["type"])
    for t in seen:
        rs = [r for r in results if r["type"] == t]
        types.append((t, len(rs), sum(1 for r in rs if r["flat_ok"]),
                      sum(1 for r in rs if r["win_ok"]), sum(1 for r in rs if r["ses_ok"]),
                      sum(1 for r in rs if r["bud_ok"])))
    lines = [
        "# External benchmark results — LongMemEval, graph-budget run (third-party authored)",
        "",
        "Protocol: `benchmark/EXTERNAL.md` as amended by `benchmark/EXTERNAL-ADDENDUM-N100.md` and `benchmark/EXTERNAL-ADDENDUM-SCALEUP-2026-12-11.md` (all committed before this run).",
        f"Data file SHA-256 verified: `{dsha}`",
        "",
        "Dataset: **LongMemEval** (`longmemeval_s`, Wu et al., ICLR 2025),",
        "used as-is; subset = every 5th instance by file order, N = 100.",
        "Metric: deterministic **answer-evidence recall** — the gold answer",
        "string appears in the context the condition hands to a model.",
        "Not the official LLM-judge accuracy; not comparable to published",
        "LongMemEval scores. Context tokens: ceil(chars/4), as everywhere",
        "in this repo.",
        "",
        "## Totals",
        "",
        "| condition | answer found | total context tokens | avg tokens / question |",
        "|---|---|---|---|",
        f"| flat (BM25 top-5 turns) | {tot['flat_ok']}/{n} | {tok['flat_tokens']} | {tok['flat_tokens']/n:.1f} |",
        f"| graph-window (seeds + NEXT +/-2) | {tot['win_ok']}/{n} | {tok['win_tokens']} | {tok['win_tokens']/n:.1f} |",
        f"| graph-session (seeds + whole session) | {tot['ses_ok']}/{n} | {tok['ses_tokens']} | {tok['ses_tokens']/n:.1f} |",
        f"| graph-budget (seeds + session, cap 3,000 tok) | {tot['bud_ok']}/{n} | {tok['bud_tokens']} | {tok['bud_tokens']/n:.1f} |",
        "",
        "## By question type",
        "",
        "| type | n | flat | graph-window | graph-session | graph-budget |",
        "|---|---|---|---|---|---|",
    ]
    for t, cnt, f, w, s, b in types:
        lines.append(f"| {t} | {cnt} | {f} | {w} | {s} | {b} |")
    lines += ["", "## Per instance", "",
              "| id | type | flat | graph-window | graph-session | graph-budget | flat tok | win tok | ses tok | bud tok |",
              "|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['id']} | {r['type']} | {'OK' if r['flat_ok'] else 'MISS'} "
                     f"| {'OK' if r['win_ok'] else 'MISS'} | {'OK' if r['ses_ok'] else 'MISS'} "
                     f"| {'OK' if r['bud_ok'] else 'MISS'} "
                     f"| {r['flat_tokens']} | {r['win_tokens']} | {r['ses_tokens']} | {r['bud_tokens']} |")
    for label, key_ in (("flat", "flat_ok"), ("graph-window", "win_ok"),
                        ("graph-session", "ses_ok"), ("graph-budget", "bud_ok")):
        lines += ["", f"## Misses — {label}", ""]
        miss = [r for r in results if not r[key_]]
        if not miss:
            lines.append("None.")
        for r in miss:
            lines.append(f"- {r['id']} ({r['type']}): {r['question']} "
                         f"-> gold: {r['answer']!r}")
    lines.append("")
    return "\n".join(lines), tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default="benchmark/external_results_budget.md")
    ap.add_argument("--workdir", default=None)
    args = ap.parse_args()

    raw = open(args.data, "rb").read()
    dsha = hashlib.sha256(raw).hexdigest()
    if dsha != PINNED_SHA256:
        print(f"REFUSING TO RUN: data file hash {dsha} != pinned {PINNED_SHA256}",
              file=sys.stderr)
        return 2
    data = json.loads(raw)
    subset = [data[i] for i in range(0, len(data), STRIDE)]
    workdir = args.workdir or "/tmp/ofb-external"
    os.makedirs(workdir, exist_ok=True)
    results = [score_instance(inst, workdir) for inst in subset]
    md, tot = render(results, dsha)
    with open(args.out, "w") as fh:
        fh.write(md)
    print(f"instances: {len(results)}  type mix: {dict(Counter(r['type'] for r in results))}")
    print(f"flat {tot['flat_ok']}/{len(results)}  graph-window {tot['win_ok']}/{len(results)}"
          f"  graph-session {tot['ses_ok']}/{len(results)}  graph-budget {tot['bud_ok']}/{len(results)}")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
