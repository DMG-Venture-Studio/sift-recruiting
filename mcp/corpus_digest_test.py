# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""`load_corpus`'s own contract (#157) — the transport a corpus arrives by now that the clone and
`reload_inputs` are gone. Run with `uv run --script mcp/corpus_digest_test.py`.

Five must-haves, named in the plan that replaced the clone (#157's own order-of-work item 8):
the same records twice give the same digest; a changed record gives a different one; a miss
refuses by name with the digest in it; two callers pushing different corpora do not collide; and
a ranking made through a digest matches the ranking `_rank_full` gives over the same records
materialized by hand, so the digest-keyed cache directory `load_corpus` writes is not a second,
diverging transport beside the one every other reader already trusts.
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))

FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


ROLE_A = {
    "id": "role-a", "title": "VP, Data Platform", "company": "Acme (example)",
    "mandate": "Own the data platform roadmap.", "context": "A growth-stage data team.",
    "narrative": "VP, Data Platform. Own the data platform roadmap. A growth-stage data team.",
    "source_url": "https://example.com/role-a", "retrieved": "2026-09-14",
    "first_seen": "2026-09-01", "fixture": True,
}
ROLE_B = {
    "id": "role-b", "title": "VP Sales Engineering", "company": "Acme (example)",
    "mandate": "Build the sales engineering function.", "context": "A pre-IPO SaaS company.",
    "narrative": "VP Sales Engineering. Build the sales engineering function. A pre-IPO SaaS company.",
    "source_url": "https://example.com/role-b", "retrieved": "2026-09-14",
    "first_seen": "2026-09-01", "fixture": True,
}
PROFILE = {
    "id": "cand-fixture",
    "narrative": "A generalist candidate narrative (corpus_digest_test's own fixture).",
    "elicitation_status": "elicited",
}


def test_same_records_same_digest(srv) -> None:
    """The same records, pushed in a different order, are the same digest."""
    first = srv.load_corpus([ROLE_A, ROLE_B])
    second = srv.load_corpus([ROLE_B, ROLE_A])
    if first["corpus_digest"] != second["corpus_digest"]:
        _fail(f"same records in a different order gave different digests: {first['corpus_digest']!r} vs {second['corpus_digest']!r}")
    else:
        _ok(f"the same records in a different order give the same digest: {first['corpus_digest']}")
    if first["count"] != 2:
        _fail(f"load_corpus should count 2 records, got {first['count']}")
    else:
        _ok("load_corpus counts the records it was handed")


def test_changed_record_different_digest(srv) -> None:
    """One record's content changing is a different digest, even with the same id."""
    original = srv.load_corpus([ROLE_A])
    edited = dict(ROLE_A, title="A different title entirely")
    changed = srv.load_corpus([edited])
    if original["corpus_digest"] == changed["corpus_digest"]:
        _fail("editing a record's content did not change its corpus digest")
    else:
        _ok("a changed record (same id, different content) gives a different digest")


def test_miss_refuses_by_name(srv) -> None:
    """A digest this server never cached refuses by name, naming the digest itself."""
    bogus = "0" * 64
    result = srv.match_roles(bogus, json.dumps(PROFILE))
    refused = result.get("refused", "")
    if bogus not in refused:
        _fail(f"match_roles on an unknown corpus_digest should name it in the refusal, got {refused!r}")
    else:
        _ok(f"an unloaded corpus_digest refuses by name: {refused[:80]!r}")


def test_different_corpora_do_not_collide(srv) -> None:
    """Two callers pushing different corpora land at different digests and rank independently."""
    one = srv.load_corpus([ROLE_A])
    two = srv.load_corpus([ROLE_B])
    if one["corpus_digest"] == two["corpus_digest"]:
        _fail("two different single-record corpora produced the same digest")
        return
    _ok("two different corpora land at two different digests")
    ranked_a = srv.match_roles(one["corpus_digest"], json.dumps(PROFILE))
    ids_a = {row["id"] for row in ranked_a.get("rows", [])}
    if ids_a != {"role-a"}:
        _fail(f"ranking against corpus A's own digest should see only role-a, got {ids_a}")
    else:
        _ok("ranking against one digest never sees the other caller's corpus")


def test_ranking_matches_hand_built_directory(srv, tmp: Path) -> None:
    """A ranking through load_corpus's digest matches `_rank_full` over the same records written
    to a directory by hand — the digest cache is not a second, diverging transport."""
    directory = tmp / "hand-built-pool"
    directory.mkdir()
    for role in (ROLE_A, ROLE_B):
        (directory / f"{role['id']}.json").write_text(json.dumps(role), encoding="utf-8")
    direct_report, _, _ = srv._rank_full(json.dumps(PROFILE), directory, [])
    direct_ids = [row["id"] for row in direct_report["rows"]]

    loaded = srv.load_corpus([ROLE_A, ROLE_B])
    via_digest = srv.match_roles(loaded["corpus_digest"], json.dumps(PROFILE))
    digest_ids = [row["id"] for row in via_digest.get("rows", [])]

    if direct_ids != digest_ids:
        _fail(f"ranking via a digest ({digest_ids}) disagrees with a hand-built directory ({direct_ids})")
    else:
        _ok(f"a ranking through corpus_digest matches _rank_full over the same records by hand: {digest_ids}")


def main() -> int:
    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        os.environ["RECRUITING_CORPUS_CACHE_DIR"] = str(tmp / "corpus")
        os.environ["RECRUITING_RANKINGS_DIR"] = str(tmp / "rankings")
        import server as srv  # noqa: E402 -- deferred: env vars above must be set first

        test_same_records_same_digest(srv)
        test_changed_record_different_digest(srv)
        test_miss_refuses_by_name(srv)
        test_different_corpora_do_not_collide(srv)
        test_ranking_matches_hand_built_directory(srv, tmp)

    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall corpus-digest fixtures behaved as named")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
