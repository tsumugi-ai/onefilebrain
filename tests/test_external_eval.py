"""Unit tests for the external (LongMemEval) benchmark's scoring rules.

Only the deterministic helpers are tested here; the dataset itself is
not committed (278 MB) and the full run is a benchmark, not a test.
"""

import importlib.util
import os

_PATH = os.path.join(os.path.dirname(__file__), "..", "benchmark", "external_eval.py")
_spec = importlib.util.spec_from_file_location("external_eval", _PATH)
ext = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ext)


def test_normalize_strips_punctuation_and_case():
    assert ext.normalize("The Glass Menagerie!") == "the glass menagerie"
    assert ext.normalize("Paid $1,250.50 total") == "paid 1250 50 total"


def test_answer_key_strips_leading_article():
    assert ext.answer_key("The Great Gatsby") == "great gatsby"
    assert ext.answer_key("Target") == "target"


def test_turn_lines_format():
    inst = {"haystack_dates": ["2023/05/20"], "haystack_session_ids": ["s1"],
            "haystack_sessions": [[{"role": "user", "content": "hi"},
                                   {"role": "assistant", "content": "hello"}]]}
    lines = ext.turn_lines(inst)
    assert lines[0] == ("s1#0", 0, 0, "[2023/05/20] user: hi")
    assert lines[1][0] == "s1#1"


def test_session_expansion_includes_seed_turn(tmp_path):
    """Regression: Cypher relationship uniqueness in the chained
    IN_SESSION pattern excludes the seed turn itself; the expansion
    must add it back explicitly."""
    inst = {"question_id": "t1", "question_type": "single-session-user",
            "question": "q", "answer": "hello",
            "question_date": "2023/06/01",
            "haystack_dates": ["2023/05/20"], "haystack_session_ids": ["s1"],
            "haystack_sessions": [[{"role": "user", "content": "hi"},
                                   {"role": "assistant", "content": "hello"}]]}
    ext.sid_order = {"s1": 0}
    conn, _ = ext.build_store(inst, str(tmp_path / "t.rl"))
    cur = conn.cursor()
    lines = ext.graph_context(cur, ["s1#0"], "session")
    conn.close()
    assert any("user: hi" in ln for ln in lines)
    assert any("assistant: hello" in ln for ln in lines)
