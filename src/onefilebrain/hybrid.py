"""Hybrid entry point: natural language in, graph-verified answer out.

Pipeline (all local, no external services):

1. **Paraphrase / expansion** — the question is expanded by
   deterministic rules into several query variants (the original, a
   keyword-only form, and synonym-expanded forms from a small built-in
   lexicon). Honest label: this is rule-based expansion, not an LLM
   paraphraser.
2. **Vector candidate retrieval** — facts are embedded as TF-IDF
   vectors over statement + value + predicate (sparse vectors, hashed
   token counts weighted by inverse document frequency) and the top
   candidates are ranked by cosine similarity against the expanded
   query variants. This stage is deliberately naive: it finds
   *plausible* facts, including stale ones — exactly like any
   embedding search over a notes pile.
3. **Graph verification** — every candidate is checked against the
   graph: is it current (``valid_to IS NULL``), or superseded /
   retracted? The answer is then composed **only** from
   graph-verified current facts for the entity + predicate the
   candidates point at, and the proof path (fact -> episode) is
   attached. When retrieval's top candidate disagrees with the graph's
   current fact, the graph wins and the disagreement is reported —
   retrieval proposes, the graph disposes.

That last step is the point: an embedding search alone would happily
return the superseded PostgreSQL fact for "what database now?",
because the old fact's text matches the question just as well. The
graph is what knows it is no longer true.
"""
from __future__ import annotations

import argparse
import math
import re
import sys
from collections import Counter, defaultdict

from .baseline import tokenize
from .model import rows
from .recall import Memory

STOP = set(
    "what which who whom whose when where why how is are was were do does did "
    "the a an of to in on for and or now current currently project lantern "
    "does it its as at by from with most recent latest".split()
)


def _norm(tok: str) -> str:
    """Light suffix stemming, local to this module (the sealed
    baseline's tokenizer is deliberately untouched): 'hosted' and
    'hosting' should find the 'hosting' facts."""
    if tok.startswith("authent"):
        return "auth"
    for suf in ("ing", "ed", "es"):
        if tok.endswith(suf) and len(tok) - len(suf) >= 3:
            return tok[: -len(suf)]
    if tok.endswith("s") and len(tok) >= 4:
        return tok[:-1]
    return tok


def _tokens(text: str):
    return [_norm(t) for t in tokenize(text)]

SYNONYMS = {
    "database": ["db", "engine", "store"],
    "db": ["database", "engine"],
    "engine": ["database"],
    "price": ["pricing", "cost", "fee"],
    "pricing": ["price", "cost", "fee", "charge"],
    "cost": ["pricing", "price"],
    "host": ["hosting", "deploy", "deployment"],
    "hosting": ["host", "deploy", "deployment"],
    "deploy": ["hosting", "deployment"],
    "login": ["auth", "authentication", "sign-in"],
    "auth": ["login", "authentication"],
    "authentication": ["auth", "login"],
    "chief": ["ceo", "executive"],
    "ceo": ["chief", "executive"],
    "version": ["release"],
    "release": ["version"],
    "winner": ["won", "champion"],
    "won": ["winner", "champion"],
    "champion": ["winner"],
    "leader": ["prime", "minister", "president", "monarch", "chancellor"],
    "use": ["uses", "used", "using"],
    "uses": ["use", "used"],
    "max": ["maximum"],
    "maximum": ["max"],
}


def expand(question: str) -> list[str]:
    """Rule-based paraphrase expansion: original, keyword-only, and
    synonym-expanded variants."""
    toks = _tokens(question)
    keywords = [t for t in toks if t not in STOP]
    variants = [question, " ".join(keywords)]
    expanded = list(keywords)
    for t in keywords:
        expanded.extend(SYNONYMS.get(t, []))
    variants.append(" ".join(expanded))
    seen, out = set(), []
    for v in variants:
        if v and v not in seen:
            seen.add(v)
            out.append(v)
    return out


class TfidfIndex:
    """Sparse TF-IDF vectors over the fact corpus (statement + value
    + predicate). Cosine similarity, top-k retrieval."""

    def __init__(self, facts):
        self.facts = facts
        self.df = Counter()
        self.doc_tokens = {}
        for f in facts:
            toks = _tokens(f"{f['statement']} {f['value']} {f['predicate']}")
            self.doc_tokens[f["id"]] = Counter(toks)
            for t in set(toks):
                self.df[t] += 1
        n = max(len(facts), 1)
        self.idf = {t: math.log((n + 1) / (c + 1)) + 1.0 for t, c in self.df.items()}

    def _vec(self, counter):
        return {t: c * self.idf.get(t, 1.0) for t, c in counter.items()}

    def _cosine(self, qv, fid):
        qn = math.sqrt(sum(x * x for x in qv.values())) or 1.0
        dv = self._vec(self.doc_tokens[fid])
        dn = math.sqrt(sum(x * x for x in dv.values())) or 1.0
        return sum(qv.get(t, 0.0) * w for t, w in dv.items()) / (qn * dn)

    def score_fact(self, fid, variants):
        return sum(self._cosine(self._vec(Counter(_tokens(v))), fid) for v in variants)

    def search(self, variants, k=6):
        scores = defaultdict(float)
        for v in variants:
            qv = self._vec(Counter(_tokens(v)))
            for f in self.facts:
                c = self._cosine(qv, f["id"])
                if c > 0:
                    scores[f["id"]] += c
        ranked = sorted(scores.items(), key=lambda kv: -kv[1])
        by_id = {f["id"]: f for f in self.facts}
        return [(by_id[fid], round(s, 4)) for fid, s in ranked[:k]]


