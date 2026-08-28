# /// script
# requires-python = ">=3.11"
# dependencies = ["fastembed>=0.4", "numpy>=1.26"]
# ///
"""Embed, match, and record — the jobs judgment cannot do, in both directions.

Subcommands:

    match.py validate <file.json> [...]                 — contract conformance (JD or profile,
                                                          auto-detected and named), refusals by name
    match.py match --profile <p.json> [--pool DIR]      — candidate → roles: rank the JD pool
    match.py match --jd <jd.json> [--bench DIR]         — role → bench: rank the candidate profiles
    match.py record --candidate ID --role ID --judgment floated|passed|placed|declined [--note ...]
    match.py stats [--pool DIR] [--bench DIR]

Directions are symmetric on purpose — cosine does not care which side queries — and both use the
same cache, the same annotation, and the same contracts. The pool is a directory of JD files
(default ./pool, or $RECRUITING_POOL_DIR); the bench is a directory of candidate profiles
(default ./profiles, or $RECRUITING_BENCH_DIR). Judgments append to ./judgments.jsonl
(or $RECRUITING_JUDGMENTS) — every floated/passed/placed/declined pair is ground truth, and it
only accumulates if it is recorded the day it happens.

Nothing filters silently: nonconforming files are reported and counted, a stated preference that
cannot be checked is annotated as exactly that, and an unstated preference produces no mark at
all — absence of a mark means "never asked", not "checked and fine".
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
# A domain judgment, not a constant: 60 days suits executive JDs and nothing else. Belongs in the
# config a scoping interview writes; overridable here until the generator renders one (Finding 4,
# field report 2026-08-28).
STALE_DAYS = int(os.environ.get("RECRUITING_STALE_DAYS", "60"))
JUDGMENTS = ("floated", "passed", "placed", "declined")

JD_REQUIRED = ("id", "title", "company", "mandate", "context", "source_url", "retrieved")
PROFILE_REQUIRED = ("id", "narrative")
ENUMS = {
    "company_type": {"pe_vc_portfolio", "corporate", "consulting", "other"},
    "company_stage": {"hypergrowth", "growth", "established", "turnaround"},
    "seniority": {"c_suite", "evp_svp", "vp"},
    "remote_posture": {"remote_friendly", "hybrid", "onsite"},
}
# Dimensions a preference may name: the enum fields plus the free-string structured fields.
CHECKABLE = set(ENUMS) | {"sector", "functional_focus", "location"}


def record_kind(record: dict) -> str:
    """'profile' or 'jd', decided by which contract's spine the record carries."""
    return "profile" if "narrative" in record else "jd"


def contract_errors(record: dict) -> list[str]:
    """Every way `record` fails its contract (JD or profile), each named — empty means conforming."""
    if record_kind(record) == "profile":
        return _profile_errors(record)
    return _jd_errors(record)


def _jd_errors(record: dict) -> list[str]:
    """The JD contract: see references/jd-input-contract.md."""
    errors = [f"missing required field {name!r}" for name in JD_REQUIRED if not record.get(name)]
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


def _profile_errors(record: dict) -> list[str]:
    """The candidate-profile contract: see references/candidate-profile-contract.md."""
    errors = [
        f"missing required field {name!r}" for name in PROFILE_REQUIRED if not record.get(name)
    ]
    for i, pref in enumerate(record.get("preferences", [])):
        where = f"preferences[{i}]"
        if not isinstance(pref, dict):
            errors.append(f"{where} is not an object")
            continue
        for key in ("dimension", "value"):
            if not pref.get(key):
                errors.append(f"{where} is missing {key!r}")
        if pref.get("weight") not in ("must", "want"):
            errors.append(f"{where}.weight={pref.get('weight')!r} is not 'must' or 'want'")
        if pref.get("dimension") and pref["dimension"] not in CHECKABLE:
            errors.append(
                f"{where}.dimension={pref['dimension']!r} is not a structured field the JD "
                f"contract carries ({sorted(CHECKABLE)})"
            )
    return errors


