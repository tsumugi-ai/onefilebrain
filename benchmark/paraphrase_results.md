# Paraphrase probe — the front door on phrasings the eval never showed it

Author-written rewordings of sealed-suite questions
(`benchmark/paraphrase_probe.json`; the sealed files are
untouched). **Not sealed, not independent**: the author wrote
the rewordings knowing the expected values. Its job is narrow
— the hybrid slot ranking was revised by error analysis on
the sealed wording, and this checks that the revision did not
just memorise that wording. Value accuracy only.

**Hybrid: 11/17 — retrieval-only: 6/17** on the reworded questions.

| id | based on | reworded question | expected | hybrid | retrieval-only |
|---|---|---|---|---|---|
| pp01 | q01 | Which database engine is Lantern running on at the moment? | CockroachDB | ✓ CockroachDB | ✓ CockroachDB |
| pp02 | q02 | What's the sign-in method for users these days? | magic link + passkeys | ✓ magic link + passkeys | ✗ daily snapshots, 30-day retention |
| pp03 | q03 | How does the pricing work currently? | usage-based EUR 0.40 per invoice | ✓ usage-based EUR 0.40 per invoice | ✗ per-seat EUR 12/month |
| pp04 | q04 | Where does the project live now, hosting-wise? | Hetzner + Coolify | ✓ Hetzner + Coolify | ✓ Hetzner + Coolify |
| pp05 | q06 | What's the biggest discount we're allowed to offer? | 15% | ✗ retracted: no 40% discount was approved | ✗ retracted: no 40% discount was approved |
| pp06 | q07 | What discount did Nordwind get approved for? | retracted: no 40% discount was approved | ✓ retracted: no 40% discount was approved | ✓ retracted: no 40% discount was approved |
| pp07 | q09 | During which work session did the pricing change happen? | usage-based EUR 0.40 per invoice | ✓ usage-based EUR 0.40 per invoice | ✗ Redis |
| pp08 | q11 | Who was it that put the cap on discounts? | 15% | ✗ retracted: no 40% discount was approved | ✗ retracted: no 40% discount was approved |
| pp09 | rq01 | Who currently leads the government in the UK? | Keir Starmer | ✗ Oklahoma City Thunder | ✗ Dara Khosrowshahi |
| pp10 | rq05 | Who heads the German government at present? | Friedrich Merz | ✗ Elon Musk | ✗ Elon Musk |
| pp11 | rq07 | Tell me the latest Python version that counts as a feature release. | Python 3.14 | ✓ Python 3.14 | ✓ Python 3.14 |
| pp12 | rq09 | Which Ubuntu LTS is current? | Ubuntu 24.04 LTS (Noble Numbat) | ✓ Ubuntu 24.04 LTS (Noble Numbat) | ✓ Ubuntu 24.04 LTS (Noble Numbat) |
| pp13 | rq13 | Who won the most recent NBA championship? | Oklahoma City Thunder | ✓ Oklahoma City Thunder | ✗ Denver Nuggets |
| pp14 | rq14 | Which club won the Champions League most recently? | Paris Saint-Germain | ✓ Paris Saint-Germain | ✗ Manchester City |
| pp15 | rq99 | Who are the current Formula One constructors' champions? | McLaren | ✓ McLaren | ✓ McLaren |
| pp16 | rq102 | Who holds the European Championship title in football right now? | Spain | ✗ Christine Lagarde | ✗ Christine Lagarde |
| pp17 | rq109 | Which franchise lifted the IPL trophy most recently? | Royal Challengers Bengaluru | ✗ Fernando Mendoza | ✗ Travis Hunter |

## Probe failures (honest log)

- pp05 (rewords q06): "What's the biggest discount we're allowed to offer?" — expected '15%', hybrid answered 'retracted: no 40% discount was approved'
- pp08 (rewords q11): "Who was it that put the cap on discounts?" — expected '15%', hybrid answered 'retracted: no 40% discount was approved'
- pp09 (rewords rq01): "Who currently leads the government in the UK?" — expected 'Keir Starmer', hybrid answered 'Oklahoma City Thunder'
- pp10 (rewords rq05): "Who heads the German government at present?" — expected 'Friedrich Merz', hybrid answered 'Elon Musk'
- pp16 (rewords rq102): "Who holds the European Championship title in football right now?" — expected 'Spain', hybrid answered 'Christine Lagarde'
- pp17 (rewords rq109): "Which franchise lifted the IPL trophy most recently?" — expected 'Royal Challengers Bengaluru', hybrid answered 'Fernando Mendoza'