def hybrid_answer(mem: Memory, facts, index: TfidfIndex, question: str):
    variants = expand(question)
    candidates = index.search(variants, k=10)
    if not candidates:
        return {"question": question, "variants": variants, "candidates": [],
                "verified": None, "overruled": []}
    # Candidates nominate (entity, predicate) slots. Verify EVERY
    # nominated slot in the graph, then rank the *verified current
    # facts* against the question: retrieval proposes slots, the graph
    # disposes values, and the final pick is the verified fact that
    # actually matches what was asked.
    by_id = {f["id"]: f for f in facts}
    entity_names = {f["entity"]: f.get("entity_name") or f["entity"]
                    for f in facts}
    slots = {}
    for f, s in candidates:
        key = (f["entity"], f["predicate"])
        if key not in slots:
            slots[key] = {"score": s, "n": 0}
        slots[key]["n"] += 1
    content = set()
    for v in variants:
        content.update(t for t in _tokens(v) if t not in STOP)
    best = None
    for (entity, predicate), slot in slots.items():
        current = mem.current_fact(entity, predicate)
        if not current.fields:
            continue
        fid = current.fields["fact_id"]
        # Ranking: one combined evidence score, then tie-breaks.
        # The three coverage signals measure different things:
        # 1. predicate coverage — does the slot's own predicate match
        #    the question's terms? (max_discount vs approved_discount:
        #    a correction *about* the cap talks about it more than the
        #    cap fact does, but it is not the cap.)
        # 2. fact coverage — how many distinct content tokens of the
        #    question does the verified fact contain? A short
        #    off-topic fact sharing one rare token must not outrank
        #    the fact that covers the whole question.
        # 3. entity coverage — does the question name the entity
        #    itself? Matched against the entity's *name*, not its id,
        #    so acronym entities ("ipl") are not penalised for being
        #    spelled out in the question ("Indian Premier League").
        # Tie-breaks, in order: predicate coverage, fact coverage,
        # nominations (the slot's whole supersession chain pointing
        # here outranks one incidental match), the slot's best
        # candidate score, the verified fact's own cosine score.
        # This ranking was revised once, by error analysis on the
        # (unsealed) hybrid evaluation — the four cases and the
        # reasoning are written up in benchmark/hybrid_results.md.
        pred_coverage = len(content & set(_tokens(predicate)))
        coverage = len(content & set(index.doc_tokens.get(fid, {})))
        entity_coverage = len(content & set(_tokens(entity_names[entity])))
        vscore = index.score_fact(fid, variants)
        rank = (pred_coverage + coverage + entity_coverage,
                pred_coverage, coverage, slot["n"], slot["score"], vscore)
        if best is None or rank > best[0]:
            path = next((p for p in current.paths if fid in p),
                        current.paths[0] if current.paths else [])
            best = (rank, {
                "fact_id": fid,
                "value": current.fields.get("value"),
                "statement": by_id.get(fid, {}).get("statement"),
                "decided_by": current.fields.get("decided_by"),
                "episode": current.fields.get("episode"),
                "agent": current.fields.get("agent"),
                "path": path,
                "context_tokens": current.context_tokens,
            })
    verified = best[1] if best else None
    overruled = []
    for f, s in candidates:
        status = mem.fact_status(f["id"]).fields.get("status")
        if status != "current":
            overruled.append({"fact_id": f["id"], "value": f["value"],
                              "status": status, "score": s})
    return {"question": question, "variants": variants,
            "candidates": [{"fact_id": f["id"], "value": f["value"], "score": s}
                           for f, s in candidates],
            "verified": verified, "overruled": overruled}


def load_facts(mem: Memory):
    return rows(mem.cur,
                "MATCH (f:Fact)-[:ABOUT]->(e:Entity) "
                "RETURN f.id AS id, f.predicate AS predicate, f.value AS value, "
                "f.statement AS statement, e.id AS entity, e.name AS entity_name")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", default="data/memory.rl")
    ap.add_argument("question")
    args = ap.parse_args()
    mem = Memory(args.store)
    facts = load_facts(mem)
    index = TfidfIndex(facts)
    res = hybrid_answer(mem, facts, index, args.question)
    print(f"Q: {res['question']}")
    print(f"paraphrase variants: {res['variants']}")
    print("vector candidates (retrieval proposes):")
    for c in res["candidates"]:
        print(f"  {c['fact_id']}  score={c['score']}  value={c['value']}")
    if res["verified"]:
        v = res["verified"]
        print(f"graph-verified answer: {v['value']}  ({v['fact_id']})")
        print(f"  statement: {v['statement']}")
        print(f"  proof path: {' -> '.join(v['path'])}   context: {v['context_tokens']} tokens")
    else:
        print("graph-verified answer: (none — no current fact for the nominated slot)")
    for o in res["overruled"]:
        print(f"  retrieval overruled: {o['fact_id']} '{o['value']}' is {o['status']} "
              f"(candidate score {o['score']}) — not used")
    mem.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