def load_records(directory: Path, kind: str) -> tuple[list[dict], list[tuple[str, list[str]]]]:
    """Every conforming record of `kind` in `directory`, plus every rejection with named reasons.

    A file of the *other* kind is a rejection too ("a profile in the JD pool"), not a silent skip.
    Dotfiles are excluded by contract, not rejected: `Path.glob` matches them (unlike a shell),
    and a tool's own state showing up as a permanent phantom rejection teaches the operator to
    ignore the one channel whose meaning is "go fix this file" (Finding 4, field report
    2026-08-28 — the embedding cache used to live inside the pool and did exactly that).
    """
    records, rejected = [], []
    for path in sorted(directory.glob("*.json")):
        if path.name.startswith("."):
            continue  # never a record; see docstring
        try:
            record = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            rejected.append((path.name, [f"not valid JSON: {exc}"]))
            continue
        if record_kind(record) != kind:
            rejected.append((path.name, [f"looks like a {record_kind(record)}, not a {kind}"]))
            continue
        errors = contract_errors(record)
        if errors:
            rejected.append((path.name, errors))
        else:
            record["_file"] = path.name
            records.append(record)
    return records, rejected


def narrative(record: dict) -> str:
    """The text the embedding ranks — a profile's narrative, or a JD's title plus prose fields."""
    if record_kind(record) == "profile":
        return record["narrative"]
    return f"{record['title']}. {record['mandate']} {record['context']}"


def _hash(text: str) -> str:
    """Cache key for one record's narrative under the current model."""
    return hashlib.sha256(f"{MODEL}\n{text}".encode()).hexdigest()


def cache_path_for(directory: Path) -> Path:
    """The embedding cache for a corpus directory: a SIBLING file, never inside it.

    Derived state written into a directory the loader globs becomes a phantom rejection on every
    later run (Finding 4, field report 2026-08-28). `pool/` caches to `pool.embeddings.json`.
    """
    return directory.parent / f"{directory.name}.embeddings.json"


def embed_records(records: list[dict], cache_dir: Path) -> np.ndarray:
    """One normalized vector per record, from cache where the narrative is unchanged."""
    cache_path = cache_path_for(cache_dir)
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
        kept = set(keys)  # drop entries for records that left, so the cache cannot grow forever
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


def annotate(jd: dict, preferences: list[dict]) -> list[dict]:
    """Each stated candidate preference against one JD: satisfied, missed, or cannot_check.

    Direction-independent on purpose: whichever side queried, the marks always read "the
    candidate's stated preference vs. what this role's file says". A preference the candidate
    never stated produces no mark at all — absence means "never asked", not "fine".
    """
    notes = []
    for pref in preferences:
        dimension, value = pref.get("dimension"), pref.get("value")
        if dimension not in CHECKABLE:
            status = "cannot_check"
            detail = f"{dimension!r} is not a structured field the contract carries"
        elif jd.get(dimension) is None:
            status = "cannot_check"
            detail = f"the JD file has no {dimension} — enrich it (company-research-moves.md)"
        elif str(jd[dimension]).lower() == str(value).lower():
            status, detail = "satisfied", str(jd[dimension])
        else:
            status, detail = "missed", f"JD says {jd[dimension]!r}"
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


def _rank(query_text: str, records: list[dict], cache_dir: Path, k: int) -> list[tuple[dict, float]]:
    """The one similarity computation both directions share."""
    matrix = embed_records(records, cache_dir)
    query = _embed([query_text])[0]
    query = query / np.linalg.norm(query)
    scores = matrix @ query
    return [(records[i], float(scores[i])) for i in np.argsort(-scores)[:k]]


