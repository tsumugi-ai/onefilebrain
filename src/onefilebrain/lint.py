"""Memory lint — a one-command integrity report for a OneFileBrain store.

A memory that cannot audit itself will eventually lie to its agent.
`lint` scores a store on the three failure modes this project
measures, using only traversals over the graph itself:

1. **Open contradictions** — CONTRADICTS pairs whose validity windows
   still overlap with both sides current. A contradiction that a
   later correction closed is history; one that is still open is a
   live lie the next recall can trip over.
2. **Staleness load** — the share of facts whose windows have been
   closed by supersession. Not a defect by itself (history is the
   point), but it is exactly the mass a flat memory cannot
   distinguish from current truth, so it is reported, not hidden.
3. **Orphaned provenance / rationale** — facts with no RECORDED_IN
   episode (no provenance), and facts that participate in no
   DEPENDS_ON / SUPERSEDES / CONTRADICTS edge at all (isolated:
   nothing explains them and they explain nothing).

The integrity score is a weighted, fully printed formula — no hidden
constants:

    score = 100 x (0.40 x contradiction-free rate
                 + 0.30 x provenance coverage
                 + 0.30 x rationale linkage)

where contradiction-free rate is 1 when there are no open
contradiction groups (and drops by group share otherwise).

Usage:
    python -m onefilebrain.lint data/memory.rl [data/real_memory.rl ...]
"""

import argparse
import sys

from .model import connect, rows


def _count(cur, q, params=None):
    r = rows(cur, q, params or {})
    return r[0]["n"] if r else 0


def lint_store(path):
    conn = connect(path)
    cur = conn.cursor()
    try:
        total = _count(cur, "MATCH (f:Fact) RETURN count(f) AS n")
        current = _count(cur, "MATCH (f:Fact) WHERE f.valid_to IS NULL RETURN count(f) AS n")
        closed = total - current

        # Open contradictions: a CONTRADICTS pair where BOTH facts are
        # still current (neither side closed by supersession/retraction).
        open_pairs = rows(cur,
                          "MATCH (a:Fact)-[:CONTRADICTS]-(b:Fact) "
                          "WHERE a.valid_to IS NULL AND b.valid_to IS NULL AND id(a) < id(b) "
                          "RETURN a.id AS a, b.id AS b, a.conflict_group AS g")
        open_groups = {r["g"] for r in open_pairs if r["g"]}
        total_groups = _count(cur,
                              "MATCH (f:Fact) WHERE f.conflict_group IS NOT NULL "
                              "RETURN count(DISTINCT f.conflict_group) AS n")

        no_prov = _count(cur,
                         "MATCH (f:Fact) WHERE NOT (f)-[:RECORDED_IN]->(:Episode) "
                         "RETURN count(f) AS n")
        isolated = _count(cur,
                          "MATCH (f:Fact) WHERE NOT (f)-[:DEPENDS_ON]-() "
                          "AND NOT (f)-[:SUPERSEDES]-() AND NOT (f)-[:CONTRADICTS]-() "
                          "RETURN count(f) AS n")

        contra_free = 1.0 if total_groups == 0 else 1.0 - (len(open_groups) / total_groups)
        prov_cov = 1.0 if total == 0 else 1.0 - (no_prov / total)
        linkage = 1.0 if total == 0 else 1.0 - (isolated / total)
        score = 100.0 * (0.40 * contra_free + 0.30 * prov_cov + 0.30 * linkage)

        return {
            "path": path, "facts": total, "current": current, "closed": closed,
            "staleness_rate": (closed / total) if total else 0.0,
            "open_contradictions": len(open_pairs), "open_groups": len(open_groups),
            "conflict_groups": total_groups,
            "no_provenance": no_prov, "isolated": isolated,
            "contradiction_free_rate": contra_free,
            "provenance_coverage": prov_cov, "rationale_linkage": linkage,
            "score": score,
        }
    finally:
        conn.close()


def verdict(r):
    """One-line, judge-readable verdict. Rules, applied in order:
    any open contradiction is a live lie -> FAIL; missing provenance
    -> WARN; otherwise PASS. Staleness load is context, never a
    failure: history is the point of the store."""
    if r["open_contradictions"]:
        head = (f"FAIL — {r['open_contradictions']} open contradiction pair(s): "
                "this memory currently asserts both sides of a conflict")
    elif r["no_provenance"]:
        head = (f"WARN — no open contradictions, but {r['no_provenance']} fact(s) "
                "have no recording episode and cannot be traced")
    else:
        head = ("PASS — no open contradictions; every fact carries provenance")
    return (f"{head}. {r['staleness_rate']:.1%} of the store is closed history "
            "a flat memory would still quote as current truth.")


def format_report(r):
    return "\n".join([
        f"## {r['path']}",
        "",
        f"**Verdict: {verdict(r)}**",
        "",
        f"- Facts: **{r['facts']}** ({r['current']} current, {r['closed']} closed by supersession)",
        f"- Staleness load: **{r['staleness_rate']:.1%}** of facts are closed history "
        f"(a flat memory cannot tell these from current truth)",
        f"- Open contradictions: **{r['open_contradictions']}** pair(s) in "
        f"{r['open_groups']} unresolved group(s), of {r['conflict_groups']} conflict group(s) total",
        f"- Orphaned provenance: **{r['no_provenance']}** fact(s) with no recording episode",
        f"- Isolated facts: **{r['isolated']}** fact(s) in no DEPENDS_ON / SUPERSEDES / CONTRADICTS edge",
        f"- **Memory integrity score: {r['score']:.1f} / 100** "
        f"(= 100 x [0.40 x {r['contradiction_free_rate']:.2f} contradiction-free"
        f" + 0.30 x {r['provenance_coverage']:.2f} provenance coverage"
        f" + 0.30 x {r['rationale_linkage']:.2f} rationale linkage])",
        "",
    ])


def main(argv=None):
    ap = argparse.ArgumentParser(prog="onefilebrain.lint")
    ap.add_argument("stores", nargs="+", help="Relate store file(s) to lint")
    ap.add_argument("--out", default=None, help="also write the report to this Markdown file")
    args = ap.parse_args(argv)

    reports = [lint_store(path) for path in args.stores]
    parts = ["# Memory lint — integrity report", "",
             "One command: `python -m onefilebrain.lint data/memory.rl data/real_memory.rl`.",
             "Metrics are defined in `src/onefilebrain/lint.py`; the score formula is printed in full.", "",
             "| store | facts | current | staleness load | open contradictions | no provenance | isolated | **score** |",
             "|---|---|---|---|---|---|---|---|"]
    for r in reports:
        parts.append(
            f"| {r['path']} | {r['facts']} | {r['current']} | {r['staleness_rate']:.1%} | "
            f"{r['open_contradictions']} | {r['no_provenance']} | {r['isolated']} | "
            f"**{r['score']:.1f} / 100** |")
    parts.append("")
    for r in reports:
        parts.append(format_report(r))
    text = "\n".join(parts)
    print(text)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
