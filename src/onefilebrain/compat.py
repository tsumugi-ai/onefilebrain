"""Snapshot format compatibility for OneFileBrain stores.

The friction this module removes
--------------------------------
A Relate snapshot (``.rl``) is written in a versioned storage format.
relate-db 1.6.0 writes snapshot format **v9**; the Relate CLI v1.5.0
refuses to open it::

    storage error: unsupported snapshot version 9

That was found during the LLM-agent evaluation (the MCP server had to
be pointed at a store rebuilt from the shipped Cypher export — see
``benchmark/llm_agent_results.md``). Rebuilding by hand works, but it
was a manual, unverified step. This module turns it into a checked,
one-command operation:

- ``inspect``  — report whether the *installed* relate can open a
  snapshot, and if not, which snapshot version it carries (parsed
  from the engine's own error, not from header bytes).
- ``port``     — rebuild a snapshot from its shipped Cypher export
  using whatever relate version is installed, producing a snapshot
  in *that* version's format, readable by that version's tooling.
- ``verify``   — prove the ported store is the same store: a
  canonical content fingerprint (SHA-256 over every node's labels +
  properties and every relationship's type + endpoints + properties,
  independent of internal ids) must match the manifest recorded next
  to the committed snapshot.

Usage::

    python -m onefilebrain.compat inspect data/memory.rl
    python -m onefilebrain.compat port --cypher data/world.cypher \
        --out ~/memory_cli15.rl --verify data/memory.digest.json
    python -m onefilebrain.compat fingerprint data/memory.rl \
        --write data/memory.digest.json
"""

import argparse
import hashlib
import importlib.metadata
import json
import os
import re

import relate

from .model import connect, rows

_VERSION_RE = re.compile(r"unsupported snapshot version (\d+)")


def relate_version():
    try:
        return importlib.metadata.version("relate-db")
    except importlib.metadata.PackageNotFoundError:
        return "unknown"


def unsupported_snapshot_version(path):
    """Snapshot format version of `path` if the installed relate is too
    old to open it; None if it opens fine.

    The version is taken from the storage engine's own error message —
    the file header does not expose it at a stable offset.
    """
    try:
        conn = relate.connect(path)
        conn.close()
        return None
    except Exception as exc:  # relate OperationalError, message carries it
        m = _VERSION_RE.search(str(exc))
        if m:
            return int(m.group(1))
        raise


def inspect(path):
    version = unsupported_snapshot_version(path)
    return {
        "path": path,
        "relate_version": relate_version(),
        "opens_with_installed_relate": version is None,
        "snapshot_version": version,
    }


# --------------------------------------------------------------------------
# Canonical content fingerprint
# --------------------------------------------------------------------------