def cmd_match(args: argparse.Namespace) -> int:
    """Rank one side against the other; annotate; report pool size — never a bare rank."""
    if bool(args.profile) == bool(args.jd):
        print("refused: give exactly one of --profile (candidate→roles) or --jd (role→bench)", file=sys.stderr)
        return 2
    if args.profile:
        query = json.loads(Path(args.profile).read_text(encoding="utf-8"))
        target_dir, kind = Path(args.pool), "jd"
    else:
        query = json.loads(Path(args.jd).read_text(encoding="utf-8"))
        target_dir, kind = Path(args.bench), "profile"
    query_errors = contract_errors(query)
    if query_errors:
        print(f"refused: the query record fails its contract — {'; '.join(query_errors)}", file=sys.stderr)
        return 2
    records, rejected = load_records(target_dir, kind)
    if not records:
        print(f"refused: no conforming {kind} files in {target_dir} ({len(rejected)} rejected)", file=sys.stderr)
        for name, errors in rejected:
            print(f"  {name}: {'; '.join(errors)}", file=sys.stderr)
        return 2
    ranked = _rank(narrative(query), records, target_dir, args.k)
    results = []
    for record, score in ranked:
        # marks always read candidate-preferences vs JD-fields, whichever side queried
        jd, prefs = (record, query.get("preferences", [])) if kind == "jd" else (query, record.get("preferences", []))
        results.append(
            {
                "id": record["id"],
                "label": record.get("title") or record["id"],
                "company": record.get("company"),
                "score": round(score, 4),
                "preferences": annotate(jd, prefs),
            }
        )
    payload = {
        "direction": "candidate_to_roles" if kind == "jd" else "role_to_bench",
        "results": results,
        "ranked_from": len(records),
        "rejected_files": [{"file": n, "errors": e} for n, e in rejected],
        "provenance_note": (
            f"rank 1 of {len(records)} means closest of the {len(records)} on file, "
            f"not best in the market"
        ),
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"ranking {len(records)} {kind}(s) — {payload['provenance_note']}")
        for r in results:
            marks = ", ".join(f"{p['dimension']}:{p['status']}" for p in r["preferences"]) or "no stated preferences to check"
            who = f"{r['label']}" + (f" — {r['company']}" if r["company"] else "")
            print(f"{r['score']:.3f}  {who}  [{marks}]")
        if rejected:
            print(f"\n{len(rejected)} file(s) rejected, not ranked:", file=sys.stderr)
            for name, errors in rejected:
                print(f"  {name}: {'; '.join(errors)}", file=sys.stderr)
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    """Conformance for each named file, kind auto-detected and named; nonzero if any fails."""
    failed = False
    for name in args.files:
        record = json.loads(Path(name).read_text(encoding="utf-8"))
        kind = record_kind(record)
        errors = contract_errors(record)
        if errors:
            failed = True
            print(f"{name} ({kind}): REFUSED — {'; '.join(errors)}")
        else:
            print(f"{name} ({kind}): conforms")
    return 2 if failed else 0


def cmd_record(args: argparse.Namespace) -> int:
    """Append one ground-truth judgment: candidate X, role Y, what the human decided."""
    path = Path(args.file)
    entry = {
        "candidate": args.candidate,
        "role": args.role,
        "judgment": args.judgment,
        "note": args.note,
        "recorded": datetime.now(timezone.utc).date().isoformat(),
    }
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    print(f"recorded: {args.candidate} × {args.role} → {args.judgment} ({path})")
    return 0


