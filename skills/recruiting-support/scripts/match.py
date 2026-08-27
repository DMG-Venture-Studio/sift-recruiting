# /// script
# requires-python = ">=3.11"
# dependencies = ["fastembed>=0.4", "numpy>=1.26"]
# ///
"""Embed the JD pool and match a candidate profile against it — the one job judgment cannot do.

Three subcommands:

    match.py validate <jd.json> [...]   — conformance against the input contract, refusals by name
    match.py match --profile <p.json> [--pool DIR] [--k N] [--json]
    match.py stats [--pool DIR] [--json]

The pool is a directory of JD JSON files (default: ./pool, or $RECRUITING_POOL_DIR). Embeddings
are cached beside the pool in `.embeddings.json`, keyed by each file's content hash, so a match
run only embeds what changed. The scoping verdict this implements: at hundreds of items,
brute-force cosine in-process — no store, no service (see no-infra.md at the plugin root).

Nothing here filters silently: a nonconforming pool file is reported and counted, a preference
that cannot be checked is annotated as exactly that, and the skipped are always named.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import date, datetime, timezone
from pathlib import Path

import numpy as np

MODEL = "BAAI/bge-base-en-v1.5"  # the sift local default family; changing it invalidates the cache
CACHE_NAME = ".embeddings.json"
STALE_DAYS = 60

REQUIRED = ("id", "title", "company", "mandate", "context", "source_url", "retrieved")
ENUMS = {
    "company_type": {"pe_vc_portfolio", "corporate", "consulting", "other"},
    "company_stage": {"hypergrowth", "growth", "established", "turnaround"},
    "seniority": {"c_suite", "evp_svp", "vp"},
    "remote_posture": {"remote_friendly", "hybrid", "onsite"},
}
# Dimensions a preference may name: the enum fields plus the free-string structured fields.
CHECKABLE = set(ENUMS) | {"sector", "functional_focus", "location"}


def contract_errors(record: dict) -> list[str]:
    """Every way `record` fails the input contract, each named — empty means conforming."""
    errors = [f"missing required field {name!r}" for name in REQUIRED if not record.get(name)]
    for field, allowed in ENUMS.items():
        value = record.get(field)
        if value is not None and value not in allowed:
            errors.append(f"{field}={value!r} is not one of {sorted(allowed)} or null")
    evidence = record.get("evidence", [])
    if not isinstance(evidence, list) or any(
        not isinstance(e, dict) or "url" not in e for e in evidence
    ):
        errors.append("evidence must be a list of {url, note} objects")
    retrieved = record.get("retrieved")
    if retrieved:
        try:
            date.fromisoformat(str(retrieved))
        except ValueError:
            errors.append(f"retrieved={retrieved!r} is not an ISO date")
    return errors


def load_pool(pool_dir: Path) -> tuple[list[dict], list[tuple[str, list[str]]]]:
    """Every conforming JD in the pool, plus every rejected file with its named reasons."""
    records, rejected = [], []
    for path in sorted(pool_dir.glob("*.json")):
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            rejected.append((path.name, [f"not valid JSON: {exc}"]))
            continue
        errors = contract_errors(record)
        if errors:
            rejected.append((path.name, errors))
        else:
            record["_file"] = path.name
            records.append(record)
    return records, rejected


def narrative(record: dict) -> str:
    """The text the embedding ranks: title and the two prose fields, nothing structured."""
    return f"{record['title']}. {record['mandate']} {record['context']}"


def _hash(text: str) -> str:
    """Cache key for one record's narrative under the current model."""
    return hashlib.sha256(f"{MODEL}\n{text}".encode()).hexdigest()


def embed_pool(records: list[dict], pool_dir: Path) -> np.ndarray:
    """One normalized vector per record, from cache where the narrative is unchanged."""
    cache_path = pool_dir / CACHE_NAME
    cache: dict[str, list[float]] = {}
    if cache_path.exists():
        cache = json.loads(cache_path.read_text(encoding="utf-8"))
    texts = [narrative(r) for r in records]
    keys = [_hash(t) for t in texts]
    missing = [(i, t) for i, (t, k) in enumerate(zip(texts, keys)) if k not in cache]
    if missing:
        vectors = _embed([t for _, t in missing])
        for (i, _), vec in zip(missing, vectors):
            cache[keys[i]] = vec.tolist()
        kept = set(keys)  # drop entries for records that left the pool, so the cache cannot grow forever
        cache_path.write_text(
            json.dumps({k: v for k, v in cache.items() if k in kept}), encoding="utf-8"
        )
    matrix = np.array([cache[k] for k in keys], dtype=np.float32)
    return matrix / np.linalg.norm(matrix, axis=1, keepdims=True)


def _embed(texts: list[str]) -> list[np.ndarray]:
    """The only call into the model. First use downloads it (~100 MB), announced on stderr."""
    from fastembed import TextEmbedding

    print(f"embedding {len(texts)} text(s) with {MODEL}…", file=sys.stderr)
    return [np.array(v, dtype=np.float32) for v in TextEmbedding(MODEL).embed(texts)]