def _canon(value):
    """Deterministic JSON-able rendering of a relate property value."""
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple)):
        return [_canon(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _canon(value[k]) for k in sorted(value, key=str)}
    iso = getattr(value, "isoformat", None)
    if callable(iso):  # dates, datetimes, times, durations render stably
        return {"$temporal": f"{type(value).__name__}:{iso()}"}
    return {"$repr": repr(value)}


def _node_key(labels, props):
    return json.dumps(
        {"labels": sorted(labels), "props": _canon(dict(props))},
        sort_keys=True, ensure_ascii=False, separators=(",", ":"),
    )


def fingerprint(path):
    """Content fingerprint of a store: counts + SHA-256 over the
    canonical multiset of nodes and relationships. Two stores with the
    same fingerprint hold the same facts, whatever engine version or
    internal id assignment produced them."""
    conn = connect(path)
    cur = conn.cursor()
    node_keys = []
    key_by_internal_id = {}
    for rec in rows(cur, "MATCH (n) RETURN n"):
        node = rec["n"]
        key = _node_key(node.labels, node.properties)
        node_keys.append(key)
        # Relationships name their endpoints by content, not by id.
        key_by_internal_id[node.id] = key
    rel_keys = []
    for rec in rows(cur, "MATCH (a)-[r]->(b) RETURN r, a, b"):
        rel = rec["r"]
        rel_keys.append(json.dumps(
            {
                "type": rel.type,
                "start": key_by_internal_id[rel.start],
                "end": key_by_internal_id[rel.end],
                "props": _canon(dict(rel.properties)),
            },
            sort_keys=True, ensure_ascii=False, separators=(",", ":"),
        ))
    conn.close()
    digest = hashlib.sha256()
    for key in sorted(node_keys):
        digest.update(b"N" + key.encode("utf-8") + b"\n")
    for key in sorted(rel_keys):
        digest.update(b"R" + key.encode("utf-8") + b"\n")
    return {
        "nodes": len(node_keys),
        "relationships": len(rel_keys),
        "sha256": digest.hexdigest(),
    }


def write_manifest(store_path, manifest_path):
    fp = fingerprint(store_path)
    manifest = {
        "store": os.path.basename(store_path),
        "recorded_with_relate": relate_version(),
        **fp,
    }
    with open(manifest_path, "w") as fh:
        json.dump(manifest, fh, indent=2, ensure_ascii=False)
        fh.write("\n")
    return manifest


def check_manifest(store_path, manifest_path):
    with open(manifest_path) as fh:
        manifest = json.load(fh)
    fp = fingerprint(store_path)
    ok = all(fp[k] == manifest[k] for k in ("nodes", "relationships", "sha256"))
    return ok, fp, manifest


# --------------------------------------------------------------------------
# Porting: rebuild a snapshot from a Cypher export with the installed relate
# --------------------------------------------------------------------------

def load_cypher(conn, cypher_path):
    """Execute a OneFileBrain Cypher export (one statement per line,
    ``//`` comments) against an open connection."""
    cur = conn.cursor()
    executed = 0
    with open(cypher_path) as fh:
        for line in fh:
            stmt = line.strip()
            if not stmt or stmt.startswith("//"):
                continue
            if stmt.endswith(";"):
                stmt = stmt[:-1]
            cur.execute(stmt)
            executed += 1
    return executed


def port(cypher_path, out_path):
    """Rebuild a store from `cypher_path` into `out_path` using the
    installed relate. Refuses to overwrite an existing file."""
    if os.path.exists(out_path):
        raise FileExistsError(f"refusing to overwrite existing store: {out_path}")
    conn = relate.connect(out_path)
    try:
        load_cypher(conn, cypher_path)
        conn.commit()
    finally:
        conn.close()
    return fingerprint(out_path)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="onefilebrain.compat")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("inspect", help="can the installed relate open this snapshot?")
    p.add_argument("store")

    p = sub.add_parser("fingerprint", help="content fingerprint of a store")
    p.add_argument("store")
    p.add_argument("--write", metavar="MANIFEST", help="also write a manifest JSON")

    p = sub.add_parser("port", help="rebuild a store from a Cypher export")
    p.add_argument("--cypher", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--verify", metavar="MANIFEST",
                   help="manifest JSON the ported store must match")

    p = sub.add_parser("verify", help="check a store against a manifest")
    p.add_argument("store")
    p.add_argument("manifest")

    args = ap.parse_args(argv)

    if args.cmd == "inspect":
        info = inspect(args.store)
        print(json.dumps(info, indent=2))
        if not info["opens_with_installed_relate"]:
            print(
                f"hint: snapshot format v{info['snapshot_version']} is newer than "
                f"relate {info['relate_version']} can read. Port it from the "
                "shipped Cypher export: python -m onefilebrain.compat port "
                "--cypher <export.cypher> --out <new.rl> --verify <manifest>"
            )
        return 0

    if args.cmd == "fingerprint":
        if args.write:
            print(json.dumps(write_manifest(args.store, args.write), indent=2))
        else:
            print(json.dumps(fingerprint(args.store), indent=2))
        return 0

    if args.cmd == "port":
        fp = port(args.cypher, args.out)
        print(f"ported {args.cypher} -> {args.out} "
              f"(relate {relate_version()}): "
              f"{fp['nodes']} nodes, {fp['relationships']} relationships")
        if args.verify:
            ok, _, manifest = check_manifest(args.out, args.verify)
            print(f"manifest check: {'PASS' if ok else 'FAIL'} "
                  f"(expected sha256 {manifest['sha256'][:16]}…, "
                  f"got {fp['sha256'][:16]}…)")
            return 0 if ok else 1
        return 0

    if args.cmd == "verify":
        ok, fp, manifest = check_manifest(args.store, args.manifest)
        print(f"{args.store}: {'PASS' if ok else 'FAIL'} — "
              f"{fp['nodes']}/{manifest['nodes']} nodes, "
              f"{fp['relationships']}/{manifest['relationships']} relationships, "
              f"sha256 {'match' if fp['sha256'] == manifest['sha256'] else 'MISMATCH'}")
        return 0 if ok else 1

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