def cmd_stats(args: argparse.Namespace) -> int:
    """What is on file: pool, bench, staleness, judgments — and everything rejected, named."""
    pool_dir, bench_dir = Path(args.pool), Path(args.bench)
    jds, jd_rejected = load_records(pool_dir, "jd")
    profiles, profile_rejected = (
        load_records(bench_dir, "profile") if bench_dir.exists() else ([], [])
    )
    today = datetime.now(timezone.utc).date()
    judgments_path = Path(os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))
    counts: dict[str, int] = {}
    if judgments_path.exists():
        for line in judgments_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                counts[json.loads(line)["judgment"]] = counts.get(json.loads(line)["judgment"], 0) + 1
    payload = {
        "pool": {
            "dir": str(pool_dir),
            "conforming": len(jds),
            "rejected": [{"file": n, "errors": e} for n, e in jd_rejected],
            "sectors_in_use": sorted({r["sector"] for r in jds if r.get("sector")}),
            "stale_over_60_days": [
                r["_file"]
                for r in jds
                if (today - date.fromisoformat(str(r["retrieved"]))).days > STALE_DAYS
            ],
        },
        "bench": {
            "dir": str(bench_dir),
            "conforming": len(profiles),
            "rejected": [{"file": n, "errors": e} for n, e in profile_rejected],
        },
        "judgments": {"file": str(judgments_path), "counts": counts},
    }
    print(json.dumps(payload, indent=2))
    return 0




# An off-domain floor for calibration: deliberately senior-leadership-register prose from a
# different world, so it measures what register alone buys. The 2026-08-28 field report showed
# register carrying most of a ranking; this probe is how the artifact says so itself.
NULL_PROBE = (
    "An executive pastry chef and culinary director who builds high-performing kitchen brigades "
    "from scratch. Fifteen years leading pastry programs for luxury hotel groups, scaling a "
    "three-outlet dessert operation to eleven, mentoring sous chefs into leadership, and owning "
    "P&L for a category the business had never measured. Wants the next role to be building "
    "again: a growing hospitality group where craft standards and commercial results rise "
    "together, with a seat at the leadership table."
)

TIE_GAP = 0.01  # adjacent scores closer than this are a tie, presented as one


def _spearman(a: np.ndarray, b: np.ndarray) -> float:
    """Rank correlation between two score vectors over the same records."""
    ra = np.argsort(np.argsort(-a)).astype(np.float64)
    rb = np.argsort(np.argsort(-b)).astype(np.float64)
    ra -= ra.mean()
    rb -= rb.mean()
    return float((ra @ rb) / (np.linalg.norm(ra) * np.linalg.norm(rb)))


def _ablate(text: str, terms: list[str]) -> str:
    """The narrative with the supplied domain terms removed, whole-word, case-insensitive."""
    import re

    out = text
    for term in terms:
        out = re.sub(rf"(?i)\b{re.escape(term.strip())}\b", " ", out)
    return re.sub(r"\s+", " ", out).strip()


