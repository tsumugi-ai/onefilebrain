import os
import subprocess
import sys

ROOT = os.path.join(os.path.dirname(__file__), "..")


def test_switch_demo_three_processes(tmp_path):
    store = str(tmp_path / "handover.rl")
    script = os.path.join(ROOT, "agents", "switch_demo.py")
    proc = subprocess.run([sys.executable, script, store],
                          capture_output=True, text=True, timeout=600)
    assert proc.returncode == 0, proc.stderr
    out = proc.stdout
    # Beacon (process 2) answers about Atlas's sessions
    assert "CockroachDB" in out
    # Atlas (process 3) answers about Beacon's appended episode e8
    assert "Hetzner + Coolify" in out
    assert "zero conversion" in out
    assert os.path.isfile(store)
