"""The demo world: 'Project Lantern', a fictional invoicing-SaaS project.

Two different agent harnesses (Atlas, then Beacon) share one memory file
across 11 work sessions (episodes), Jan-Jun 2026. The history contains
36 facts/decisions, 5 supersessions, and 1 poisoned (hallucinated) fact
that contradicts a standing constraint and is later retracted.

This module is the single source of truth: the .rl store, the browser
demo's Cypher script, the flat-text baseline and the benchmark are all
derived from it.
"""

AGENTS = [
    {"id": "atlas", "name": "Atlas", "kind": "agent-harness-A (planner-executor, model X)"},
    {"id": "beacon", "name": "Beacon", "kind": "agent-harness-B (tool-use loop, model Y)"},
]

PEOPLE = [
    {"id": "mara", "name": "Mara Lindqvist", "role": "Product lead"},
    {"id": "ken", "name": "Ken Watanabe", "role": "Backend engineer"},
    {"id": "yuki", "name": "Yuki Mori", "role": "Designer / ops"},
]

EPISODES = [
    {"id": "e1", "n": 1, "date": "2026-01-06", "agent": "atlas",
     "title": "Kickoff and stack foundations",
     "summary": "Project kickoff. Core stack and launch constraints recorded."},
    {"id": "e2", "n": 2, "date": "2026-01-20", "agent": "atlas",
     "title": "Users and authentication",
     "summary": "Target segment pinned down; first auth approach chosen."},
    {"id": "e3", "n": 3, "date": "2026-02-03", "agent": "atlas",
     "title": "Billing and pricing",
     "summary": "Billing provider, pricing model and discount policy set."},
    {"id": "e4", "n": 4, "date": "2026-02-17", "agent": "atlas",
     "title": "API and storage",
     "summary": "API style, file storage and invoice format requirements."},
    {"id": "e5", "n": 5, "date": "2026-03-03", "agent": "atlas",
     "title": "Load-test fallout",
     "summary": "Staging load test misses the latency budget; database decision revisited."},
    {"id": "e6", "n": 6, "date": "2026-03-17", "agent": "atlas",
     "title": "Auth rethink",
     "summary": "Support data shows password resets dominate tickets; auth is replaced."},
    {"id": "e7", "n": 7, "date": "2026-04-07", "agent": "atlas",
     "title": "Pricing pivot",
     "summary": "Beta research contradicts per-seat pricing; model is replaced."},
    {"id": "e8", "n": 8, "date": "2026-04-21", "agent": "beacon",
     "title": "Handover and infra cost review",
     "summary": "Beacon takes over from Atlas using only the shared memory file. Hosting cost projection forces a platform change."},
    {"id": "e9", "n": 9, "date": "2026-05-05", "agent": "beacon",
     "title": "Launch scope",
     "summary": "Mobile scope and currency scope settled. A misread email plants a false discount fact."},
    {"id": "e10", "n": 10, "date": "2026-05-12", "agent": "beacon",
     "title": "Correction",
     "summary": "The Nordwind email is re-read; the poisoned discount fact is retracted with provenance."},
    {"id": "e11", "n": 11, "date": "2026-05-19", "agent": "beacon",
     "title": "Launch readiness",
     "summary": "Final pre-launch decisions and readiness status."},
]

ENTITIES = [
    {"id": "database", "name": "Database", "kind": "component"},
    {"id": "hosting", "name": "Hosting platform", "kind": "component"},
    {"id": "auth", "name": "Authentication", "kind": "component"},
    {"id": "billing", "name": "Billing provider", "kind": "component"},
    {"id": "pricing", "name": "Pricing model", "kind": "policy"},
    {"id": "discount-policy", "name": "Discount policy", "kind": "policy"},
    {"id": "api", "name": "API", "kind": "component"},
    {"id": "storage", "name": "File storage", "kind": "component"},
    {"id": "currency", "name": "Currency support", "kind": "policy"},
    {"id": "search", "name": "Search", "kind": "component"},
    {"id": "notifications", "name": "Notifications", "kind": "component"},
    {"id": "mobile", "name": "Mobile scope", "kind": "policy"},
    {"id": "support", "name": "Support", "kind": "operations"},
    {"id": "backups", "name": "Backups", "kind": "operations"},
    {"id": "compliance", "name": "Compliance", "kind": "policy"},
    {"id": "users", "name": "Users and market", "kind": "research"},
    {"id": "launch", "name": "Launch", "kind": "milestone"},
    {"id": "caching", "name": "Caching", "kind": "component"},
]

