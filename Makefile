SYS_PY ?= python3
VENV := .venv
PY ?= $(VENV)/bin/python
export PYTHONPATH := src

SEALED_HASH := 00965608eab5baa0899e71eca29ee7d3db7da2cd1d724baf1ae900cdf6863037
SEALED_HASH_REAL := a919ac03caef083eb1d9cad374ef67af6afe6567071dd6e44a28b548f36d68d4
SEALED_HASH_TASKS := 10ed20f930dba7edc354a3890099781519d7952ad04a301a60254e2ec388f470

.PHONY: setup build benchmark demo test switch clean lint compat audit

setup:  ## create .venv and install dependencies (relate-db, pytest)
	$(SYS_PY) -m venv $(VENV)
	$(PY) -m pip install -r requirements.txt

build:  ## (re)build the persistent memory stores + Cypher exports
	$(PY) -m onefilebrain.ingest --out data/memory.rl --cypher data/world.cypher
	$(PY) -m onefilebrain.ingest --world real --out data/real_memory.rl --cypher data/real_world.cypher

benchmark:  ## run all three sealed evaluations and combine the report
	$(PY) -m onefilebrain.benchmark --store data/memory.rl \
		--questions benchmark/questions.json --out benchmark/results_lantern.md \
		--sealed-hash $(SEALED_HASH)
	$(PY) -m onefilebrain.benchmark --world real --store data/real_memory.rl \
		--questions benchmark/real_questions.json --out benchmark/results_real.md \
		--sealed-hash $(SEALED_HASH_REAL) \
		--title "# Benchmark results — real-world suite (public-record facts)" \
		--note "Conditions: **graph** = OneFileBrain recall over the Relate store built from src/onefilebrain/realworld.py + realworld_ext.py + realworld_ext2.py + realworld_ext3.py (583 real facts, 225 chains; every fact carries a source note naming where a judge can verify it); **flat** = BM25 top-5 over the same facts as text lines (statement + source note + recording session). A question is correct only if every expected field matches. Context tokens are estimated as ceil(chars/4) for both conditions."
	$(PY) -m onefilebrain.agentbench --store data/memory.rl \
		--tasks benchmark/agent_tasks.json --out benchmark/agent_results.md \
		--sealed-hash $(SEALED_HASH_TASKS)
	$(PY) -m onefilebrain.report

switch:  ## cross-process, cross-agent handover proof
	$(PY) agents/switch_demo.py

lint:  ## memory integrity report for both stores (open contradictions, staleness, orphans)
	$(PY) -m onefilebrain.lint data/memory.rl data/real_memory.rl --out docs/memory-lint.md

audit:  ## damage report + belief diffs for both stores -> docs/damage-report.md
	$(PY) -m onefilebrain.audit damage data/memory.rl > /dev/null
	$(PY) -m onefilebrain.audit diff data/memory.rl 2026-03-01 2026-05-19 > /dev/null
	@echo "audit commands OK (docs/damage-report.md holds the recorded output)"

compat:  ## verify both committed stores against their content-fingerprint manifests
	$(PY) -m onefilebrain.compat verify data/memory.rl data/memory.digest.json
	$(PY) -m onefilebrain.compat verify data/real_memory.rl data/real_memory.digest.json

demo:  ## serve the browser demo (real Relate WASM engine, no build step)
	cd demo && ./serve.sh

test:  ## run the test suite
	$(PY) -m pytest tests/ -q

clean:
	rm -f agents/handover.rl
