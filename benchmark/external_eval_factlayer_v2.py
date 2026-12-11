"""External benchmark: the FACT LAYER itself on LongMemEval - v2.

Protocol: benchmark/EXTERNAL-ADDENDUM-FACTLAYER-V2-2026-12-12.md,
written before this runner was executed and before any v2
result was seen. This is a mechanism demonstration, not a
benchmark condition: it runs OneFileBrain's bi-temporal fact
layer - deterministic rule extraction, a real .rl store per
instance, SUPERSEDES chains, Memory.fact_as_of - on the same
third-party exam the traversal conditions used, and reports
what the mechanism does there, hit counts included, exactly
as measured. No win/loss claim is registered or made.

v2 changes ONLY the two deterministic front ends, as
pre-registered in the v2 addendum: the extractor's pattern
library and the question router are broadened (v1 patterns
kept verbatim, additions written from the dataset's question
types and generic statement forms - not from per-instance
gold answers). The store build, the query path, the
statement layer and the scoring are byte-for-byte the v1
runner's; the fact-stmt route is the built-in control and is
expected to reproduce v1's numbers exactly.

Routes:
  fact-typed : deterministic question -> (entity, predicate);
               Memory.fact_as_of(question_date), or
               Memory.history for past-marked questions.
  fact-stmt  : BM25 (repo's FlatMemory) over the extracted
               statement facts read back out of the store.

Scoring is the repo's external-benchmark metric, unchanged:
answer_key(gold) must appear in the normalized context
(external_eval.normalize / answer_key). Not the official
LLM-judge accuracy.

Usage:
    python benchmark/external_eval_factlayer_v2.py \
        --data /path/to/longmemeval_s.json \
        [--out benchmark/external_results_factlayer_v2.md] [--workdir DIR]
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
sys.path.insert(0, HERE)

from external_eval import normalize, answer_key, PINNED_SHA256  # noqa: E402
from onefilebrain.baseline import FlatMemory                    # noqa: E402
from onefilebrain.model import connect, rows                    # noqa: E402
from onefilebrain.recall import Memory                          # noqa: E402
from onefilebrain.tokens import estimate_tokens                 # noqa: E402

NAMED_CASES = ("852ce960", "6a1eabeb", "830ce83f")


# ================================================================
# Extractor — v1 rules ported from factlayer-proto/extract.py,
# kept verbatim, plus the v2 additions registered in the v2
# addendum (adverb/contraction variants, person and kinship
# forms of the same predicates, race-context best times, and
# new same-shape user attributes). (Prototype docstring
# retained below.)
# ================================================================
"""Deterministic rule-based fact extractor for LongMemEval haystacks.

Mines USER turns only (a memory extractor records what the user stated;
assistant turns are advice noise that also parrot user facts — excluding
them is a deliberate, documented limitation of this prototype).

Two layers:
  * typed facts   — regex patterns over user sentences producing
                    (entity, predicate, value, valid_from=session date).
                    Same (entity, predicate) facts form a supersession
                    chain ordered by session date: each fact's valid_to
                    is the next fact's valid_from.
  * statement facts — every user sentence (>= 30 chars, deduped) as a
                    fact with predicate "stated", value = the sentence.
                    No supersession (no shared attribute key).