# kind: decision | fact | constraint | correction
# supersedes: id of the fact this one replaces (its valid_to becomes this fact's date)
# depends_on: ids of facts this one was based on
FACTS = [
    # --- Episode 1 ---
    {"id": "f01", "episode": "e1", "date": "2026-01-06", "kind": "fact",
     "entity": "users", "predicate": "line_item_shape", "value": "semi-structured JSON",
     "statement": "Invoice line items are semi-structured JSON documents with per-country tax fields.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f02", "episode": "e1", "date": "2026-01-06", "kind": "decision",
     "entity": "database", "predicate": "engine", "value": "PostgreSQL 16",
     "statement": "Use PostgreSQL 16 as the primary database, largely because it handles JSON line items natively.",
     "decided_by": "ken", "depends_on": ["f01"], "supersedes": None, "reason": None},
    {"id": "f03", "episode": "e1", "date": "2026-01-06", "kind": "decision",
     "entity": "hosting", "predicate": "platform", "value": "Fly.io",
     "statement": "Deploy on Fly.io for the launch.",
     "decided_by": "ken", "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f04", "episode": "e1", "date": "2026-01-06", "kind": "constraint",
     "entity": "launch", "predicate": "deadline", "value": "2026-06-01",
     "statement": "Public launch deadline is 2026-06-01; scope must fit this date.",
     "decided_by": "mara", "depends_on": [], "supersedes": None, "reason": None},
    # --- Episode 2 ---
    {"id": "f05", "episode": "e2", "date": "2026-01-20", "kind": "fact",
     "entity": "users", "predicate": "target_segment", "value": "EU freelancers",
     "statement": "Target users at launch are freelancers based in the EU.",
     "decided_by": "mara", "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f06", "episode": "e2", "date": "2026-01-20", "kind": "decision",
     "entity": "auth", "predicate": "method", "value": "email + password",
     "statement": "Authentication is email + password for the first release.",
     "decided_by": "ken", "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f07", "episode": "e2", "date": "2026-01-20", "kind": "decision",
     "entity": "currency", "predicate": "support", "value": "EUR only",
     "statement": "Only EUR is supported at launch, matching the EU target segment.",
     "decided_by": "mara", "depends_on": ["f05"], "supersedes": None, "reason": None},
    # --- Episode 3 ---
    {"id": "f08", "episode": "e3", "date": "2026-02-03", "kind": "decision",
     "entity": "billing", "predicate": "provider", "value": "Stripe",
     "statement": "Stripe is the billing provider; it settles in EUR without extra conversion fees.",
     "decided_by": "ken", "depends_on": ["f07"], "supersedes": None, "reason": None},
    {"id": "f09", "episode": "e3", "date": "2026-02-03", "kind": "fact",
     "entity": "pricing", "predicate": "competitor_price", "value": "EUR 15 per seat",
     "statement": "The main competitor charges EUR 15 per seat per month.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f10", "episode": "e3", "date": "2026-02-03", "kind": "decision",
     "entity": "pricing", "predicate": "model", "value": "per-seat EUR 12/month",
     "statement": "Pricing is per-seat at EUR 12/month, undercutting the competitor's EUR 15.",
     "decided_by": "mara", "depends_on": ["f09"], "supersedes": None, "reason": None},
    {"id": "f11", "episode": "e3", "date": "2026-02-03", "kind": "constraint",
     "entity": "discount-policy", "predicate": "max_discount", "value": "15%",
     "value_num": 15, "conflict_group": "discount_percent",
     "statement": "No discount may exceed 15%; anything larger needs board approval.",
     "decided_by": "mara", "depends_on": [], "supersedes": None, "reason": None},
    # --- Episode 4 ---
    {"id": "f12", "episode": "e4", "date": "2026-02-17", "kind": "decision",
     "entity": "api", "predicate": "style", "value": "REST",
     "statement": "The public API is REST, not GraphQL.",
     "decided_by": "ken", "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f13", "episode": "e4", "date": "2026-02-17", "kind": "decision",
     "entity": "storage", "predicate": "provider", "value": "S3",
     "statement": "Invoice files are stored in S3-compatible object storage.",
     "decided_by": "ken", "depends_on": ["f03"], "supersedes": None, "reason": None},
    {"id": "f14", "episode": "e4", "date": "2026-02-17", "kind": "constraint",
     "entity": "compliance", "predicate": "invoice_format", "value": "PDF/A-3",
     "statement": "EU invoices must be issued as PDF/A-3 documents.",
     "decided_by": "yuki", "depends_on": ["f05"], "supersedes": None, "reason": None},
    # --- Episode 5 ---
    {"id": "f15", "episode": "e5", "date": "2026-03-03", "kind": "fact",
     "entity": "database", "predicate": "load_test_p99", "value": "820 ms",
     "statement": "Staging load test on PostgreSQL showed p99 latency of 820 ms, over the 300 ms budget.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f16", "episode": "e5", "date": "2026-03-03", "kind": "decision",
     "entity": "database", "predicate": "engine", "value": "CockroachDB",
     "statement": "The primary database is CockroachDB, replacing PostgreSQL for multi-region writes and lower p99 latency.",
     "decided_by": "ken", "depends_on": ["f15", "f01"], "supersedes": "f02",
     "reason": "Load test f15: p99 820 ms on PostgreSQL breached the latency budget; multi-region writes needed."},
    {"id": "f17", "episode": "e5", "date": "2026-03-03", "kind": "decision",
     "entity": "caching", "predicate": "provider", "value": "Redis",
     "statement": "Redis is used for sessions and rate limiting.",
     "decided_by": "ken", "depends_on": ["f16"], "supersedes": None, "reason": None},
    # --- Episode 6 ---
    {"id": "f18", "episode": "e6", "date": "2026-03-17", "kind": "fact",
     "entity": "support", "predicate": "top_ticket_cause", "value": "password resets, 31% of tickets",
     "statement": "Password resets account for 31% of all support tickets in the beta.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f19", "episode": "e6", "date": "2026-03-17", "kind": "decision",
     "entity": "auth", "predicate": "method", "value": "magic link + passkeys",
     "statement": "Authentication is magic links plus passkeys; passwords are removed.",
     "decided_by": "ken", "depends_on": ["f18"], "supersedes": "f06",
     "reason": "Password resets caused 31% of support tickets (f18)."},
    {"id": "f20", "episode": "e6", "date": "2026-03-17", "kind": "decision",
     "entity": "notifications", "predicate": "email_provider", "value": "Resend",
     "statement": "Transactional email (including magic links) goes through Resend.",
     "decided_by": "yuki", "depends_on": ["f19"], "supersedes": None, "reason": None},
    # --- Episode 7 ---
    {"id": "f21", "episode": "e7", "date": "2026-04-07", "kind": "fact",
     "entity": "users", "predicate": "beta_composition", "value": "78% solo freelancers",
     "statement": "78% of the 120 beta users are solo freelancers, and most found per-seat pricing confusing.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f22", "episode": "e7", "date": "2026-04-07", "kind": "decision",
     "entity": "pricing", "predicate": "model", "value": "usage-based EUR 0.40 per invoice",
     "statement": "Pricing is usage-based: EUR 0.40 per invoice issued, no per-seat fee.",
     "decided_by": "mara", "depends_on": ["f21"], "supersedes": "f10",
     "reason": "Beta research f21: solo freelancers found per-seat pricing confusing."},
    {"id": "f23", "episode": "e7", "date": "2026-04-07", "kind": "decision",
     "entity": "search", "predicate": "engine", "value": "Typesense",
     "statement": "Invoice search is powered by Typesense.",
     "decided_by": "ken", "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f24", "episode": "e7", "date": "2026-04-07", "kind": "fact",
     "entity": "users", "predicate": "beta_cohort_size", "value": "120 users",
     "statement": "The closed beta cohort has 120 users.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    # --- Episode 8 (Beacon takes over) ---
    {"id": "f25", "episode": "e8", "date": "2026-04-21", "kind": "fact",
     "entity": "hosting", "predicate": "cost_projection", "value": "EUR 1900/month on Fly.io",
     "statement": "At launch scale, Fly.io is projected to cost EUR 1900 per month.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f26", "episode": "e8", "date": "2026-04-21", "kind": "decision",
     "entity": "hosting", "predicate": "platform", "value": "Hetzner + Coolify",
     "statement": "Hosting moves to Hetzner with Coolify for deployment.",
     "decided_by": "ken", "depends_on": ["f25"], "supersedes": "f03",
     "reason": "Cost projection f25: Fly.io would cost EUR 1900/month at launch scale."},
    {"id": "f27", "episode": "e8", "date": "2026-04-21", "kind": "decision",
     "entity": "backups", "predicate": "policy", "value": "daily snapshots, 30-day retention",
     "statement": "Backups are daily snapshots with 30-day retention, stored in the S3 bucket.",
     "decided_by": "ken", "depends_on": ["f13", "f26"], "supersedes": None, "reason": None},
    # --- Episode 9 ---
    {"id": "f28", "episode": "e9", "date": "2026-05-05", "kind": "decision",
     "entity": "mobile", "predicate": "scope", "value": "PWA only",
     "statement": "Mobile at launch is a PWA only; no native apps, to protect the launch deadline.",
     "decided_by": "yuki", "depends_on": ["f04"], "supersedes": None, "reason": None},
    {"id": "f29", "episode": "e9", "date": "2026-05-05", "kind": "fact",
     "entity": "users", "predicate": "waitlist_geography", "value": "38% US-based",
     "statement": "38% of the launch waitlist is US-based.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f30", "episode": "e9", "date": "2026-05-05", "kind": "decision",
     "entity": "currency", "predicate": "support", "value": "EUR + USD",
     "statement": "Launch currencies are EUR and USD.",
     "decided_by": "mara", "depends_on": ["f29"], "supersedes": "f07",
     "reason": "Waitlist data f29: 38% of demand is US-based."},
    {"id": "f31", "episode": "e9", "date": "2026-05-05", "kind": "fact",
     "entity": "discount-policy", "predicate": "approved_discount", "value": "40% for client Nordwind",
     "value_num": 40, "conflict_group": "discount_percent",
     "statement": "Client Nordwind approved a 40% discount. (Recorded by Beacon from an email thread; the email actually concerned a delivery timeline, not a discount.)",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    # --- Episode 10 ---
    {"id": "f32", "episode": "e10", "date": "2026-05-12", "kind": "correction",
     "entity": "discount-policy", "predicate": "approved_discount", "value": "retracted: no 40% discount was approved",
     "statement": "Correction: the Nordwind email approved a 40% faster delivery timeline, not a discount. The 40% discount fact is retracted; the 15% cap stands.",
     "decided_by": "mara", "depends_on": ["f11"], "supersedes": "f31",
     "reason": "Re-reading the source email showed it concerned delivery timelines; f31 was a misreading."},
    # --- Episode 11 ---
    {"id": "f33", "episode": "e11", "date": "2026-05-19", "kind": "decision",
     "entity": "api", "predicate": "versioning", "value": "URL versioning (/v1)",
     "statement": "The REST API uses URL versioning, starting at /v1.",
     "decided_by": "ken", "depends_on": ["f12"], "supersedes": None, "reason": None},
    {"id": "f34", "episode": "e11", "date": "2026-05-19", "kind": "decision",
     "entity": "support", "predicate": "tool", "value": "Plain",
     "statement": "Support inbox is handled in Plain.",
     "decided_by": "yuki", "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f35", "episode": "e11", "date": "2026-05-19", "kind": "fact",
     "entity": "launch", "predicate": "readiness", "value": "214 of 230 checklist items done",
     "statement": "Launch readiness: 214 of 230 checklist items are complete.",
     "decided_by": None, "depends_on": [], "supersedes": None, "reason": None},
    {"id": "f36", "episode": "e11", "date": "2026-05-19", "kind": "fact",
     "entity": "billing", "predicate": "settlement", "value": "EUR and USD via Stripe",
     "statement": "With USD added at launch, Stripe settles both EUR and USD for Lantern.",
     "decided_by": None, "depends_on": ["f08", "f30"], "supersedes": None, "reason": None},
]

ARTIFACTS = [
    {"id": "a1", "name": "ADR-001: database choice", "kind": "document", "episode": "e1", "facts": ["f02"]},
    {"id": "a2", "name": "Load test report 2026-03", "kind": "report", "episode": "e5", "facts": ["f15", "f16"]},
    {"id": "a3", "name": "Pricing memo v2", "kind": "document", "episode": "e7", "facts": ["f22"]},
    {"id": "a4", "name": "Infra cost projection sheet", "kind": "spreadsheet", "episode": "e8", "facts": ["f25", "f26"]},
]

EPISODE_PEOPLE = {
    "e1": ["mara", "ken"], "e2": ["mara", "ken"], "e3": ["mara", "ken"],
    "e4": ["ken", "yuki"], "e5": ["ken"], "e6": ["ken", "yuki"],
    "e7": ["mara", "ken"], "e8": ["ken"], "e9": ["mara", "yuki"],
    "e10": ["mara"], "e11": ["ken", "yuki", "mara"],
}


def valid_to_map():
    """fact id -> date it stopped being valid (the date of its superseder)."""
    out = {}
    for f in FACTS:
        if f["supersedes"]:
            out[f["supersedes"]] = f["date"]
    return out
