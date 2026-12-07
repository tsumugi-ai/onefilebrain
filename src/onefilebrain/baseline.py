"""The respected baseline: flat text memory + BM25 retrieval.

This is how agent memory is usually built today: every fact becomes a
line of text in a notes file / vector-store chunk, and recall = retrieve
the top-k most similar chunks and hand them to the model. The baseline
gets the *same* underlying facts as the graph (same statements, same
dates) — the only difference is the storage/retrieval structure, which
is exactly the variable under test.

BM25 is implemented from scratch (Okapi BM25, k1=1.5, b=0.75) over the
statement text. No embeddings, no LLM: deterministic and reproducible.
"""

import math
import re
from collections import Counter

from . import world

_TOKEN = re.compile(r"[a-z0-9%]+")


def tokenize(text):
    return _TOKEN.findall(text.lower())


class FlatMemory:
    def __init__(self, facts=None, people=None):
        facts = facts if facts is not None else world.FACTS
        if people is None:
            people = {p["id"]: p["name"] for p in world.PEOPLE}
        self.docs = []  # (fact_id, line_text)
        for f in facts:
            line = f"[{f['date']}] {f['statement']}"
            if f.get("decided_by"):
                line += f" (Decided by {people[f['decided_by']]}.)"
            if f.get("source"):
                # Facts that carry a source note (the real-world suite)
                # expose it to the baseline too — same information,
                # different structure. Lantern facts have no "source"
                # key, so suite-1 lines are byte-identical to before.
                line += f" (Source: {f['source']}. Recorded in session {f['episode']}.)"
            self.docs.append((f["id"], line))
        self._index()

    def _index(self):
        self.doc_tokens = [tokenize(t) for _, t in self.docs]
        self.avgdl = sum(len(t) for t in self.doc_tokens) / max(1, len(self.doc_tokens))
        df = Counter()
        for toks in self.doc_tokens:
            for tok in set(toks):
                df[tok] += 1
        n = len(self.doc_tokens)
        self.idf = {t: math.log(1 + (n - c + 0.5) / (c + 0.5)) for t, c in df.items()}
        self.tf = [Counter(t) for t in self.doc_tokens]

    def retrieve(self, query, k=5):
        """Top-k (fact_id, line, score), best first."""
        q = tokenize(query)
        scores = []
        for i, toks in enumerate(self.doc_tokens):
            dl = len(toks) or 1
            s = 0.0
            for term in q:
                if term not in self.idf:
                    continue
                f = self.tf[i].get(term, 0)
                if f:
                    s += self.idf[term] * (f * 2.5) / (f + 1.5 * (1 - 0.75 + 0.75 * dl / self.avgdl))
            scores.append((s, i))
        scores.sort(key=lambda x: (-x[0], x[1]))
        return [(self.docs[i][0], self.docs[i][1], s) for s, i in scores[:k] if s > 0]

    def context_text(self, retrieved):
        return "\n".join(line for _, line, _ in retrieved)

    def answer(self, question_text, candidates_by_field, k=5):
        """Extract an answer from the retrieved context.

        candidates_by_field: {field: {"candidates": [[match, canonical], ...],
        "multi": bool}}. Single field: scan lines in rank order; the first
        line containing a match decides (earliest match position in that
        line wins) and yields its canonical value. Multi field: the answer
        set is every canonical whose match appears anywhere in the
        retrieved lines.
        """
        retrieved = self.retrieve(question_text, k=k)
        fields = {}
        for field_name, spec in candidates_by_field.items():
            pairs = spec["candidates"]
            if spec.get("multi"):
                joined = "\n".join(line.lower() for _, line, _ in retrieved)
                fields[field_name] = sorted({canon for match, canon in pairs
                                             if match.lower() in joined})
                continue
            value = None
            for _, line, _ in retrieved:
                low = line.lower()
                hits = [(low.find(m.lower()), canon) for m, canon in pairs
                        if m.lower() in low]
                if hits:
                    hits.sort()
                    value = hits[0][1]
                    break
            fields[field_name] = value
        return fields, retrieved