No LLM, no embeddings, no tuning against the gold answers: the pattern
set below was written from the question *types*, not from per-instance
answers.
"""

# ---------------------------------------------------------------- dates

def parse_date(s):
    """'2023/05/23 (Tue) 13:01' -> '2023-05-23'"""
    return s[:10].replace("/", "-")


# ------------------------------------------------------- sentence split

_SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'])")

def sentences(text):
    text = " ".join(str(text).split())
    if not text:
        return []
    return [s.strip() for s in _SENT_SPLIT.split(text) if s.strip()]


# ------------------------------------------------------------ value cut

_CUT = re.compile(r"\s+(?:and|but|so|because|since|while|which|that)\s+|[,;]\s*")
def clean_value(v, max_words=6):
    v = _CUT.split(v.strip().strip(" ."), 1)[0].strip()
    words = v.split()
    if len(words) > max_words:
        v = " ".join(words[:max_words])
    while True:
        w = v.rsplit(" ", 1)
        if len(w) == 2 and w[1].lower() in ("again", "now", "recently", "currently"):
            v = w[0]
        else:
            break
    return v.strip(" .")


# ------------------------------------------------------------- patterns
# Each rule: (predicate, regex, value_group, entity)
# entity: "user" or ("person", group_index_of_name)

_NAME = r"([A-Z][a-z]{1,20})"
_BAD_NAMES = {
    "The", "This", "That", "It", "She", "He", "We", "They", "My", "In",
    "On", "At", "But", "And", "So", "If", "When", "What", "How", "Why",
    "Can", "Could", "Would", "Thanks", "By", "Speaking", "Miami",
}

RULES = [
    # --- self residence
    ("residence", re.compile(r"\bI (?:just )?(?:moved|relocated) (?:back )?to (.+?)(?:[.!?]|$)"), 1, "user"),
    ("residence", re.compile(r"\bI (?:currently )?(?:live|am living|reside) in (.+?)(?:[.!?]|$)"), 1, "user"),
    ("residence", re.compile(r"\bI'?m based in (.+?)(?:[.!?]|$)"), 1, "user"),
    # --- person residence
    ("residence", re.compile(r"\b" + _NAME + r" (?:actually )?(?:just )?(?:moved|relocated) (?:back )?to (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("residence", re.compile(r"\b" + _NAME + r" lives in (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    # --- employer / job
    ("employer", re.compile(r"\bI (?:work|am working) (?:at|for) (.+?)(?:[.!?]|$)"), 1, "user"),
    ("employer", re.compile(r"\bI started (?:working|a new job) at (.+?)(?:[.!?]|$)"), 1, "user"),
    ("employer", re.compile(r"\bI got (?:a|the) job at (.+?)(?:[.!?]|$)"), 1, "user"),
    ("job_title", re.compile(r"\bI work as an? (.+?)(?:[.!?]|$)"), 1, "user"),
    # --- pets
    ("pet_dog_name", re.compile(r"\bmy dog (?:is )?(?:named|called) " + _NAME), 1, "user"),
    ("pet_cat_name", re.compile(r"\bmy cat (?:is )?(?:named|called) " + _NAME), 1, "user"),
    ("pet_dog_name", re.compile(r"\bI have a dog named " + _NAME), 1, "user"),
    ("pet_cat_name", re.compile(r"\bI have a cat named " + _NAME), 1, "user"),
    # --- car
    ("car", re.compile(r"\bI drive an? (.+?)(?:[.!?]|$)"), 1, "user"),
    ("car", re.compile(r"\bmy car is an? (.+?)(?:[.!?]|$)"), 1, "user"),
    # --- personal best time (value = the time token itself)
    ("personal_best_time", re.compile(r"\bpersonal best (?:time )?(?:of |is |was )?(\d{1,2}:\d{2}(?::\d{2})?)"), 1, "user"),
    # --- mortgage pre-approval
    ("mortgage_preapproval", re.compile(r"\bpre-approved for (\$[\d,]+)"), 1, "user"),
    ("mortgage_preapproval", re.compile(r"\bpre-approval (?:amount )?(?:of|for) (\$[\d,]+)"), 1, "user"),
    # --- salary
    ("salary", re.compile(r"\bI (?:make|earn) (\$[\d,]+(?:\.\d+)?[kK]?)"), 1, "user"),
]

# ---------------------------------------------------------------
# v2 additions (pre-registered in EXTERNAL-ADDENDUM-FACTLAYER-
# V2-2026-12-12.md). Same rule shape as v1. Kinship rules use
# the ("person", group) entity form: the captured kinship noun
# itself, lowercased, becomes the entity id.
# ---------------------------------------------------------------

_KIN = r"(sister|brother|mother|father|mom|dad|friend|wife|husband|son|daughter)"

RULES += [
    # --- residence: contraction / adverb variants (user)
    ("residence", re.compile(r"\bI(?:'ve| have) (?:just )?moved (?:back )?to (.+?)(?:[.!?]|$)"), 1, "user"),
    ("residence", re.compile(r"\bI'?m (?:currently |now )?living in (.+?)(?:[.!?]|$)"), 1, "user"),
    ("residence", re.compile(r"\bI (?:now|currently) (?:live|reside) in (.+?)(?:[.!?]|$)"), 1, "user"),
    # --- residence: person variants
    ("residence", re.compile(r"\b" + _NAME + r" (?:has|have) (?:just )?moved (?:back )?to (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("residence", re.compile(r"\b" + _NAME + r" is (?:currently |now )?living in (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("residence", re.compile(r"\b" + _NAME + r" (?:now )?lives in (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("residence", re.compile(r"\b" + _NAME + r" is based in (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    # --- residence: kinship subjects (entity = the kinship noun)
    ("residence", re.compile(r"\bmy " + _KIN + r" (?:actually )?(?:just )?(?:moved|relocated) (?:back )?to (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("residence", re.compile(r"\bmy " + _KIN + r" (?:now )?lives in (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("residence", re.compile(r"\bmy " + _KIN + r" is (?:currently |now )?living in (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    # --- employer: user variants
    ("employer", re.compile(r"\bI (?:now|currently) work (?:at|for) (.+?)(?:[.!?]|$)"), 1, "user"),
    ("employer", re.compile(r"\bI'?m working (?:at|for) (.+?)(?:[.!?]|$)"), 1, "user"),
    ("employer", re.compile(r"\bI started at (.+?)(?:[.!?]|$)"), 1, "user"),
    ("employer", re.compile(r"\bI(?:'m| am) employed (?:at|by) (.+?)(?:[.!?]|$)"), 1, "user"),
    ("employer", re.compile(r"\bI got hired (?:at|by) (.+?)(?:[.!?]|$)"), 1, "user"),
    ("employer", re.compile(r"\bI (?:accepted|took) (?:a|the) (?:job|position|role) at (.+?)(?:[.!?]|$)"), 1, "user"),
    # --- employer: person forms
    ("employer", re.compile(r"\b" + _NAME + r" works (?:at|for) (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("employer", re.compile(r"\b" + _NAME + r" (?:started working|got a job) at (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("employer", re.compile(r"\b" + _NAME + r" is employed (?:at|by) (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    # --- job title: user variants
    ("job_title", re.compile(r"\bI(?:'m| am) (?:now )?working as an? (.+?)(?:[.!?]|$)"), 1, "user"),
    ("job_title", re.compile(r"\bmy (?:job title|current role|role|position) is (?:an? |the )?(.+?)(?:[.!?]|$)"), 1, "user"),
    ("job_title", re.compile(r"\bI (?:was|got) promoted to (?:an? |the )?(.+?)(?:[.!?]|$)"), 1, "user"),
    # --- job title: person forms
    ("job_title", re.compile(r"\b" + _NAME + r" works as an? (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    ("job_title", re.compile(r"\b" + _NAME + r" is working as an? (.+?)(?:[.!?]|$)"), 2, ("person", 1)),
    # --- salary: variants
    ("salary", re.compile(r"\bmy salary is (\$[\d,]+(?:\.\d+)?[kK]?)"), 1, "user"),
    ("salary", re.compile(r"\bI (?:now|currently) (?:make|earn) (\$[\d,]+(?:\.\d+)?[kK]?)"), 1, "user"),
    ("salary", re.compile(r"\bI got a raise to (\$[\d,]+(?:\.\d+)?[kK]?)"), 1, "user"),
    # --- car: variants
    ("car", re.compile(r"\bmy new car is (?:an? )?(.+?)(?:[.!?]|$)"), 1, "user"),
    ("car", re.compile(r"\bI (?:just )?(?:bought|purchased|got) an? ((?:19|20)\d{2} .+?)(?:[.!?]|$)"), 1, "user"),
    # --- pets: variants
    ("pet_dog_name", re.compile(r"\bmy dog'?s name is " + _NAME), 1, "user"),
    ("pet_cat_name", re.compile(r"\bmy cat'?s name is " + _NAME), 1, "user"),
    ("pet_dog_name", re.compile(r"\bI (?:adopted|rescued|got) a dog named " + _NAME), 1, "user"),
    ("pet_cat_name", re.compile(r"\bI (?:adopted|rescued|got) a cat named " + _NAME), 1, "user"),
    # --- mortgage pre-approval: variants
    ("mortgage_preapproval", re.compile(r"\bpre-?approved for (?:up to )?(\$[\d,]+)"), 1, "user"),
    ("mortgage_preapproval", re.compile(r"\bpre-approval (?:amount )?(?:is|was) (\$[\d,]+)"), 1, "user"),
    # --- hometown (new predicate)
    ("hometown", re.compile(r"\bI(?:'m| am) originally from (.+?)(?:[.!?]|$)"), 1, "user"),
    ("hometown", re.compile(r"\bI grew up in (.+?)(?:[.!?]|$)"), 1, "user"),
    ("hometown", re.compile(r"\bmy hometown is (.+?)(?:[.!?]|$)"), 1, "user"),
    # --- university (new predicate)
    ("university", re.compile(r"\bI (?:went to|studied at|graduated from|attended) (.+?)(?:[.!?]|$)"), 1, "user"),
    # --- degree (new predicate)
    ("degree", re.compile(r"\bI majored in (.+?)(?:[.!?]|$)"), 1, "user"),
    ("degree", re.compile(r"\bI (?:have|got|earned) an? (?:bachelor'?s |master'?s |undergraduate |graduate )?degree in (.+?)(?:[.!?]|$)"), 1, "user"),
    ("degree", re.compile(r"\bmy major (?:is|was) (?:in )?(.+?)(?:[.!?]|$)"), 1, "user"),
    # --- spouse name (new predicate)
    ("spouse_name", re.compile(r"\bmy (?:wife|husband|spouse|partner)'?s name is " + _NAME), 1, "user"),
    ("spouse_name", re.compile(r"\bmy (?:wife|husband) is (?:named|called) " + _NAME), 1, "user"),
    ("spouse_name", re.compile(r"\bI(?:'m| am) married to " + _NAME), 1, "user"),
    # --- child names (new predicates)
    ("son_name", re.compile(r"\bmy son'?s name is " + _NAME), 1, "user"),
    ("son_name", re.compile(r"\bmy son is (?:named|called) " + _NAME), 1, "user"),
    ("daughter_name", re.compile(r"\bmy daughter'?s name is " + _NAME), 1, "user"),
    ("daughter_name", re.compile(r"\bmy daughter is (?:named|called) " + _NAME), 1, "user"),
    # --- allergy (new predicate)
    ("allergy", re.compile(r"\bI(?:'m| am) allergic to (.+?)(?:[.!?]|$)"), 1, "user"),
    ("allergy", re.compile(r"\bI have an? (?:allergy|allergies) to (.+?)(?:[.!?]|$)"), 1, "user"),
    # --- age (new predicate; value exempt from clean_value)
    ("age", re.compile(r"\bI(?:'m| am) (\d{2}) years old"), 1, "user"),
    ("age", re.compile(r"\bI (?:just )?turned (\d{2})\b"), 1, "user"),
    # --- birthday (new predicate; value exempt from clean_value)
    ("birthday", re.compile(r"\bmy birthday is ([A-Z][a-z]+ \d{1,2}(?:st|nd|rd|th)?(?:,? \d{4})?)"), 1, "user"),
    ("birthday", re.compile(r"\bI was born on ([A-Z][a-z]+ \d{1,2}(?:st|nd|rd|th)?(?:,? \d{4})?)"), 1, "user"),
]


_TIME_TOKEN = re.compile(r"\b(\d{1,2}:\d{2}(?::\d{2})?)\b")

def extract_typed_from_sentence(sent):
    """Yield (entity, predicate, value, rule_idx) for one sentence."""
    out = []
    low = sent.lower()
    # v1: "personal best" + a time token. v2 adds the race-context
    # "best time" / "fastest time" phrasings (same predicate).
    if ("personal best" in low
            or (("best time" in low or "fastest time" in low)
                and any(k in low for k in ("5k", "10k", "marathon",
                                           "race", " run", "running")))):
        m = _TIME_TOKEN.search(sent)
        if m:
            out.append(("user", "personal_best_time", m.group(1), 99))
    for idx, (pred, rx, g, ent) in enumerate(RULES):
        m = rx.search(sent)
        if not m:
            continue
        if isinstance(ent, tuple):
            name = m.group(ent[1])
            if name in _BAD_NAMES:
                continue
            entity = name.lower()
            value = clean_value(m.group(g))
        else:
            entity = ent
            value = m.group(g)
            if pred not in ("personal_best_time", "mortgage_preapproval",
                            "salary", "pet_dog_name", "pet_cat_name",
                            "age", "birthday"):
                value = clean_value(value)
            value = value.strip(" .")
        if value:
            out.append((entity, pred, value, idx))
    return out


def extract_instance(instance):
    """Return (typed_facts, statement_facts).

    Fact dict: {entity, predicate, value, statement, date, session_id,
    session_idx, turn_idx, sent_idx, rule (typed only)}.
    Typed facts get valid_to / supersedes filled in by chain resolution.
    """
    typed, stated = [], []
    seen_stmt = set()
    seen_typed = set()
    for si, session in enumerate(instance["haystack_sessions"]):
        date = parse_date(instance["haystack_dates"][si])
        sid = instance["haystack_session_ids"][si]
        for ti, turn in enumerate(session):
            if turn["role"] != "user":
                continue
            for sj, sent in enumerate(sentences(turn["content"])):
                for entity, pred, value, ridx in extract_typed_from_sentence(sent):
                    tkey = (entity, pred, value, date, sid, ti, sj)
                    if tkey in seen_typed:
                        continue
                    seen_typed.add(tkey)
                    typed.append({
                        "entity": entity, "predicate": pred, "value": value,
                        "statement": sent, "date": date, "session_id": sid,
                        "session_idx": si, "turn_idx": ti, "sent_idx": sj,
                        "rule": ridx,
                    })
                if len(sent) >= 30 and sent not in seen_stmt:
                    seen_stmt.add(sent)
                    stated.append({
                        "entity": "user", "predicate": "stated",
                        "value": sent, "statement": sent, "date": date,
                        "session_id": sid, "session_idx": si,
                        "turn_idx": ti, "sent_idx": sj,
                    })
    # supersession chains for typed facts, ordered by (date, file order)
    groups = {}
    for i, f in enumerate(typed):
        f["order"] = i
        groups.setdefault((f["entity"], f["predicate"]), []).append(f)
    for key, chain in groups.items():
        chain.sort(key=lambda f: (f["date"], f["order"]))
        for j, f in enumerate(chain):
            f["valid_to"] = chain[j + 1]["date"] if j + 1 < len(chain) else None
            f["supersedes"] = chain[j - 1] if j > 0 else None
    return typed, stated


# ================================================================
# Store build — ported from factlayer-proto/factpath_eval.py
# ================================================================

def build_store(instance, typed, stated, path):
    if os.path.exists(path):
        os.remove(path)
    conn = connect(path)
    cur = conn.cursor()
    rows(cur, "CREATE (a:Agent {id:'extractor', name:'RuleExtractor', kind:'deterministic'})")
    entities = sorted({f["entity"] for f in typed} | {"user"})
    for e in entities:
        rows(cur, "CREATE (n:Entity {id:$id, name:$n, kind:'person'})",
             {"id": e, "n": e})
    for si, sid in enumerate(instance["haystack_session_ids"]):
        d = parse_date(instance["haystack_dates"][si])
        rows(cur, "CREATE (n:Episode {id:$id, n:$n, date:date($d), title:'', summary:''})",
             {"id": sid, "n": si, "d": d})
        rows(cur, "MATCH (e:Episode {id:$eid}), (a:Agent {id:'extractor'}) "
                  "CREATE (e)-[:BY_AGENT]->(a)", {"eid": sid})
    all_facts = []
    for i, f in enumerate(typed):
        f = dict(f, fid=f"t{i:04d}", kind="extracted")
        all_facts.append(f)
    for i, f in enumerate(stated):
        f = dict(f, fid=f"s{i:04d}", kind="statement", valid_to=None,
                 supersedes=None)
        all_facts.append(f)
    by_key = {(f["entity"], f["predicate"], f["date"], f["session_id"],
               f["turn_idx"], f["sent_idx"], f["value"]): f for f in all_facts}
    for f in all_facts:
        stmt = ("CREATE (n:Fact {id:$id, kind:$kind, predicate:$predicate, "
                "value:$value, statement:$statement, "
                "valid_from:date($vf), recorded_at:date($vf)")
        params = {"id": f["fid"], "kind": f["kind"], "predicate": f["predicate"],
                  "value": f["value"][:500], "statement": f["statement"],
                  "vf": f["date"]}
        if f.get("valid_to"):
            stmt += ", valid_to:date($vt)"
            params["vt"] = f["valid_to"]
        if f["kind"] == "extracted":
            stmt += ", conflict_group:$cg"
            params["cg"] = f"{f['entity']}.{f['predicate']}"
        stmt += "})"
        rows(cur, stmt, params)
        rows(cur, "MATCH (f:Fact {id:$fid}), (e:Entity {id:$eid}) "
                  "CREATE (f)-[:ABOUT]->(e)", {"fid": f["fid"], "eid": f["entity"]})
        rows(cur, "MATCH (f:Fact {id:$fid}), (e:Episode {id:$eid}) "
                  "CREATE (f)-[:RECORDED_IN]->(e)",
             {"fid": f["fid"], "eid": f["session_id"]})
    for f in all_facts:
        old = f.get("supersedes")
        if old is not None:
            old_key = (old["entity"], old["predicate"], old["date"],
                       old["session_id"], old["turn_idx"], old["sent_idx"],
                       old["value"])
            rows(cur, "MATCH (n:Fact {id:$nid}), (o:Fact {id:$oid}) "
                      "CREATE (n)-[:SUPERSEDES {reason:'later statement'}]->(o)",
                 {"nid": f["fid"], "oid": by_key[old_key]["fid"]})
    conn.close()
    return {f["fid"]: f for f in all_facts}


# ================================================================
# Routing — v1 patterns kept (including the disclosed fix: the
# leading "where" of the person-residence patterns matches
# case-insensitively), plus the v2 question-side patterns
# registered in the v2 addendum. The router reads the question
# text only - never the haystack, never the gold answer.
# ================================================================

_PAST = re.compile(r"\b(before|previously|used to|originally|at first|prior|earlier|initially)\b")

def route(question):
    """Deterministic question -> (entity, predicate) or None."""
    q = question
    ql = q.lower()
    # --- person residence (v1 + adverb / has-moved / what-city forms)
    m = re.search(r"(?i:where) did ([A-Z][a-z]+) (?:move|relocate)", q)
    if m:
        return (m.group(1).lower(), "residence")
    m = re.search(r"(?i:where) (?:does|is) ([A-Z][a-z]+) (?:currently |now )?(?:live|living)", q)
    if m:
        return (m.group(1).lower(), "residence")
    m = re.search(r"(?i:where) has ([A-Z][a-z]+) (?:moved|relocated)", q)
    if m:
        return (m.group(1).lower(), "residence")
    m = re.search(r"(?i:what (?:city|state|town)) did ([A-Z][a-z]+) (?:move|relocate)", q)
    if m:
        return (m.group(1).lower(), "residence")
    # --- kinship residence (v2; entity = the kinship noun)
    m = re.search(r"where (?:does|did) my " + _KIN +
                  r" (?:currently )?(?:live|move|relocate)", ql)
    if m:
        return (m.group(1), "residence")
    # --- person employer / job title (v2)
    m = re.search(r"(?i:where) does ([A-Z][a-z]+) work", q)
    if m:
        return (m.group(1).lower(), "employer")
    m = re.search(r"(?i:what) (?:company|organization) does ([A-Z][a-z]+) work", q)
    if m:
        return (m.group(1).lower(), "employer")
    m = re.search(r"(?i:what) does ([A-Z][a-z]+) do (?:for a living|for work)", q)
    if m:
        return (m.group(1).lower(), "job_title")
    m = re.search(r"(?i:what) is ([A-Z][a-z]+)'s (?:job|occupation|profession)", q)
    if m:
        return (m.group(1).lower(), "job_title")
    # --- user static attributes (v2 new predicates)
    if ("hometown" in ql or "originally from" in ql
            or re.search(r"where (?:did|do) i grow up", ql)
            or re.search(r"where am i from", ql)):
        return ("user", "hometown")
    if (re.search(r"what is my (?:wife|husband|spouse|partner)'?s name", ql)
            or re.search(r"who is my (?:wife|husband)", ql)):
        return ("user", "spouse_name")
    if re.search(r"what is my son'?s name", ql):
        return ("user", "son_name")
    if re.search(r"what is my daughter'?s name", ql):
        return ("user", "daughter_name")
    if "allerg" in ql and ("what" in ql or "do i have" in ql):
        return ("user", "allergy")
    if re.search(r"how old am i", ql):
        return ("user", "age")
    if ("birthday" in ql or "date of birth" in ql
            or re.search(r"when was i born", ql)):
        return ("user", "birthday")
    if re.search(r"what did i major in|what (?:is|was) my (?:major|degree)"
                 r"|what did i get my degree in", ql):
        return ("user", "degree")
    if (re.search(r"where did i (?:go to (?:college|university|school)"
                  r"|attend (?:college|university)|study|graduate)", ql)
            or re.search(r"what (?:college|university) did i", ql)):
        return ("user", "university")
    # --- v1 user patterns (+ v2 variants)
    if ("personal best" in ql
            or (("best time" in ql or "fastest time" in ql)
                and any(k in ql for k in ("5k", "10k", "marathon",
                                          "race", "run")))):
        return ("user", "personal_best_time")
    if "pre-approv" in ql or ("mortgage" in ql and "approv" in ql):
        return ("user", "mortgage_preapproval")
    if re.search(r"where (?:did|have) i (?:just )?(?:move|moved|relocate|relocated)", ql):
        return ("user", "residence")
    if re.search(r"what (?:city|state|town) (?:do|did) i (?:live|move)", ql):
        return ("user", "residence")
    if re.search(r"where do i currently live|where am i currently living", ql):
        return ("user", "residence")
    if re.search(r"where do i (live|work)|where am i (living|based)", ql):
        return ("user", "residence" if "live" in ql or "living" in ql
                or "based" in ql else "employer")
    if re.search(r"what company|who do i work for|where do i work"
                 r"|where am i (?:employed|working)", ql):
        return ("user", "employer")
    if (re.search(r"what (do i do|is my job|job do i)", ql)
            or re.search(r"what do i do for a living"
                         r"|what is my (?:current )?(?:job title|role|position)", ql)):
        return ("user", "job_title")
    m = re.search(r"(dog|cat)", ql)
    if m and "name" in ql:
        return ("user", f"pet_{m.group(1)}_name")
    if "what car" in ql or re.search(r"what (?:kind|type) of car", ql):
        return ("user", "car")
    if re.search(r"how much (?:money )?(do i|did i) (make|earn)|my salary", ql):
        return ("user", "salary")
    return None


def fact_line(f):
    vt = f.get("valid_to") or "now"
    return (f"Fact {f['fid']} [{f['entity']}.{f['predicate']} = {f['value']}] "
            f"valid {f['date']}..{vt}: {f['statement']}")


# ================================================================
# Scoring
# ================================================================

def chain_stats(typed):
    """(n_chains_len>=2, n_supersede_edges) over one instance's facts."""
    groups = {}
    for f in typed:
        groups.setdefault((f["entity"], f["predicate"]), []).append(f)
    chains = sum(1 for g in groups.values() if len(g) >= 2)
    edges = sum(len(g) - 1 for g in groups.values())
    return chains, edges


