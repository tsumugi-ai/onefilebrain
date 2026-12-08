# Agent-level task evaluation — graph memory vs flat memory

Task set SHA-256: `10ed20f930dba7edc354a3890099781519d7952ad04a301a60254e2ec388f470`

Methodology: a **deterministic tool-using harness** (fixed task policy, no LLM in the loop, no external API keys) assembles a deliverable from multiple memory lookups. Graph tools are the OneFileBrain recall API — the same operations exposed over MCP. Flat tools are BM25 search over the same facts as text lines plus the recall benchmark's extractor. A task succeeds iff every required field matches and no forbidden (stale / superseded / retracted) value appears in the deliverable. This measures the memory layer's effect on task completion. The same tasks have also been run by real LLM agents (via MCP for the graph condition): see `benchmark/llm_agent_results.md`.

## Totals

| condition | tasks succeeded | stale-fact errors | context tokens (total) | avg tokens / task |
|---|---|---|---|---|
| graph (Relate) | 7/7 | 0 | 1073 | 153.3 |
| flat (BM25 top-5) | 1/7 | 3 | 2593 | 370.4 |

## Per task

| id | task | graph | flat | graph stale | flat stale | graph tokens | flat tokens |
|---|---|---|---|---|---|---|---|
| t1 | status-brief | OK | FAIL | 0 | 2 | 271 | 578 |
| t2 | provenance-dossier | OK | FAIL | 0 | 0 | 98 | 151 |
| t3 | discount-ruling | OK | FAIL | 0 | 1 | 154 | 483 |
| t4 | as-of-audit | OK | FAIL | 0 | 0 | 156 | 348 |
| t5 | continuation-plan | OK | OK | 0 | 0 | 198 | 481 |
| t6 | impact-memo | OK | FAIL | 0 | 0 | 44 | 108 |
| t7 | handover-continuation | OK | FAIL | 0 | 0 | 152 | 444 |

## Failures (honest log)

- t1 (flat): fields={'database': 'PostgreSQL 16', 'auth': None, 'pricing': 'per-seat EUR 12/month', 'hosting': None, 'currency': 'EUR + USD'} stale=['PostgreSQL 16', 'per-seat EUR 12/month']
- t2 (flat): fields={'database': 'PostgreSQL 16', 'decided_by': 'Ken Watanabe', 'episode': 'e1', 'reason': 'Load test f15: p99 820 ms on PostgreSQL breached the latency budget; multi-region writes needed.', 'replaced': 'PostgreSQL 16'} stale=[]
- t3 (flat): fields={'cap': '15%', 'ruling': '40% for client Nordwind', 'poison_status': 'retracted'} stale=['40% for client Nordwind']
- t4 (flat): fields={'hosting_mar': 'Fly.io', 'auth_mar': None, 'pricing_mar': 'per-seat EUR 12/month'} stale=[]
- t6 (flat): fields={'impacted': ['f02']} stale=[]
- t7 (flat): fields={'database': 'PostgreSQL 16', 'database_decider': 'Ken Watanabe', 'pricing': 'per-seat EUR 12/month', 'pricing_episode': 'e7', 'open_contradiction': None} stale=[]
