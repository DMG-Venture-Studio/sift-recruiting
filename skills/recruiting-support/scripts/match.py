# /// script
# requires-python = ">=3.11"
# dependencies = ["fastembed>=0.4", "numpy>=1.26"]
# ///
"""Embed, match, calibrate, and record — the jobs judgment cannot do, in both directions.

Subcommands:

    match.py validate <file.json> [...]                 — contract conformance (JD or profile,
                                                          auto-detected and named), refusals by name
    match.py match --profile <p.json> [--pool DIR]      — candidate → roles: rank the JD pool
    match.py match --jd <jd.json> [--bench DIR]         — role → bench: rank the candidate profiles
    match.py calibrate --profile <p.json> [--ablate t1,t2]  — does this ranking mean anything?
    match.py record --candidate ID --role ID --judgment floated|passed|placed|declined
                    [--note ...] [--unlisted]           — one human judgment, two-sided
    match.py stats [--pool DIR] [--bench DIR]

The annotation vocabulary is hand-adopted from `sift.matching` (dmg-sift #394), ahead of the
generator rendering it (#389): four marks — satisfied / missed / gated_out / cannot_check — over
equality, membership, and ordinal-within preference kinds, JD-side requirement gates, and
query-relative field values. A record is never written to; only its evaluation differs per query.

Ties are structural, not prose: every ranking carries tier integers computed from TIE_GAP, so a
consumer that never reads the skill still cannot mistake a 0.0002 gap for an order (field report
2, Finding 7). Judgments are two-sided: each entry snapshots the machine's opinion — score, rank,
pool size, model, marks — on the day the human decided, because roles close, files get enriched,
and models change (Finding 5). Nothing filters silently: nonconforming files are reported and
counted, a gated-out row is shown as gated, and an unstated preference produces no mark at all —
absence means "never asked", not "checked and fine".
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

def _embedding_config() -> dict:
    """Model id and query-instruction policy, from the config the bakeoff decision writes.

    `embedding.json` beside the repo root is written by the operator after `calibrate.py bakeoff`
    (the #408 decision record names the winner); absent, the long-standing defaults hold. Reading
    it here is what makes the bakeoff's outcome the thing this script actually runs.
    """
    path = Path(os.environ.get("RECRUITING_EMBEDDING_CONFIG", "embedding.json"))
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


_EMBEDDING = _embedding_config()
MODEL = _EMBEDDING.get("model", "BAAI/bge-base-en-v1.5")  # changing it invalidates the cache by key
# Prepended to the QUERY side only when the bakeoff decided an instruction policy — never to the
# corpus side (the BGE family's own usage).
QUERY_PREFIX = _EMBEDDING.get("query_prefix", "")
# The tier-1 reranker (#409): a cross-encoder reads both texts together and can break the ties the
# bi-encoder structurally cannot. A module constant, not config — nothing decides it from scoping
# yet, and an unread config field is the defect class this repo's generator names.
RERANKER_MODEL = "BAAI/bge-reranker-base"
# A domain judgment, not a constant: 60 days suits executive JDs and nothing else. Belongs in the
# config a scoping interview writes; overridable here until the generator renders one (#395).
STALE_DAYS = int(os.environ.get("RECRUITING_STALE_DAYS", "60"))
JUDGMENTS = ("floated", "passed", "placed", "declined")

# Adjacent scores closer than this are a tie, presented as one tier — shared by match, calibrate,
# and the MCP server, so the rule is what the output does, not what the skill hopes (Finding 7).
TIE_GAP = 0.01
# Ablation rank-correlation above this reads as "similarity is ranking register, not domain" —
# named beside TIE_GAP rather than living as a bare 0.7 in two places (Finding 8).
REGISTER_RHO = 0.7

JD_REQUIRED = ("id", "title", "company", "mandate", "context", "source_url", "retrieved")
PROFILE_REQUIRED = ("id", "narrative")
ENUMS = {
    "company_type": {"pe_vc_portfolio", "corporate", "consulting", "other"},
    "company_stage": {"hypergrowth", "growth", "established", "turnaround"},
    "seniority": {"c_suite", "evp_svp", "vp"},
    "remote_posture": {"remote_friendly", "hybrid", "onsite"},
}
# The one ordered scale a preference can band over today (ordinal_within). Ordered low → high,
# mirroring sift.evals.permutation.Axis's index-addressed levels shape via sift.matching.
ORDINAL_LEVELS = {"seniority": ("vp", "evp_svp", "c_suite")}
# Dimensions a preference may name: the enum fields plus the free-string structured fields.
CHECKABLE = set(ENUMS) | {"sector", "functional_focus", "location"}
PREFERENCE_KINDS = ("equality", "membership", "ordinal_within")


# --- contracts -----------------------------------------------------------------------------------


def record_kind(record: dict) -> str:
    """'profile' or 'jd', decided by which contract's spine the record carries."""
    return "profile" if "narrative" in record else "jd"


def contract_errors(record: dict) -> list[str]:
    """Every way `record` fails its contract (JD or profile), each named — empty means conforming."""
    if record_kind(record) == "profile":
        return _profile_errors(record)
    return _jd_errors(record)


def _field_value_errors(field: str, value: object, allowed: set[str] | None) -> list[str]:
    """Errors for one structured JD field, scalar or query-relative object form.

    The object form mirrors `sift.matching.QueryConditionedValue`: `{"default": ...,
    "query_relative": [{"query_field", "membership_field", "value"}, ...]}` — a record's
    effective value can depend on the query, computed per query and never written back.
    """
    if value is None:
        return []
    if isinstance(value, dict):
        errors = []
        default = value.get("default")
        if default is None:
            errors.append(f"{field} object form needs a 'default'")
        elif allowed and default not in allowed:
            errors.append(f"{field}.default={default!r} is not one of {sorted(allowed)}")
        for i, override in enumerate(value.get("query_relative", [])):
            where = f"{field}.query_relative[{i}]"
            if not isinstance(override, dict):
                errors.append(f"{where} is not an object")
                continue
            for key in ("query_field", "membership_field", "value"):
                if not override.get(key):
                    errors.append(f"{where} is missing {key!r}")
            if allowed and override.get("value") not in allowed:
                errors.append(
                    f"{where}.value={override.get('value')!r} is not one of {sorted(allowed)}"
                )
        return errors
    if allowed and value not in allowed:
        return [f"{field}={value!r} is not one of {sorted(allowed)} or null"]
    return []


def _jd_errors(record: dict) -> list[str]:
    """The JD contract: see references/jd-input-contract.md."""
    errors = [f"missing required field {name!r}" for name in JD_REQUIRED if not record.get(name)]
    for field, allowed in ENUMS.items():
        errors += _field_value_errors(field, record.get(field), allowed)
    evidence = record.get("evidence", [])
    if not isinstance(evidence, list) or any(
        not isinstance(e, dict) or "url" not in e for e in evidence
    ):
        errors.append("evidence must be a list of {url, note} objects")
    for i, req in enumerate(record.get("requirements", [])):
        where = f"requirements[{i}]"
        if not isinstance(req, dict):
            errors.append(f"{where} is not an object")
            continue
        for key in ("name", "field", "requires"):
            if not req.get(key):
                errors.append(f"{where} is missing {key!r}")
        if req.get("requires") is not None and not isinstance(req.get("requires"), list):
            errors.append(f"{where}.requires must be a list")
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
        kind = pref.get("kind", "equality")
        if kind not in PREFERENCE_KINDS:
            errors.append(f"{where}.kind={kind!r} is not one of {list(PREFERENCE_KINDS)}")
        if not pref.get("dimension"):
            errors.append(f"{where} is missing 'dimension'")
        value = pref.get("value")
        if value in (None, "", []):
            errors.append(f"{where} is missing 'value'")
        if kind == "membership" and not isinstance(value, list):
            errors.append(f"{where}.value must be a list for kind=membership")
        if kind == "ordinal_within":
            dim = pref.get("dimension")
            if dim not in ORDINAL_LEVELS:
                errors.append(
                    f"{where}: kind=ordinal_within needs an ordered scale, and only "
                    f"{sorted(ORDINAL_LEVELS)} declare one"
                )
            elif not (
                isinstance(value, list)
                and len(value) == 2
                and all(v in ORDINAL_LEVELS[dim] for v in value)
            ):
                errors.append(
                    f"{where}.value must be a [low, high] band from "
                    f"{list(ORDINAL_LEVELS.get(dim, ()))}"
                )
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
    ignore the one channel whose meaning is "go fix this file" (field report 1, Finding 4).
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


# --- embedding -----------------------------------------------------------------------------------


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
    later run (field report 1, Finding 4). `pool/` caches to `pool.embeddings.json`.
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


# --- annotation: the sift.matching vocabulary, hand-adopted (#394 → here, ahead of #389) ---------


def _norm(value: object) -> str:
    """Case/space-insensitive comparison form."""
    return str(value).strip().lower()


def effective_value(jd: dict, field: str, profile: dict) -> object:
    """The JD's value for `field` as seen by THIS query — never written back to the record.

    Mirrors `sift.matching.evaluate._effective_record_value`: an override applies when the
    profile's `query_field` value is a member of the JD's `membership_field` list. Field report
    1's example: a role hybrid-as-posted but remote-eligible from a list of states — remote for a
    candidate in one of them, hybrid for everyone else.
    """
    raw = jd.get(field)
    if not isinstance(raw, dict):
        return raw
    for override in raw.get("query_relative", []):
        query_value = profile.get(override.get("query_field"))
        members = jd.get(override.get("membership_field")) or []
        if query_value is not None and _norm(query_value) in {_norm(m) for m in members}:
            return override["value"]
    return raw.get("default")


def _preference_mark(pref: dict, jd_value: object) -> tuple[str, str]:
    """(mark, detail) for one stated preference against one effective JD value."""
    kind = pref.get("kind", "equality")
    wanted = pref["value"]
    if jd_value is None:
        return "cannot_check", (
            f"the JD file has no {pref['dimension']} — enrich it (company-research-moves.md)"
        )
    if kind == "membership":
        if _norm(jd_value) in {_norm(v) for v in wanted}:
            return "satisfied", f"{jd_value!r} is within the stated set"
        return "missed", f"JD says {jd_value!r}, outside the stated set"
    if kind == "ordinal_within":
        levels = [_norm(lv) for lv in ORDINAL_LEVELS[pref["dimension"]]]
        if _norm(jd_value) not in levels:
            return "cannot_check", f"JD value {jd_value!r} is not on the {pref['dimension']} scale"
        idx = levels.index(_norm(jd_value))
        bounds = sorted(levels.index(_norm(v)) for v in wanted)
        if bounds[0] <= idx <= bounds[1]:
            return "satisfied", f"{jd_value!r} is inside the stated band"
        distance = bounds[0] - idx if idx < bounds[0] else idx - bounds[1]
        return "missed", f"JD says {jd_value!r}, {distance} level(s) outside the stated band"
    if _norm(jd_value) == _norm(wanted):
        return "satisfied", str(jd_value)
    return "missed", f"JD says {jd_value!r}"


def annotate(jd: dict, profile: dict) -> list[dict]:
    """Every mark for one JD × one profile: stated preferences, then the JD's requirement gates.

    Marks read the same direction whichever side queried — the candidate's stated preferences and
    the role's stated requirements against what the other side's file says. A preference the
    candidate never stated produces no mark at all — absence means "never asked". A gate whose
    profile-side field is null is `cannot_check`, never `satisfied` — "we could not verify" and
    "this cleared" are different claims (field report 1, Finding 3's sharpest failure: the most
    confident row was the one role the candidate could not hold).
    """
    notes = []
    for pref in profile.get("preferences", []):
        value = effective_value(jd, pref["dimension"], profile)
        if pref["dimension"] not in CHECKABLE:
            mark, detail = (
                "cannot_check",
                f"{pref['dimension']!r} is not a structured field the contract carries",
            )
        else:
            mark, detail = _preference_mark(pref, value)
        notes.append(
            {
                "dimension": pref["dimension"],
                "kind": pref.get("kind", "equality"),
                "wanted": pref["value"],
                "weight": pref.get("weight", "want"),
                "status": mark,
                "detail": detail,
            }
        )
    for req in jd.get("requirements", []):
        held = profile.get(req["field"])
        held_list = held if isinstance(held, list) else [held]
        if held is None:
            mark, detail = "cannot_check", (
                f"the profile has no {req['field']} — a gate that cannot be checked is never "
                f"presented as clean"
            )
        elif {_norm(r) for r in req["requires"]} & {_norm(h) for h in held_list}:
            mark, detail = "satisfied", f"holds one of {req['requires']}"
        else:
            mark, detail = "gated_out", f"requires {req['requires']}; profile holds {held!r}"
        notes.append(
            {
                "dimension": req["name"],
                "kind": "gate",
                "wanted": req["requires"],
                "weight": "gate",
                "status": mark,
                "detail": detail,
            }
        )
    return notes


# --- ranking, shared by CLI and MCP so the two surfaces cannot disagree --------------------------


def _tiers(scores: list[float]) -> list[int]:
    """Tier integer per (descending-sorted) score: a gap under TIE_GAP joins the previous tier."""
    tiers, tier = [], 1
    for i, score in enumerate(scores):
        if i and (scores[i - 1] - score) >= TIE_GAP:
            tier += 1
        tiers.append(tier)
    return tiers


def rank_with_annotations(query: dict, target_dir: Path, kind: str, k: int) -> dict:
    """The one match payload both surfaces serve: ranked, tiered, annotated, denominated.

    Refusals come back as {"refused": ...} rather than raising, so the MCP tool and the CLI wrap
    the same outcomes their own way.
    """
    errors = contract_errors(query)
    if errors:
        return {"refused": f"the query record fails its contract: {'; '.join(errors)}"}
    records, rejected = load_records(target_dir, kind)
    if not records:
        return {
            "refused": f"no conforming {kind} files in {target_dir}",
            "rejected_files": [{"file": n, "errors": e} for n, e in rejected],
        }
    matrix = embed_records(records, target_dir)
    vector = _embed([QUERY_PREFIX + narrative(query)])[0]
    vector = vector / np.linalg.norm(vector)
    scores = matrix @ vector
    order = np.argsort(-scores)[:k]
    top = [float(scores[i]) for i in order]
    tiers = _tiers(top)
    results = []
    for pos, i in enumerate(order):
        jd, profile = (records[i], query) if kind == "jd" else (query, records[i])
        marks = annotate(jd, profile)
        results.append(
            {
                "id": records[i]["id"],
                "label": records[i].get("title") or records[i]["id"],
                "company": records[i].get("company"),
                "score": round(top[pos], 4),
                "tier": tiers[pos],
                "gated_out": any(m["status"] == "gated_out" for m in marks),
                "preferences": marks,
            }
        )
    return {
        "direction": "candidate_to_roles" if kind == "jd" else "role_to_bench",
        "results": results,
        "ranked_from": len(records),
        "tie_gap": TIE_GAP,
        "rejected_files": [{"file": n, "errors": e} for n, e in rejected],
        "provenance_note": (
            f"rank 1 of {len(records)} means closest of the {len(records)} on file, "
            f"not best in the market; results in the same tier are a tie, not an order"
        ),
    }


def rerank_top_tier(query_text: str, tier1_texts: list[str]) -> list[float]:
    """Cross-encoder scores for tier-1 pairs only, in input order — the generator's rerank shape.

    First use downloads the reranker (~1 GB class), announced on stderr like the embedder. A model
    that cannot load refuses by name — never a silent fallback presented as reranked.
    """
    try:
        from fastembed.rerank.cross_encoder import TextCrossEncoder
    except Exception as exc:  # noqa: BLE001 -- the refusal names whatever import failure occurred
        raise RuntimeError(
            f"the reranker could not load ({exc}) — rerun without --rerank-top-tier"
        ) from exc
    print(f"reranking tier 1 ({len(tier1_texts)} pair(s)) with {RERANKER_MODEL}…", file=sys.stderr)
    encoder = TextCrossEncoder(RERANKER_MODEL)
    return [float(s) for s in encoder.rerank(query_text, tier1_texts)]


def apply_rerank(payload: dict, query: dict, records_by_id: dict) -> dict:
    """Reorder tier 1 by reranker score; both scores shown; lower tiers untouched (#409 AC-1)."""
    tier1 = [r for r in payload["results"] if r["tier"] == 1]
    rest = [r for r in payload["results"] if r["tier"] != 1]
    texts = [narrative(records_by_id[r["id"]]) for r in tier1]
    scores = rerank_top_tier(QUERY_PREFIX + narrative(query), texts)
    for row, s in zip(tier1, scores):
        row["reranker_score"] = round(s, 4)
    tier1.sort(key=lambda r: -r["reranker_score"])
    payload["results"] = tier1 + rest
    payload["tier1_ordering"] = "reranker (cross-encoder); cosine shrank the pool, the reranker ordered the finalists, the marks still gate"
    return payload


def cmd_match(args: argparse.Namespace) -> int:
    """Rank one side against the other; tiers and gates are in the output, not just the skill."""
    if bool(args.profile) == bool(args.jd):
        print(
            "refused: give exactly one of --profile (candidate→roles) or --jd (role→bench)",
            file=sys.stderr,
        )
        return 2
    if args.profile:
        query = json.loads(Path(args.profile).read_text(encoding="utf-8"))
        target_dir, kind = Path(args.pool), "jd"
    else:
        query = json.loads(Path(args.jd).read_text(encoding="utf-8"))
        target_dir, kind = Path(args.bench), "profile"
    payload = rank_with_annotations(query, target_dir, kind, args.k)
    if args.rerank_top_tier and "refused" not in payload:
        records, _ = load_records(target_dir, kind)
        payload = apply_rerank(payload, query, {r["id"]: r for r in records})
    if "refused" in payload:
        print(f"refused: {payload['refused']}", file=sys.stderr)
        for entry in payload.get("rejected_files", []):
            print(f"  {entry['file']}: {'; '.join(entry['errors'])}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(payload, indent=2))
        return 0
    print(f"ranking {payload['ranked_from']} {kind}(s) — {payload['provenance_note']}")
    current_tier = None
    for r in payload["results"]:
        if r["tier"] != current_tier:
            current_tier = r["tier"]
            print(f"— tier {current_tier} —")
        marks = (
            ", ".join(f"{m['dimension']}:{m['status']}" for m in r["preferences"])
            or "no stated preferences to check"
        )
        who = f"{r['label']}" + (f" — {r['company']}" if r["company"] else "")
        gate = "  [GATED OUT] " if r["gated_out"] else "  "
        rr = f" (reranker {r['reranker_score']:+.3f})" if "reranker_score" in r else ""
        print(f"{r['score']:.3f}{rr}{gate}{who}  [{marks}]")
    if payload["rejected_files"]:
        print(f"\n{len(payload['rejected_files'])} file(s) rejected, not ranked:", file=sys.stderr)
        for entry in payload["rejected_files"]:
            print(f"  {entry['file']}: {'; '.join(entry['errors'])}", file=sys.stderr)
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


# --- the judgment ledger: two-sided, id-validated (field report 2, Finding 5) --------------------


def machine_snapshot(candidate: dict, role_id: str, pool_dir: Path) -> dict | None:
    """The machine's opinion of (candidate, role) right now — recorded beside the human's verdict.

    Roles close, files get enriched, models change; without this snapshot the machine's side of
    every past judgment is unreconstructable and the ledger cannot measure anything later.
    """
    payload = rank_with_annotations(candidate, pool_dir, "jd", k=10_000)
    if "refused" in payload:
        return None
    for rank, result in enumerate(payload["results"], start=1):
        if result["id"] == role_id:
            return {
                "score": result["score"],
                "rank": rank,
                "tier": result["tier"],
                "ranked_from": payload["ranked_from"],
                "model": MODEL,
                "preferences": result["preferences"],
            }
    return None


def cmd_record(args: argparse.Namespace) -> int:
    """Append one ground-truth judgment: the human's verdict plus the machine's state today.

    Both ids resolve against the bench and pool, refused by name on a miss — an orphaned row
    (a typo'd slug, an id spelled two ways) never joins to anything, silently, and at small N
    every judgment matters. `--unlisted` is the explicit escape for a pair outside the corpora;
    its entries carry no machine side, and say so.
    """
    bench, _ = load_records(Path(args.bench), "profile") if Path(args.bench).exists() else ([], [])
    pool, _ = load_records(Path(args.pool), "jd") if Path(args.pool).exists() else ([], [])
    candidate = next((p for p in bench if p["id"] == args.candidate), None)
    role = next((r for r in pool if r["id"] == args.role), None)
    if not args.unlisted:
        missing = []
        if candidate is None:
            missing.append(f"candidate {args.candidate!r} is not in the bench ({args.bench})")
        if role is None:
            missing.append(f"role {args.role!r} is not in the pool ({args.pool})")
        if missing:
            print(
                "refused: " + "; ".join(missing) + " — fix the id, or pass --unlisted to record "
                "a pair outside the corpora (its entry will carry no machine side)",
                file=sys.stderr,
            )
            return 2
    machine = None
    if candidate is not None and role is not None:
        machine = machine_snapshot(candidate, args.role, Path(args.pool))
    entry = {
        "candidate": args.candidate,
        "role": args.role,
        "judgment": args.judgment,
        "note": args.note,
        "recorded": datetime.now(timezone.utc).date().isoformat(),
        "machine": machine,
    }
    path = Path(args.file)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    side = "two-sided" if machine else "human side only (unlisted pair — machine has no opinion)"
    print(f"recorded ({side}): {args.candidate} × {args.role} → {args.judgment} ({path})")
    return 0


# --- calibration (field report 1 Finding 1; report 2 Finding 6) ----------------------------------


# An off-domain floor for calibration: deliberately senior-leadership-register prose from a
# different world, so it measures what register alone buys.
NULL_PROBE = (
    "An executive pastry chef and culinary director who builds high-performing kitchen brigades "
    "from scratch. Fifteen years leading pastry programs for luxury hotel groups, scaling a "
    "three-outlet dessert operation to eleven, mentoring sous chefs into leadership, and owning "
    "P&L for a category the business had never measured. Wants the next role to be building "
    "again: a growing hospitality group where craft standards and commercial results rise "
    "together, with a seat at the leadership table."
)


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


def pool_self_similarity(matrix: np.ndarray) -> dict:
    """The query-free corpus diagnosis: does this pool have internal structure at all?

    One matrix multiply over vectors already cached (field report 2, Finding 6). The
    nearest-neighbor mean is the honest bar for any query's best match: a best match below it
    means the pool's items resemble each other more than the query resembles any of them.
    """
    sims = matrix @ matrix.T
    n = sims.shape[0]
    off = sims[~np.eye(n, dtype=bool)]
    np.fill_diagonal(sims, -np.inf)
    nearest = sims.max(axis=1)
    return {
        "off_diagonal": {
            "mean": round(float(off.mean()), 4),
            "std": round(float(off.std()), 4),
            "max": round(float(off.max()), 4),
        },
        "nearest_neighbor": {
            "mean": round(float(nearest.mean()), 4),
            "min": round(float(nearest.min()), 4),
            "max": round(float(nearest.max()), 4),
        },
    }


def cmd_calibrate(args: argparse.Namespace) -> int:
    """Measure whether this ranking means anything, before anyone acts on it.

    Query-side probes (spread, ties, the off-domain floor, caller-supplied domain ablation) plus
    the query-free pool self-similarity — and the comparison between them is a stated verdict,
    not something an agent must infer: a best match below the pool's own nearest-neighbor mean
    means the ranking is register, and the report says so in words.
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
    self_sim = pool_self_similarity(matrix.copy())
    best = float(real.max())
    nn_mean = self_sim["nearest_neighbor"]["mean"]
    report = {
        "pool_size": len(records),
        "rejected_files": len(rejected),
        "real": {
            "min": round(float(real.min()), 4),
            "max": round(best, 4),
            "std": round(float(real.std()), 4),
            "top_gaps": [round(float(g), 4) for g in gaps[:3]],
            "ties_in_top_10": ties,
        },
        "null_probe": {
            "min": round(float(null.min()), 4),
            "max": round(float(null.max()), 4),
        },
        "separation_above_floor": round(best - float(null.max()), 4),
        "pool_self_similarity": self_sim,
        "internal_band_note": (
            f"separation is measured against a pool whose internal similarity band is "
            f"{self_sim['off_diagonal']['std']} wide"
        ),
    }
    verdict = None
    if best < nn_mean:
        verdict = (
            f"the pool's items resemble each other (nearest-neighbor mean {nn_mean}) more than "
            f"this profile resembles any of them (best match {round(best, 4)}) — the ranking is "
            f"register, not fit; treat it as pool-shrinking and lean on the structured marks"
        )
        report["verdict"] = verdict
    lines = [
        f"pool: {len(records)} records ({len(rejected)} rejected, not measured)",
        f"real profile: {report['real']['min']}–{report['real']['max']} "
        f"(std {report['real']['std']}); top gaps {report['real']['top_gaps']}; "
        f"{ties} tie(s) inside the top 10 (gap < {TIE_GAP})",
        f"off-domain floor: {report['null_probe']['min']}–{report['null_probe']['max']}; "
        f"separation above it: {report['separation_above_floor']} "
        f"({report['internal_band_note']})",
        f"pool self-similarity: off-diagonal mean {self_sim['off_diagonal']['mean']} "
        f"(std {self_sim['off_diagonal']['std']}, max {self_sim['off_diagonal']['max']}); "
        f"nearest-neighbor mean {nn_mean}",
    ]
    if verdict:
        lines.append(f"VERDICT: {verdict}")
    if terms:
        ablated = matrix @ vectors[2]
        rho = _spearman(real, ablated)
        top_delta = round(float(ablated.max() - best), 4)
        read = (
            "similarity is ranking register, not domain: treat ranking as pool-shrinking and "
            "lean on the structured-field marks"
            if rho > REGISTER_RHO
            else "the supplied domain terms carry real ranking weight"
        )
        report["ablation"] = {
            "terms": terms,
            "spearman_vs_real": round(rho, 3),
            "top_score_delta": top_delta,
            "read": read,
        }
        lines.append(
            f"ablation (removed: {', '.join(terms)}): rank correlation {round(rho, 3)} vs the "
            f"real ranking; top score moved {top_delta:+}. {read}."
        )
    print(json.dumps(report, indent=2) if args.json else "\n".join(lines))
    return 0


# --- stats ---------------------------------------------------------------------------------------


def cmd_stats(args: argparse.Namespace) -> int:
    """What is on file: pool, bench, staleness (threshold named), judgments — rejections named."""
    pool_dir, bench_dir = Path(args.pool), Path(args.bench)
    jds, jd_rejected = load_records(pool_dir, "jd")
    profiles, profile_rejected = (
        load_records(bench_dir, "profile") if bench_dir.exists() else ([], [])
    )
    today = datetime.now(timezone.utc).date()
    judgments_path = Path(os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))
    counts: dict[str, int] = {}
    two_sided = 0
    if judgments_path.exists():
        for line in judgments_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                entry = json.loads(line)
                counts[entry["judgment"]] = counts.get(entry["judgment"], 0) + 1
                two_sided += 1 if entry.get("machine") else 0
    payload = {
        "pool": {
            "dir": str(pool_dir),
            "conforming": len(jds),
            "rejected": [{"file": n, "errors": e} for n, e in jd_rejected],
            "sectors_in_use": sorted(
                {r["sector"] for r in jds if isinstance(r.get("sector"), str)}
            ),
            # The key carries its threshold: a configurable window under a key that says "60"
            # reports the wrong claim the moment the env override differs (report 2, Finding 8).
            "stale_over_days": {
                "threshold": STALE_DAYS,
                "files": [
                    r["_file"]
                    for r in jds
                    if (today - date.fromisoformat(str(r["retrieved"]))).days > STALE_DAYS
                ],
            },
        },
        "bench": {
            "dir": str(bench_dir),
            "conforming": len(profiles),
            "rejected": [{"file": n, "errors": e} for n, e in profile_rejected],
        },
        "judgments": {
            "file": str(judgments_path),
            "counts": counts,
            "two_sided": two_sided,
        },
    }
    print(json.dumps(payload, indent=2))
    return 0


def main() -> int:
    """Dispatch. Directory defaults honor the env vars so the MCP server and CLI agree."""
    default_pool = os.environ.get("RECRUITING_POOL_DIR", "pool")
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
    m.add_argument(
        "--rerank-top-tier",
        action="store_true",
        help="cross-encoder reorders tier 1 only; both scores shown, marks still gate",
    )
    m.set_defaults(fn=cmd_match)
    c = sub.add_parser("calibrate", help="measure whether the ranking means anything")
    c.add_argument("--profile", required=True)
    c.add_argument("--pool", default=default_pool)
    c.add_argument(
        "--ablate", default=None, help="comma-separated domain terms to remove (caller's judgment)"
    )
    c.add_argument("--json", action="store_true")
    c.set_defaults(fn=cmd_calibrate)
    r = sub.add_parser("record", help="append one human judgment, two-sided and id-validated")
    r.add_argument("--candidate", required=True)
    r.add_argument("--role", required=True)
    r.add_argument("--judgment", required=True, choices=JUDGMENTS)
    r.add_argument("--note", default=None)
    r.add_argument(
        "--unlisted", action="store_true", help="explicitly record a pair outside the corpora"
    )
    r.add_argument("--pool", default=default_pool)
    r.add_argument("--bench", default=default_bench)
    r.add_argument("--file", default=os.environ.get("RECRUITING_JUDGMENTS", "judgments.jsonl"))
    r.set_defaults(fn=cmd_record)
    s = sub.add_parser("stats", help="what is on file: pool, bench, judgments")
    s.add_argument("--pool", default=default_pool)
    s.add_argument("--bench", default=default_bench)
    s.set_defaults(fn=cmd_stats)
    args = parser.parse_args()
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