def score_instance(instance, workdir):
    typed, stated = extract_instance(instance)
    store = os.path.join(workdir, f"fact_{instance['question_id']}.rl")
    by_id = build_store(instance, typed, stated, store)
    qdate = parse_date(instance["question_date"])
    key = answer_key(instance["answer"])

    def hit(ctx):
        return bool(key) and key in normalize(ctx)

    n_chains, n_edges = chain_stats(typed)
    res = {
        "id": instance["question_id"], "type": instance["question_type"],
        "question": instance["question"], "answer": instance["answer"],
        "qdate": qdate, "n_typed": len(typed), "n_stated": len(stated),
        "n_chains": n_chains, "n_edges": n_edges,
        "route": None, "fired": False, "typed_ok": None,
        "value_ok": None, "mech_ok": None, "path": None,
        "returned": None, "chain": [], "typed_tokens": 0,
        "stmt_ok": None, "stmt_tokens": 0,
    }

    # --- fact-typed route
    r = route(instance["question"])
    if r:
        entity, pred = r
        res["route"] = f"{entity}.{pred}"
        chain = sorted((f for f in typed
                        if f["entity"] == entity and f["predicate"] == pred),
                       key=lambda f: (f["date"], f["order"]))
        res["chain"] = [{"value": f["value"], "valid_from": f["date"],
                         "valid_to": f["valid_to"]} for f in chain]
        if chain:
            res["fired"] = True
            mem = Memory(store)
            if _PAST.search(instance["question"].lower()):
                ans = mem.history(entity, pred)
                ctx = ans.context_text
                value = ans.fields.get("values", [None])[0]
                res["path"] = "history"
            else:
                ans = mem.fact_as_of(entity, pred, qdate)
                if not ans.fields:
                    ans = mem.current_fact(entity, pred)
                    res["path"] = "current_fact_fallback"
                else:
                    res["path"] = "as_of"
                ctx = ans.context_text
                value = ans.fields.get("value")
            mem.close()
            res["returned"] = value
            res["typed_tokens"] = estimate_tokens(ctx)
            res["typed_ok"] = hit(ctx)
            res["value_ok"] = bool(value) and key in normalize(value)
            if res["path"] == "as_of":
                cands = [f for f in chain if f["date"] <= qdate]
                if cands:
                    res["mech_ok"] = (value == cands[-1]["value"])

    # --- fact-stmt route: BM25 over statement facts read back from store
    conn = connect(store, read_only=True)
    cur = conn.cursor()
    srows = rows(cur, "MATCH (f:Fact) WHERE f.predicate = 'stated' "
                      "RETURN f.id AS id, f.statement AS statement, "
                      "toString(f.valid_from) AS vf", {})
    conn.close()
    fm = FlatMemory([{"id": r_["id"], "date": r_["vf"], "statement": r_["statement"]}
                     for r_ in srows], people={})
    retrieved = fm.retrieve(instance["question"], k=5)
    stmt_ctx = "\n".join(fact_line(by_id[fid]) for fid, _, _ in retrieved)
    res["stmt_ok"] = hit(stmt_ctx)
    res["stmt_tokens"] = estimate_tokens(stmt_ctx)

    os.remove(store)
    return res


