"""Tests for the snapshot-format compatibility tool (onefilebrain.compat).

The cross-version claim itself (relate 1.5.0 detects v9, ports, and the
ported store opens under 1.5.0 with an identical fingerprint) is an
environment test run by hand against a relate-db==1.5.0 venv and is
recorded in docs/compat-verification.md; these unit tests pin the
parts that must hold under the installed relate.
"""

import json
import os

import pytest

from onefilebrain import compat
from onefilebrain.ingest import build, export_cypher
from onefilebrain import world


def _build_store(tmp_path):
    store = str(tmp_path / "memory.rl")
    cypher = str(tmp_path / "world.cypher")
    build(store, wm=world)
    export_cypher(cypher, wm=world)
    return store, cypher


def test_fingerprint_counts_match_known_store(tmp_path):
    store, _ = _build_store(tmp_path)
    fp = compat.fingerprint(store)
    assert fp["nodes"] == 74
    assert fp["relationships"] == 166
    assert len(fp["sha256"]) == 64


def test_port_reproduces_identical_fingerprint(tmp_path):
    store, cypher = _build_store(tmp_path)
    manifest = str(tmp_path / "memory.digest.json")
    compat.write_manifest(store, manifest)
    out = str(tmp_path / "ported.rl")
    fp = compat.port(cypher, out)
    expected = compat.fingerprint(store)
    assert fp == expected
    ok, _, _ = compat.check_manifest(out, manifest)
    assert ok


def test_port_refuses_to_overwrite(tmp_path):
    _, cypher = _build_store(tmp_path)
    out = str(tmp_path / "ported.rl")
    compat.port(cypher, out)
    with pytest.raises(FileExistsError):
        compat.port(cypher, out)


def test_inspect_openable_store(tmp_path):
    store, _ = _build_store(tmp_path)
    info = compat.inspect(store)
    assert info["opens_with_installed_relate"] is True
    assert info["snapshot_version"] is None


def test_version_parsed_from_engine_error():
    # The exact message relate-db 1.5.0 raises for a v9 snapshot.
    msg = "storage error: unsupported snapshot version 9"
    m = compat._VERSION_RE.search(msg)
    assert m and int(m.group(1)) == 9


def test_manifest_records_counts_and_hash(tmp_path):
    store, _ = _build_store(tmp_path)
    manifest = str(tmp_path / "m.json")
    data = compat.write_manifest(store, manifest)
    with open(manifest) as fh:
        on_disk = json.load(fh)
    assert on_disk == data
    assert on_disk["nodes"] == 74 and on_disk["relationships"] == 166
    assert os.path.exists(manifest)
