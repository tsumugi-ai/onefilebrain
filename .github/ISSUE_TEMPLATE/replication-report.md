---
name: Replication report
about: Report an independent run of the sealed benchmarks (matching or not)
title: "Replication: "
labels: replication
---

**Environment**
- OS:
- Python version:
- Machine (CPU / RAM):

**Commit you ran**
<!-- `git rev-parse HEAD` -->

**What you ran**
- [ ] `make setup && make build`
- [ ] `make test`
- [ ] `make benchmark`
- [ ] `git diff --exit-code benchmark/` (empty = byte-identical)

**Result**
<!-- Your headline numbers, and whether the regenerated results were
byte-identical to the committed ones. If anything differed or failed,
paste the relevant output — differing results are as welcome as
matching ones. -->