# ================================================================
# Coverage (extraction only)
# ================================================================

def coverage(data):
    per_type = {}
    pred_counter = Counter()
    for inst in data:
        typed, _stated = extract_instance(inst)
        t = inst["question_type"]
        d = per_type.setdefault(t, {"n": 0, "with_typed": 0, "typed": 0,
                                    "stated": 0, "with_chain": 0,
                                    "chains": 0, "edges": 0})
        d["n"] += 1
        d["typed"] += len(typed)
        d["stated"] += len(_stated)
        if typed:
            d["with_typed"] += 1
        ch, ed = chain_stats(typed)
        d["chains"] += ch
        d["edges"] += ed
        if ch:
            d["with_chain"] += 1
        for f in typed:
            pred_counter[f["predicate"]] += 1
    return per_type, pred_counter


# ================================================================
# Rendering
# ================================================================

def _yn(b):
    return {True: "OK", False: "MISS", None: "-"}[b]

def render(results, cov, preds, dsha):
    n = len(results)
    fired = [r for r in results if r["fired"]]
    routed = [r for r in results if r["route"]]
    t_hits = sum(1 for r in fired if r["typed_ok"])
    v_hits = sum(1 for r in fired if r["value_ok"])
    mech = [r for r in fired if r["mech_ok"] is not None]
    mech_ok = sum(1 for r in mech if r["mech_ok"])
    s_hits = sum(1 for r in results if r["stmt_ok"])
    t_tok = sum(r["typed_tokens"] for r in fired)
    s_tok = sum(r["stmt_tokens"] for r in results)
    by_id = {r["id"]: r for r in results}

    cov_tot = {"n": 0, "with_typed": 0, "typed": 0, "stated": 0,
               "with_chain": 0, "chains": 0, "edges": 0}
    for d in cov.values():
        for k in cov_tot:
            cov_tot[k] += d[k]

    L = [
        "# External benchmark — the fact layer on LongMemEval, v2 (mechanism demonstration)",
        "",
        "Protocol: `benchmark/EXTERNAL-ADDENDUM-FACTLAYER-V2-2026-12-12.md` (written before this run).",
        f"Data file SHA-256 verified: `{dsha}`",
        "",
        "Dataset: **LongMemEval** (`longmemeval_s`, Wu et al., ICLR 2025),",
        "used as-is; all 500 instances, in file order.",
        "",
        "**This is a mechanism demonstration, not a benchmark condition.**",
        "It runs the bi-temporal fact layer itself - deterministic rule",
        "extraction into a real OneFileBrain store per instance,",
        "SUPERSEDES chains, `Memory.fact_as_of` - on third-party data,",
        "and reports what the mechanism does there. No win/loss claim",
        "on hit rate is registered or made; the hit counts below are",
        "reported exactly as measured. Metric: deterministic",
        "**answer-evidence recall** (the gold answer string appears in",
        "the context the route produces) - not the official LLM-judge",
        "accuracy. Context tokens: ceil(chars/4), as everywhere in",
        "this repo.",
        "",
        "v2 changes only the two deterministic front ends, as",
        "pre-registered in the v2 addendum: the extractor's pattern",
        "library and the question router are broadened (v1 patterns",
        "kept verbatim; additions written from the dataset's question",
        "types and generic statement forms, not from per-instance",
        "gold answers). The store build, the query path, the",
        "statement layer and the scoring are unchanged from v1; the",
        "fact-stmt route is the built-in control.",
        "",
        "## Typed route (the mechanism under demonstration)",
        "",
        "| measure | count |",
        "|---|---|",
        f"| instances | {n} |",
        f"| routed (router returned an (entity, predicate) pair) | {len(routed)} |",
        f"| fired (routed AND >= 1 extracted fact for the pair) | {len(fired)} |",
        f"| hits (repo metric, over fired) | {t_hits} |",
        f"| value hits (gold key in the returned value itself) | {v_hits} |",
        f"| mechanism-correct as-of answers (returned value = chain's current value at the question date) | {mech_ok}/{len(mech)} checked |",
        f"| avg context tokens over fired instances | {(t_tok / len(fired)):.1f} |" if fired else "| avg context tokens over fired instances | - |",
        "",
        "## fact-stmt route (retrieval over extracted statement facts)",
        "",
        f"Hits: **{s_hits}/{n}**; avg context tokens {s_tok / n:.1f} per question.",
        "",
        "## Extraction coverage (all 500, extraction only)",
        "",
        "| type | n | with >=1 typed fact | typed facts | statement facts | with a supersession chain | chains | SUPERSEDES edges |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for t, d in cov.items():
        L.append(f"| {t} | {d['n']} | {d['with_typed']} | {d['typed']} | "
                 f"{d['stated']} | {d['with_chain']} | {d['chains']} | {d['edges']} |")
    L.append(f"| **all** | **{cov_tot['n']}** | **{cov_tot['with_typed']} "
             f"({cov_tot['with_typed'] / cov_tot['n'] * 100:.1f}%)** | "
             f"**{cov_tot['typed']}** | **{cov_tot['stated']}** | "
             f"**{cov_tot['with_chain']} ({cov_tot['with_chain'] / cov_tot['n'] * 100:.1f}%)** | "
             f"**{cov_tot['chains']}** | **{cov_tot['edges']}** |")
    L += ["", "Typed-fact predicates: " +
          ", ".join(f"{p} {c}" for p, c in preds.most_common()) + ".",
          "",
          "## Named mechanism cases (registered in advance)",
          ""]
    case_notes = {
        "852ce960": "Mortgage pre-approval. Registered expectation: two "
                    "extracted values forming a chain; the as-of query at "
                    "the question date returns the later value.",
        "6a1eabeb": "Charity 5K personal best. Registered expectation: "
                    "supersession resolves to the later time; the "
                    "benchmark metric may still score MISS on the gold "
                    "string's format. Mechanism-correct and scored hit "
                    "are separate facts.",
        "830ce83f": "The disclosed router-bug instance (\"Where did "
                    "Rachel move to ...?\"). Included to make the effect "
                    "of the pre-registered fix visible, whichever way "
                    "it lands.",
    }
    for cid in NAMED_CASES:
        r = by_id.get(cid)
        L.append(f"### {cid}")
        L.append("")
        L.append(case_notes[cid])
        L.append("")
        if r is None:
            L.append("Not present in the dataset as loaded.")
            L.append("")
            continue
        L.append(f"- Question ({r['qdate']}): {r['question']}")
        L.append(f"- Gold answer: {r['answer']!r}")
        L.append(f"- Route: {r['route'] or 'none'}; fired: {'yes' if r['fired'] else 'no'}")
        if r["chain"]:
            L.append("- Extracted chain for the routed pair:")
            for c in r["chain"]:
                L.append(f"  - {c['value']} (valid {c['valid_from']} .. "
                         f"{c['valid_to'] or 'now'})")
        else:
            L.append("- Extracted chain for the routed pair: none")
        if r["fired"]:
            L.append(f"- Answer path: {r['path']}; returned value: {r['returned']!r}")
            L.append(f"- Scored hit: {_yn(r['typed_ok'])}; value hit: "
                     f"{_yn(r['value_ok'])}; mechanism-correct: {_yn(r['mech_ok'])}")
        L.append("")
    L += ["## Every firing of the typed route", "",
          "| id | type | route | facts for pair | returned value | gold | scored | value hit | mechanism-correct |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in fired:
        gold = str(r["answer"]).replace("|", "/")
        ret = str(r["returned"]).replace("|", "/")
        L.append(f"| {r['id']} | {r['type']} | {r['route']} | {len(r['chain'])} "
                 f"| {ret} | {gold} | {_yn(r['typed_ok'])} | {_yn(r['value_ok'])} "
                 f"| {_yn(r['mech_ok'])} |")
    L += ["", "## Per instance", "",
          "| id | type | typed facts | chain | route | fact-typed | fact-stmt | typed tok | stmt tok |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        L.append(f"| {r['id']} | {r['type']} | {r['n_typed']} | "
                 f"{'Y' if r['n_chains'] else '-'} | {r['route'] or '-'} | "
                 f"{_yn(r['typed_ok']) if r['fired'] else '-'} | {_yn(r['stmt_ok'])} | "
                 f"{r['typed_tokens']} | {r['stmt_tokens']} |")
    L += ["", "## Misses — fact-typed (fired but missed)", ""]
    miss = [r for r in fired if not r["typed_ok"]]
    if not miss:
        L.append("None.")
    for r in miss:
        L.append(f"- {r['id']} ({r['type']}): {r['question']} "
                 f"-> gold: {r['answer']!r}; returned: {r['returned']!r}")
    L += ["", "## Mechanism-incorrect as-of answers", ""]
    bad = [r for r in fired if r["mech_ok"] is False]
    if not bad:
        L.append("None.")
    for r in bad:
        L.append(f"- {r['id']} ({r['type']}): {r['question']} "
                 f"-> returned: {r['returned']!r}")
    t_avg = f"{t_tok / len(fired):.1f}" if fired else "-"
    L += ["",
          "## Comparison with v1 (published 2026-12-11)",
          "",
          "v1 numbers are the published results of",
          "`benchmark/external_results_factlayer.md` - same dataset,",
          "same metric, same store and query path. v2 changes only",
          "the extractor's pattern library and the question router.",
          "",
          "| measure | v1 | v2 |",
          "|---|---|---|",
          f"| routed | 8 | {len(routed)} |",
          f"| fired | 3 | {len(fired)} |",
          f"| scored hits (over fired) | 2 | {t_hits} |",
          f"| value hits | 2 | {v_hits} |",
          f"| mechanism-correct as-of answers | 3/3 | {mech_ok}/{len(mech)} |",
          f"| avg context tokens over fired | 71.0 | {t_avg} |",
          f"| instances with >= 1 typed fact | 105 (21.0%) | "
          f"{cov_tot['with_typed']} ({cov_tot['with_typed'] / cov_tot['n'] * 100:.1f}%) |",
          f"| typed facts | 128 | {cov_tot['typed']} |",
          f"| instances with a supersession chain | 18 (3.6%) | "
          f"{cov_tot['with_chain']} ({cov_tot['with_chain'] / cov_tot['n'] * 100:.1f}%) |",
          f"| chains / SUPERSEDES edges | 18 / 19 | {cov_tot['chains']} / {cov_tot['edges']} |",
          f"| fact-stmt hits (control) | 170 | {s_hits} |",
          f"| fact-stmt avg context tokens (control) | 358.8 | {s_tok / n:.1f} |",
          ""]
    return "\n".join(L), {
        "n": n, "routed": len(routed), "fired": len(fired),
        "typed_hits": t_hits, "value_hits": v_hits,
        "mech_ok": mech_ok, "mech_checked": len(mech),
        "stmt_hits": s_hits, "cov": cov_tot,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", default="benchmark/external_results_factlayer_v2.md")
    ap.add_argument("--workdir", default=None)
    args = ap.parse_args()

    raw = open(args.data, "rb").read()
    dsha = hashlib.sha256(raw).hexdigest()
    if dsha != PINNED_SHA256:
        print(f"REFUSING TO RUN: data file hash {dsha} != pinned {PINNED_SHA256}",
              file=sys.stderr)
        return 2
    data = json.loads(raw)

    print("== coverage pass (extraction only, all 500) ==", flush=True)
    cov, preds = coverage(data)
    for t, d in cov.items():
        print(f"  {t}: n={d['n']} with_typed={d['with_typed']} "
              f"typed_total={d['typed']} with_chain={d['with_chain']} "
              f"chains={d['chains']} edges={d['edges']} stated={d['stated']}",
              flush=True)
    print("  predicates:", dict(preds), flush=True)

    workdir = args.workdir or "/tmp/ofb-factlayer"
    os.makedirs(workdir, exist_ok=True)
    results = []
    for i, inst in enumerate(data):
        r = score_instance(inst, workdir)
        results.append(r)
        if (i + 1) % 50 == 0 or r["fired"]:
            print(f"  [{i + 1}/500] {r['id']} {r['type'][:20]:20s} "
                  f"route={r['route']} fired={r['fired']} "
                  f"typed={_yn(r['typed_ok']) if r['fired'] else '-'} "
                  f"stmt={_yn(r['stmt_ok'])}", flush=True)
    md, tot = render(results, cov, preds, dsha)
    with open(args.out, "w") as fh:
        fh.write(md)
    print(f"instances: {tot['n']}  routed: {tot['routed']}  fired: {tot['fired']}")
    print(f"fact-typed hits {tot['typed_hits']}  value hits {tot['value_hits']}  "
          f"mechanism-correct {tot['mech_ok']}/{tot['mech_checked']}")
    print(f"fact-stmt hits {tot['stmt_hits']}/{tot['n']}")
    print(f"wrote {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
