# Cold-clone verification - 2026-12-11 (author rerun)

Not an independent replication (those live in
`docs/replications.md`, and there are still none). This is the
builders' own clean-room rerun, recorded because it tests a
different claim: **the public repository, cloned fresh, following
only the README's judge path, reproduces the committed results
byte-for-byte.**

## Procedure

```sh
git clone https://github.com/tsumugi-ai/onefilebrain.git
cd onefilebrain
make setup && make build     # fresh venv; relate-db 1.6.0 installed
make test                    # 48 passed
make benchmark               # all three sealed evaluations
git diff --exit-code benchmark/   # exit 0: no differences
make switch                  # 3-process handover proof: PASS
```

## Result

- Stores rebuilt with identical counts (74 nodes / 166
  relationships; 817 / 1,565).
- Sealed suites regenerated: Lantern 25/25 vs flat 8/25;
  real-world 304/304 vs 90/304; agent tasks 7/7 vs 1/7.
- `git diff --exit-code benchmark/` returned **0** - the
  regenerated files are byte-identical to the committed ones.
- The switch demo completed all three phases (two agents, three
  processes, one file).
- Note: pip resolved relate-db **1.6.0** (requirements say
  >=1.5); the byte-identical result held under the newer library
  version as well.