def annotate(record: dict, preferences: list[dict]) -> list[dict]:
    """Each stated preference against this record: satisfied, missed, or cannot_check."""
    notes = []
    for pref in preferences:
        dimension, value = pref.get("dimension"), pref.get("value")
        if dimension not in CHECKABLE:
            status = "cannot_check"
            detail = f"{dimension!r} is not a structured field the contract carries"
        elif record.get(dimension) is None:
            status = "cannot_check"
            detail = f"the JD file has no {dimension} — enrich it (company-research-moves.md)"
        elif str(record[dimension]).lower() == str(value).lower():
            status, detail = "satisfied", str(record[dimension])
        else:
            status, detail = "missed", f"JD says {record[dimension]!r}"
        notes.append(
            {
                "dimension": dimension,
                "wanted": value,
                "weight": pref.get("weight", "want"),
                "status": status,
                "detail": detail,
            }
        )
    return notes


def cmd_match(args: argparse.Namespace) -> int:
    """Rank the pool against the profile and annotate preferences; never filter silently."""
    profile = json.loads(Path(args.profile).read_text(encoding="utf-8"))
    if not profile.get("narrative"):
        print("refused: the profile has no narrative — the embedding has nothing to match on", file=sys.stderr)
        return 2
    pool_dir = Path(args.pool)
    records, rejected = load_pool(pool_dir)
    if not records:
        print(f"refused: no conforming JD files in {pool_dir} ({len(rejected)} rejected)", file=sys.stderr)
        for name, errors in rejected:
            print(f"  {name}: {'; '.join(errors)}", file=sys.stderr)
        return 2
    matrix = embed_pool(records, pool_dir)
    query = _embed([profile["narrative"]])[0]
    query = query / np.linalg.norm(query)
    scores = matrix @ query
    order = np.argsort(-scores)[: args.k]
    results = [
        {
            "id": records[i]["id"],
            "title": records[i]["title"],
            "company": records[i]["company"],
            "score": round(float(scores[i]), 4),
            "preferences": annotate(records[i], profile.get("preferences", [])),
            "source_url": records[i]["source_url"],
        }
        for i in order
    ]
    payload = {
        "results": results,
        "pool_size": len(records),
        "rejected_files": [{"file": n, "errors": e} for n, e in rejected],
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        for r in results:
            marks = ", ".join(f"{p['dimension']}:{p['status']}" for p in r["preferences"]) or "no preferences stated"
            print(f"{r['score']:.3f}  {r['title']} — {r['company']}  [{marks}]")
        if rejected:
            print(f"\n{len(rejected)} file(s) rejected, not scored:", file=sys.stderr)
            for name, errors in rejected:
                print(f"  {name}: {'; '.join(errors)}", file=sys.stderr)
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    """Conformance for each named file; exit nonzero if any fails, each failure named."""
    failed = False
    for name in args.files:
        record = json.loads(Path(name).read_text(encoding="utf-8"))
        errors = contract_errors(record)
        if errors:
            failed = True
            print(f"{name}: REFUSED — {'; '.join(errors)}")
        else:
            print(f"{name}: conforms")
    return 2 if failed else 0


def cmd_stats(args: argparse.Namespace) -> int:
    """What the pool holds: counts, vocabulary in use, staleness, and the rejected."""
    pool_dir = Path(args.pool)
    records, rejected = load_pool(pool_dir)
    today = datetime.now(timezone.utc).date()
    stale = [
        r["_file"]
        for r in records
        if (today - date.fromisoformat(str(r["retrieved"]))).days > STALE_DAYS
    ]
    payload = {
        "pool_dir": str(pool_dir),
        "conforming": len(records),
        "rejected": [{"file": n, "errors": e} for n, e in rejected],
        "sectors_in_use": sorted({r["sector"] for r in records if r.get("sector")}),
        "company_types": {
            t: sum(1 for r in records if r.get("company_type") == t)
            for t in sorted({r.get("company_type") for r in records} - {None})
        },
        "stale_over_60_days": stale,
    }
    print(json.dumps(payload, indent=2) if args.json else json.dumps(payload, indent=2))
    return 0


def main() -> int:
    """Dispatch. The pool default honors $RECRUITING_POOL_DIR so the MCP server and CLI agree."""
    default_pool = os.environ.get("RECRUITING_POOL_DIR", "pool")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("validate", help="check JD files against the input contract")
    v.add_argument("files", nargs="+")
    v.set_defaults(fn=cmd_validate)
    m = sub.add_parser("match", help="rank the pool against a candidate profile")
    m.add_argument("--profile", required=True)
    m.add_argument("--pool", default=default_pool)
    m.add_argument("--k", type=int, default=10)
    m.add_argument("--json", action="store_true")
    m.set_defaults(fn=cmd_match)
    s = sub.add_parser("stats", help="what the pool holds")
    s.add_argument("--pool", default=default_pool)
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_stats)
    args = parser.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
