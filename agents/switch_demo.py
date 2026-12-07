"""Switch-agent demo: one file, two agents, three processes.

Phase A (process 1, agent Atlas)  : writes episodes e1-e7 into memory.rl.
Phase B (process 2, agent Beacon) : opens the SAME file, answers questions
                                    about sessions it never ran, then
                                    appends its own episode e8 to the file.
Phase C (process 3, agent Atlas)  : reopens the file and answers a
                                    question about Beacon's episode e8.

No conversion, no export/import, no shared code path between phases other
than the .rl file itself: each phase is a separate Python process.

Usage:  python agents/switch_demo.py [path-to-store]
Each phase can also be run by hand:
        python agents/switch_demo.py --phase A|B|C <store>
"""

import hashlib
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from onefilebrain import ingest  # noqa: E402
from onefilebrain.recall import Memory  # noqa: E402


def _sha(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()[:16]


def _size(path):
    return os.path.getsize(path)


def phase_a(store):
    print("[Phase A] Agent ATLAS (process 1) writes episodes e1-e7 ...")
    ingest.build(store, episode_ids=["e1", "e2", "e3", "e4", "e5", "e6", "e7"])
    print(f"[Phase A] memory file: {_size(store)} bytes, sha256 {_sha(store)}")
    print("[Phase A] Atlas process exits. The file is all that remains.")


def phase_b(store):
    print("[Phase B] Agent BEACON (process 2) opens the same file cold ...")
    mem = Memory(store)
    a1 = mem.current_fact("database", "engine")
    print(f"[Phase B] Q: What database does the project use?  A: {a1.fields['value']}"
          f"  (proof path: {' -> '.join(a1.paths[0])})")
    a2 = mem.supersession("pricing", "model")
    print(f"[Phase B] Q: Current pricing and what it replaced?  A: {a2.fields['value']}"
          f" supersedes {a2.fields.get('superseded_value')} (episode {a2.fields['episode']},"
          f" decided by {a2.fields['decided_by']})")
    a3 = mem.contradictions(on_date="2026-04-21")
    print(f"[Phase B] Q: Any open contradictions?  A: {a3.fields['pairs'] or 'none'}")
    mem.close()
    print("[Phase B] Beacon now appends its own session (episode e8) to the same file ...")
    ingest.append_episodes(store, ["e8"])
    print(f"[Phase B] memory file: {_size(store)} bytes, sha256 {_sha(store)}")
    print("[Phase B] Beacon process exits.")


def phase_c(store):
    print("[Phase C] Agent ATLAS (process 3) reopens the file ...")
    mem = Memory(store)
    a = mem.supersession("hosting", "platform")
    print(f"[Phase C] Q: Where is the project hosted, and why did it move?"
          f"  A: {a.fields['value']} (recorded in episode {a.fields['episode']} by agent"
          f" {a.fields['agent']}; supersedes {a.fields.get('superseded_value')};"
          f" reason: {a.fields.get('reason')})")
    mem.close()
    print("[Phase C] Atlas never ran episode e8, yet answers from the same file."
          " Portability proven across processes and agents.")


PHASES = {"A": phase_a, "B": phase_b, "C": phase_c}


def main():
    args = sys.argv[1:]
    if args and args[0] == "--phase":
        PHASES[args[1]](args[2])
        return
    store = args[0] if args else os.path.join(os.path.dirname(__file__), "handover.rl")
    if os.path.exists(store):
        os.remove(store)
    print("=== OneFileBrain switch-agent demo ===", flush=True)
    print(f"store: {store}", flush=True)
    for ph in "ABC":
        subprocess.run([sys.executable, os.path.abspath(__file__), "--phase", ph, store],
                       check=True)
    print("=== done: one file, two agents, three processes, zero conversion ===")


if __name__ == "__main__":
    main()