def cmd_calibrate(args: argparse.Namespace) -> int:
    """Measure whether this ranking means anything, before anyone acts on it.

    Three label-free probes (field report 2026-08-28, Finding 1): score spread and tie structure
    over the real corpus; an off-domain null probe (the floor a ranking must clear); and, when
    the caller supplies the domain vocabulary, an ablation — if removing the domain terms barely
    reorders the ranking, similarity is ranking prose register, and the honest read is
    "similarity shrinks the pool; the structured-field marks do the discriminating."

    The domain terms are the caller's judgment, never guessed here: -\-ablate takes a
    comma-separated list chosen by whoever knows the domain.
    """
    profile = json.loads(Path(args.profile).read_text(encoding="utf-8"))
    errors = contract_errors(profile)
    if errors:
        print(f"refused: the profile fails its contract — {'; '.join(errors)}", file=sys.stderr)
        return 2
    records, rejected = load_records(Path(args.pool), "jd")
    if len(records) < 3:
        print(
            f"refused: {len(records)} conforming record(s) in {args.pool} — calibration over "
            f"fewer than 3 measures nothing",
            file=sys.stderr,
        )
        return 2
    matrix = embed_records(records, Path(args.pool))
    queries = [narrative(profile), NULL_PROBE]
    terms = [t for t in (args.ablate or "").split(",") if t.strip()]
    if terms:
        queries.append(_ablate(narrative(profile), terms))
    vectors = _embed(queries)
    vectors = [v / np.linalg.norm(v) for v in vectors]
    real = matrix @ vectors[0]
    null = matrix @ vectors[1]
    ordered = np.sort(real)[::-1]
    gaps = ordered[:-1] - ordered[1:]
    ties = int((gaps[: min(9, len(gaps))] < TIE_GAP).sum())
    report = {
        "pool_size": len(records),
        "rejected_files": len(rejected),
        "real": {
            "min": round(float(real.min()), 4),
            "max": round(float(real.max()), 4),
            "std": round(float(real.std()), 4),
            "top_gaps": [round(float(g), 4) for g in gaps[:3]],
            "ties_in_top_10": ties,
        },
        "null_probe": {
            "min": round(float(null.min()), 4),
            "max": round(float(null.max()), 4),
        },
        "separation_above_floor": round(float(real.max() - null.max()), 4),
    }
    lines = [
        f"pool: {len(records)} records ({len(rejected)} rejected, not measured)",
        f"real profile: {report['real']['min']}\u2013{report['real']['max']} "
        f"(std {report['real']['std']}); top gaps {report['real']['top_gaps']}; "
        f"{ties} tie(s) inside the top 10 (gap < {TIE_GAP})",
        f"off-domain floor: {report['null_probe']['min']}\u2013{report['null_probe']['max']}; "
        f"separation above it: {report['separation_above_floor']}",
    ]
    if terms:
        ablated = matrix @ vectors[2]
        rho = _spearman(real, ablated)
        top_delta = round(float(ablated.max() - real.max()), 4)
        report["ablation"] = {
            "terms": terms,
            "spearman_vs_real": round(rho, 3),
            "top_score_delta": top_delta,
        }
        verdict = (
            "similarity is ranking register, not domain: treat ranking as pool-shrinking and "
            "lean on the structured-field marks"
            if rho > 0.7
            else "the supplied domain terms carry real ranking weight"
        )
        report["ablation"]["read"] = verdict
        lines.append(
            f"ablation (removed: {', '.join(terms)}): rank correlation {round(rho, 3)} vs the "
            f"real ranking; top score moved {top_delta:+}. {verdict}."
        )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("\n".join(lines))
    return 0


def main() -> int:
    """Dispatch. Directory defaults honor the env vars so the MCP server and CLI agree."""
    default_pool = os.environ.get("RECRUITING_POOL_DIR", "pool")  # noqa: E501 — kept beside bench default
    default_bench = os.environ.get("RECRUITING_BENCH_DIR", "profiles")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    v = sub.add_parser("validate", help="check files against their contract (JD or profile)")
    v.add_argument("files", nargs="+")
    v.set_defaults(fn=cmd_validate)
    m = sub.add_parser("match", help="rank one side against the other")
    m.add_argument("--profile", help="candidate profile → rank the JD pool")
    m.add_argument("--jd", help="JD file → rank the candidate bench")
    m.add_argument("--pool", default=default_pool)
    m.add_argument("--bench", default=default_bench)
    m.add_argument("--k", type=int, default=10)
    m.add_argument("--json", action="store_true")
    m.set_defaults(fn=cmd_match)
    r = sub.add_parser("record", help="append one human judgment on a candidate-role pair")
    r.add_argument("--candidate", required=True)
    r.add_argument("--role", required=True)
    r.add_argument("--judgment", required=True, choices=JUDGMENTS)
    r.add_argument("--note", default=None)
    r.add_argument("--file", default=os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))
    r.set_defaults(fn=cmd_record)
    c = sub.add_parser("calibrate", help="measure whether the ranking means anything")
    c.add_argument("--profile", required=True)
    c.add_argument("--pool", default=default_pool)
    c.add_argument("--ablate", default=None, help="comma-separated domain terms to remove (caller's judgment)")
    c.add_argument("--json", action="store_true")
    c.set_defaults(fn=cmd_calibrate)
    s = sub.add_parser("stats", help="what is on file: pool, bench, judgments")
    s.add_argument("--pool", default=default_pool)
    s.add_argument("--bench", default=default_bench)
    s.set_defaults(fn=cmd_stats)
    args = parser.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
