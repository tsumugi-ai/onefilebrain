# Benchmark results — graph memory vs flat-text memory

Question set SHA-256: `00965608eab5baa0899e71eca29ee7d3db7da2cd1d724baf1ae900cdf6863037`

Conditions: **graph** = OneFileBrain recall over the Relate store; **flat** = BM25 top-5 over the same facts as text lines. A question is correct only if every expected field matches. Context tokens are estimated as ceil(chars/4) for both conditions.

## Totals

| condition | correct | context tokens (total) | avg tokens / question |
|---|---|---|---|
| graph (Relate) | 25/25 | 1217 | 48.7 |
| flat (BM25 top-5) | 8/25 | 3175 | 127.0 |

## By category

| category | n | graph | flat |
|---|---|---|---|
| current | 7 | 7 | 2 |
| provenance | 4 | 4 | 1 |
| dependency | 4 | 4 | 0 |
| supersession | 3 | 3 | 1 |
| as-of | 3 | 3 | 2 |
| impact | 2 | 2 | 1 |
| contradiction | 2 | 2 | 1 |

## Per question

| id | category | graph | flat | graph tokens | flat tokens |
|---|---|---|---|---|---|
| q01 | current | OK | MISS | 62 | 151 |
| q02 | current | OK | MISS | 54 | 63 |
| q03 | current | OK | MISS | 59 | 116 |
| q04 | current | OK | MISS | 51 | 130 |
| q05 | current | OK | OK | 45 | 118 |
| q06 | current | OK | OK | 54 | 147 |
| q07 | current | OK | MISS | 84 | 157 |
| q08 | provenance | OK | MISS | 62 | 143 |
| q09 | provenance | OK | MISS | 59 | 130 |
| q10 | provenance | OK | OK | 51 | 137 |
| q11 | provenance | OK | MISS | 54 | 140 |
| q12 | dependency | OK | MISS | 27 | 125 |
| q13 | dependency | OK | MISS | 23 | 116 |
| q14 | dependency | OK | MISS | 32 | 115 |
| q15 | dependency | OK | MISS | 19 | 109 |
| q16 | supersession | OK | MISS | 98 | 124 |
| q17 | supersession | OK | OK | 33 | 121 |
| q18 | supersession | OK | MISS | 79 | 129 |
| q19 | as-of | OK | OK | 62 | 130 |
| q20 | as-of | OK | MISS | 52 | 106 |
| q21 | as-of | OK | OK | 59 | 115 |
| q22 | impact | OK | MISS | 44 | 116 |
| q23 | impact | OK | OK | 20 | 134 |
| q24 | contradiction | OK | MISS | 18 | 157 |
| q25 | contradiction | OK | OK | 16 | 146 |

## Graph misses (honest log)

None.

## Flat-baseline misses

- q01 (current): What database does the Lantern project use now? -> got {'value': 'PostgreSQL 16'} from lines ['f02', 'f36', 'f16', 'f32', 'f24']
- q02 (current): How do users authenticate now? -> got {'value': None} from lines ['f24', 'f05', 'f21']
- q03 (current): What is the current pricing model? -> got {'value': 'per-seat EUR 12/month'} from lines ['f10', 'f22', 'f21', 'f29', 'f12']
- q04 (current): Where is the project hosted now? -> got {'value': None} from lines ['f29', 'f12', 'f06', 'f32', 'f07']
- q07 (current): What discount was approved for client Nordwind? -> got {'value': '40% for client Nordwind'} from lines ['f31', 'f32', 'f11', 'f03', 'f06']
- q08 (provenance): Who decided to change the database engine? -> got {'decided_by': 'Ken Watanabe', 'value': 'PostgreSQL 16'} from lines ['f02', 'f16', 'f28', 'f26', 'f25']
- q09 (provenance): In which work session was the pricing model changed? -> got {'episode': None, 'value': 'per-seat EUR 12/month'} from lines ['f21', 'f10', 'f18', 'f05', 'f08']
- q11 (provenance): Who set the maximum discount cap? -> got {'decided_by': 'Mara Lindqvist', 'value': '40%'} from lines ['f32', 'f31', 'f11', 'f24', 'f29']
- q12 (dependency): What evidence and prior facts did the CockroachDB decision depend on? -> got {'depends_on': ['f15']} from lines ['f16', 'f03', 'f15', 'f21', 'f30']
- q13 (dependency): What did the backup policy decision depend on? -> got {'depends_on': ['f03']} from lines ['f03', 'f15', 'f32', 'f24', 'f29']
- q14 (dependency): Trace the full chain: what does the choice of email provider ultimately rest on? -> got {'depends_on': []} from lines ['f15', 'f03', 'f12', 'f08', 'f33']
- q15 (dependency): What research did the usage-based pricing decision depend on? -> got {'depends_on': ['f10']} from lines ['f22', 'f03', 'f29', 'f15', 'f05']
- q16 (supersession): What did CockroachDB replace, and why? -> got {'reason': None, 'superseded_value': None, 'value': 'CockroachDB'} from lines ['f16', 'f30', 'f17', 'f36', 'f21']
- q18 (supersession): What hosting platform did Hetzner replace, and why was it replaced? -> got {'reason': None, 'superseded_value': None, 'value': 'Hetzner + Coolify'} from lines ['f26', 'f08', 'f02', 'f30', 'f17']
- q20 (as-of): How did users authenticate on 2026-03-01? -> got {'value': None} from lines ['f03', 'f15', 'f05', 'f24', 'f21']
- q22 (impact): If the EU-freelancer target segment fact turned out to be wrong, which recorded facts and decisions would have to be revisited? -> got {'impacted': ['f07', 'f14']} from lines ['f14', 'f07', 'f05', 'f26', 'f25']
- q24 (contradiction): On 2026-05-06, was there an unresolved contradiction about the discount policy? -> got {'open_contradiction': 'no'} from lines ['f31', 'f03', 'f32', 'f15', 'f04']
