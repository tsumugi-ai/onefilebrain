PY ?= python3
export PYTHONPATH := src

.PHONY: setup build benchmark demo test switch clean

setup:  ## install dependencies (relate-db, pytest)
	$(PY) -m pip install -r requirements.txt

build:  ## (re)build the persistent memory store + Cypher export
	$(PY) -m onefilebrain.ingest --out data/memory.rl --cypher data/world.cypher

benchmark:  ## run the sealed benchmark (refuses if questions.json changed)
	$(PY) -m onefilebrain.benchmark --store data/memory.rl \
		--questions benchmark/questions.json --out benchmark/results.md \
		--sealed-hash 00965608eab5baa0899e71eca29ee7d3db7da2cd1d724baf1ae900cdf6863037

switch:  ## cross-process, cross-agent handover proof
	$(PY) agents/switch_demo.py

demo:  ## serve the browser demo (real Relate WASM engine, no build step)
	cd demo && ./serve.sh

test:  ## run the test suite
	$(PY) -m pytest tests/ -q

clean:
	rm -f agents/handover.rl
