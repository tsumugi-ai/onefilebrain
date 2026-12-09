#!/usr/bin/env python3
"""Extend the real-world question set for the v4 corpus expansion.

Generates the questions covering the chains added by
src/onefilebrain/realworld_ext3.py (583 facts / 225 chains total) in
exactly the formats the sealed runner consumes, and appends them to
benchmark/real_questions.json as rq178+. Question *texts* are written
by hand below (the same style as the original set); expected answers,
fact ids and baseline candidates are derived from the corpus itself,
so a corpus edit that changed an answer would change the generated
question with it.

This script was run ONCE, before the v3 seal: the new question file
was hashed, the hash recorded in the README and the Makefile, and
that commit precedes the official run — the same protocol as v1/v2.
Refuses to run twice.
"""

import json
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from onefilebrain import realworld as rw

ROOT = Path(__file__).resolve().parent.parent
QFILE = ROOT / "benchmark" / "real_questions.json"

MONTHS = ["January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December"]


def fmt_date(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return f"{d} {MONTHS[m - 1]} {y}"


def plus30(iso):
    y, m, d = (int(x) for x in iso.split("-"))
    return (date(y, m, d) + timedelta(days=30)).isoformat()


def chain_facts(entity, predicate=None):
    c = next(c for c in rw.CHAINS if c[0] == entity)
    return rw.chain(entity, predicate or c[3])


def value_candidates(facts):
    return {"candidates": [[f["value"], f["value"]] for f in facts]}


# --- hand-written question texts, keyed by entity id ------------------
CURRENT_Q = {
    "chile": "Who is the President of Chile now?",
    "colombia": "Who is the President of Colombia now?",
    "peru": "Who is the President of Peru now?",
    "philippines": "Who is the President of the Philippines now?",
    "taiwan": "Who is the President of Taiwan now?",
    "vietnam": "Who is the President of Vietnam now?",
    "pakistan": "Who is the Prime Minister of Pakistan now?",
    "sri-lanka": "Who is the President of Sri Lanka now?",
    "nepal": "Who is the Prime Minister of Nepal now?",
    "portugal": "Who is the Prime Minister of Portugal now?",
    "austria": "Who is the Chancellor of Austria now?",
    "romania": "Who is the President of Romania now?",
    "poland-president": "Who is the President of Poland now?",
    "norway": "Who is the Prime Minister of Norway now?",
    "kenya": "Who is the President of Kenya now?",
    "nigeria": "Who is the President of Nigeria now?",
    "malaysia": "Who is the Prime Minister of Malaysia now?",
    "cambodia": "Who is the Prime Minister of Cambodia now?",
    "mongolia": "Who is the Prime Minister of Mongolia now?",
    "iceland-pm": "Who is the Prime Minister of Iceland now?",
    "lithuania": "Who is the Prime Minister of Lithuania now?",
    "latvia": "Who is the Prime Minister of Latvia now?",
    "estonia": "Who is the Prime Minister of Estonia now?",
    "slovakia": "Who is the Prime Minister of Slovakia now?",
    "serbia": "Who is the Prime Minister of Serbia now?",
    "cyprus": "Who is the President of Cyprus now?",
    "malta": "Who is the Prime Minister of Malta now?",
    "luxembourg": "Who is the Prime Minister of Luxembourg now?",
    "nestle": "Who is the CEO of Nestlé now?",
    "unilever": "Who is the CEO of Unilever now?",
    "bp": "Who is the CEO of BP now?",
    "tsmc": "Who is the chairman of TSMC now?",
    "hsbc": "Who is the CEO of HSBC now?",
    "ubs": "Who is the CEO of UBS now?",
    "rolls-royce": "Who is the CEO of Rolls-Royce now?",
    "lockheed-martin": "Who is the CEO of Lockheed Martin now?",
    "ford": "Who is the CEO of Ford now?",
    "roche": "Who is the CEO of Roche now?",
    "novo-nordisk": "Who is the CEO of Novo Nordisk now?",
    "kering": "Who is the CEO of Kering now?",
    "adidas": "Who is the CEO of Adidas now?",
    "puma": "Who is the CEO of Puma now?",
    "paramount": "Who is the CEO of Paramount now?",
    "siemens": "Who is the CEO of Siemens now?",
    "sap": "Who is the CEO of SAP now?",
    "basf": "Who is the CEO of BASF now?",
    "bayer": "Who is the CEO of Bayer now?",
    "v8": "What is the latest version of V8 (JavaScript engine) now?",
    "nextjs": "What is the latest version of Next.js now?",
    "angular": "What is the latest version of Angular now?",
    "rails": "What is the latest version of Ruby on Rails now?",
    "laravel": "What is the latest version of Laravel now?",
    "pytorch": "What is the latest version of PyTorch now?",
    "llvm": "What is the latest version of LLVM now?",
    "gcc": "What is the latest version of GCC now?",
    "git": "What is the latest version of Git now?",
    "terraform": "What is the latest version of Terraform now?",
    "docker": "What is the latest version of Docker Engine now?",
    "lol-worlds": "Which team is the reigning League of Legends World Champion?",
    "dota2-ti": "Which team is the reigning champion of The International (Dota 2)?",
    "darts-world": "Who is the reigning PDC World Darts Champion?",
    "pulitzer-fiction": "Which book won the most recent Pulitzer Prize for Fiction?",
    "academy-awards-director": "Who won the most recent Academy Award for Best Director?",
    "nfl-mvp": "Who is the most recent NFL Most Valuable Player?",
    "nba-mvp": "Who is the most recent NBA Most Valuable Player?",
    "giro": "Who is the most recent winner of the Giro d'Italia?",
    "vuelta": "Who is the most recent winner of the Vuelta a España?",
}

# as-of: asked about the SECOND fact of the chain, 30 days into its
# window (always before the third fact takes over — asserted below).
ASOF_Q = {
    "peru": "Who was the President of Peru on {date}?",
    "vietnam": "Who was the President of Vietnam on {date}?",
    "pakistan": "Who was the Prime Minister of Pakistan on {date}?",
    "sri-lanka": "Who was the President of Sri Lanka on {date}?",
    "nepal": "Who was the Prime Minister of Nepal on {date}?",
    "austria": "Who was the Chancellor of Austria on {date}?",
    "romania": "Who was the President of Romania on {date}?",
    "malaysia": "Who was the Prime Minister of Malaysia on {date}?",
    "iceland-pm": "Who was the Prime Minister of Iceland on {date}?",
    "lithuania": "Who was the Prime Minister of Lithuania on {date}?",
    "slovakia": "Who was the Prime Minister of Slovakia on {date}?",
    "serbia": "Who was the Prime Minister of Serbia on {date}?",
    "nestle": "Who was the CEO of Nestlé on {date}?",
    "unilever": "Who was the CEO of Unilever on {date}?",
    "puma": "Who was the CEO of Puma on {date}?",
    "v8": "What was the latest version of V8 (JavaScript engine) on {date}?",
}

# supersession: (question, distinctive substring of the current
# fact's recorded reason)
SUPERSESSION_Q = {
    "peru": ("Who is the President of Peru now, who did they succeed, and why did the change happen?",
             "removed Dina Boluarte"),
    "vietnam": ("Who is the President of Vietnam now, who did they succeed, and why did the change happen?",
                "General Secretary"),
    "pakistan": ("Who is the Prime Minister of Pakistan now, who did they succeed, and why did the change happen?",
                 "second time"),
    "nepal": ("Who is the Prime Minister of Nepal now, who did they succeed, and why did the change happen?",
              "Gen Z protests"),
    "austria": ("Who is the Chancellor of Austria now, who did they succeed, and why did the change happen?",
                "agreed a coalition"),
    "romania": ("Who is the President of Romania now, who did they succeed, and why did the change happen?",
                "won the re-run"),
    "nestle": ("Who is the CEO of Nestlé now, who did they succeed, and why did the change happen?",
               "romantic relationship"),
    "unilever": ("Who is the CEO of Unilever now, who did they succeed, and why did the change happen?",
                 "less than two years"),
    "bp": ("Who is the CEO of BP now, who did they succeed, and why did the change happen?",
           "personal relationships"),
    "ubs": ("Who is the CEO of UBS now, who did they succeed, and why did the change happen?",
            "Credit Suisse"),
    "novo-nordisk": ("Who is the CEO of Novo Nordisk now, who did they succeed, and why did the change happen?",
                     "obesity-drug market"),
    "paramount": ("Who is the CEO of Paramount now, who did they succeed, and why did the change happen?",
                  "Skydance"),
    "v8": ("What is the latest version of V8 (JavaScript engine) now, what did it replace, and why was it replaced?",
           "lockstep"),
    "angular": ("What is the latest version of Angular now, what did it replace, and why was it replaced?",
                "Biannual major-release cadence"),
}

PROVENANCE_Q = {
    "peru": "In which recording session was the current Peru president fact recorded?",
    "vietnam": "In which recording session was the current Vietnam president fact recorded?",
    "pakistan": "In which recording session was the current Pakistan prime minister fact recorded?",
    "nestle": "In which recording session was the current Nestlé CEO fact recorded?",
    "paramount": "In which recording session was the current Paramount CEO fact recorded?",
    "v8": "In which recording session was the current V8 version fact recorded?",
    "nextjs": "In which recording session was the current Next.js version fact recorded?",
    "lol-worlds": "In which recording session was the current League of Legends world champion fact recorded?",
}


def main():
    data = json.loads(QFILE.read_text())
    questions = data["questions"]
    ids = {q["id"] for q in questions}
    if any(int(i[2:]) >= 178 for i in ids):
        print("REFUSING: question set already extended (rq178+ present)")
        return 2
    n = 177

    def add(q):
        nonlocal n
        n += 1
        q["id"] = f"rq{n:02d}" if n < 100 else f"rq{n}"
        questions.append(q)
        return q["id"]

    ext3_entities = [c[0] for c in rw.CHAINS if chain_facts(c[0])[-1]["episode"] == "we7"
                     and chain_facts(c[0])[0]["id"] >= "r398"]
    assert set(ext3_entities) == set(CURRENT_Q), \
        (set(ext3_entities) ^ set(CURRENT_Q))

    # ---- current ------------------------------------------------------
    for entity, text in CURRENT_Q.items():
        facts = chain_facts(entity)
        pred = facts[-1]["predicate"]
        add({
            "question": text, "category": "current",
            "graph": {"fn": "current_fact",
                      "args": {"entity": entity, "predicate": pred}},
            "expect": {"value": facts[-1]["value"]},
            "baseline_candidates": {"value": value_candidates(facts)},
        })

    # ---- as-of ---------------------------------------------------------
    for entity, template in ASOF_Q.items():
        facts = chain_facts(entity)
        assert len(facts) >= 3, entity
        target, nxt = facts[1], facts[2]
        when = plus30(target["date"])
        assert target["date"] < when < nxt["date"], (entity, when)
        pred = target["predicate"]
        add({
            "question": template.format(date=fmt_date(when)),
            "category": "as-of",
            "graph": {"fn": "fact_as_of",
                      "args": {"entity": entity, "predicate": pred, "date": when}},
            "expect": {"value": target["value"]},
            "baseline_candidates": {"value": value_candidates(facts)},
        })

    # ---- supersession ---------------------------------------------------
    for entity, (text, reason_sub) in SUPERSESSION_Q.items():
        facts = chain_facts(entity)
        cur, prev = facts[-1], facts[-2]
        assert reason_sub in (cur["reason"] or ""), (entity, reason_sub)
        pred = cur["predicate"]
        add({
            "question": text, "category": "supersession",
            "graph": {"fn": "supersession",
                      "args": {"entity": entity, "predicate": pred}},
            "expect": {"value": cur["value"], "superseded_value": prev["value"],
                       "reason_contains": reason_sub},
            "baseline_candidates": {
                "value": value_candidates(facts),
                "superseded_value": value_candidates(facts),
                "reason": {"candidates": [[f["reason"][:24].rstrip(), f["reason"]]
                                          for f in facts if f["reason"]]},
            },
        })

    # ---- provenance ------------------------------------------------------
    ep_candidates = {"candidates": [[f"session we{i}", f"we{i}"] for i in range(1, 8)]}
    for entity, text in PROVENANCE_Q.items():
        cur = chain_facts(entity)[-1]
        assert cur["episode"] == "we7", entity
        add({
            "question": text, "category": "provenance",
            "graph": {"fn": "fact_source", "args": {"fact_id": cur["id"]}},
            "expect": {"episode": "we7"},
            "baseline_candidates": {"episode": ep_candidates},
        })

    # ---- dependency (one per DEPENDENCIES3 entry) -------------------------
    by_ref = {(f["entity"], f["value"]): f for f in rw.FACTS}
    fam_candidates = {
        "v8": [f for f in rw.FACTS if f["entity"] == "v8"],
        "react": [f for f in rw.FACTS if f["entity"] == "react"],
        "nodejs": [f for f in rw.FACTS if f["entity"] == "nodejs"],
        "ruby": [f for f in rw.FACTS if f["entity"] == "ruby"],
        "php": [f for f in rw.FACTS if f["entity"] == "php"],
    }
    from onefilebrain.realworld_ext3 import DEPENDENCIES3
    for dep_ref, targets in DEPENDENCIES3:
        dependent = by_ref[dep_ref]
        target_facts = [by_ref[t] for t in targets]
        pool = fam_candidates[target_facts[0]["entity"]]
        add({
            "question": f"Which recorded fact does {dependent['value']} depend on?",
            "category": "dependency",
            "graph": {"fn": "depends_on", "args": {"fact_id": dependent["id"]}},
            "expect": {"depends_on": sorted(f["id"] for f in target_facts)},
            "baseline_candidates": {"depends_on": {
                "candidates": [[f["value"], f["id"]] for f in pool],
                "multi": True}},
        })

    # ---- impact (incl. the two-hop Electron -> Chromium -> V8) -------------
    def impact_q(target_ref, pool_entities, text):
        target = by_ref[target_ref]
        pool = [f for e in pool_entities for f in rw.FACTS if f["entity"] == e]
        # expected impact = transitive closure over DEPENDS_ON,
        # computed from the corpus (the graph runner computes the same
        # closure by traversal at scoring time)
        dependents = {}
        for f in rw.FACTS:
            for d in f["depends_on"]:
                dependents.setdefault(d, set()).add(f["id"])
        seen, stack = set(), [target["id"]]
        while stack:
            cur = stack.pop()
            for dep_id in dependents.get(cur, ()):
                if dep_id not in seen:
                    seen.add(dep_id)
                    stack.append(dep_id)
        add({
            "question": text, "category": "impact",
            "graph": {"fn": "impact", "args": {"fact_id": target["id"]}},
            "expect": {"impacted": sorted(seen)},
            "baseline_candidates": {"impacted": {
                "candidates": [[f["value"], f["id"]] for f in pool],
                "multi": True}},
        })

    impact_q(("v8", "V8 13.4"), ["chromium", "electron"],
             "Which recorded facts depend on V8 13.4?")
    impact_q(("v8", "V8 14.2"), ["chromium", "electron"],
             "Which recorded facts depend on V8 14.2?")
    impact_q(("react", "React 19"), ["nextjs"],
             "Which recorded facts depend on React 19?")
    impact_q(("ruby", "Ruby 3.2"), ["rails"],
             "Which recorded facts depend on Ruby 3.2?")
    impact_q(("php", "PHP 8.2"), ["laravel"],
             "Which recorded facts depend on PHP 8.2?")
    impact_q(("nodejs", "Node.js 22 LTS (Jod)"), ["angular"],
             "Which recorded facts depend on Node.js 22 LTS (Jod)?")

    data["name"] = "OneFileBrain real-world recall benchmark v3"
    data["notes"] = (
        f"Questions over REAL changing-world facts ({len(rw.FACTS)} facts, "
        f"{len(rw.CHAINS)} chains: office holders, software versions, "
        "reigning champions, award winners), every fact carrying a source "
        "note in src/onefilebrain/realworld.py + realworld_ext.py + "
        "realworld_ext2.py + realworld_ext3.py naming where a judge can "
        "verify it. v3 adds the v4 corpus expansion (recorded in session "
        "we7) and dependency/impact questions over the multi-hop "
        "Electron -> Chromium -> V8 chain. Graph condition: recall API over "
        "the Relate store. Flat condition: BM25 top-5 over the same facts "
        "as dated text lines (statement + source note + recording session), "
        "answers extracted from retrieved lines only. A question is correct "
        "only if every expected field matches.")
    QFILE.write_text(json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n")
    print(f"extended question set: {len(questions)} questions (rq178..rq{n})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
