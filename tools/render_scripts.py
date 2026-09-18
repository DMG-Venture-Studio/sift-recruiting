#!/usr/bin/env python3
"""Render this repository's four scripts from the generator's own render functions.

`skills/recruiting-support/scripts/*.py` are not authored here and must never be edited by hand.
They are emitted by `sift.render.tiny_corpus_artifact.splice`, parameterized by the knobs below —
this repository's real contract, each one sourced in a comment beside it. #389 will do this from a
config the generator reads; until it does, this file is the parameterization, kept in one place so
a re-render cannot quietly disagree with the last one.

    uv run --project ../sift --no-sync python tools/render_scripts.py           # verify
    uv run --project ../sift --no-sync python tools/render_scripts.py --write   # re-render

This one runs inside the generator's own environment rather than as a standalone PEP-723 script:
`sift` reads its own distribution metadata at import (`sift/extras.py`), so it has to be an
installed package, not a directory on `sys.path`. The generator is found at $SIFT_GENERATOR,
defaulting to a sibling checkout at ../sift.

The generator is a source dependency of this repository, never a runtime one: nothing under
skills/ imports sift, and the four scripts it emits stay standalone PEP-723 files that import
neither sift nor anything else in this repository.

WHAT THIS CHECK DOES NOT TELL YOU, and it caught nobody out until it cost a whole cycle
(2026-09-15). A bare run answers exactly one question: do these scripts match the generator
**currently on disk at $SIFT_GENERATOR**. It does not answer "are these scripts from the generator
cycle this repository intends to be on", because this repository records no generator version
anywhere — there is no `config.yaml`, no `meta.generator_version`, nothing. So a checkout sitting
several cycles back renders happily and reports every script green, and a checkout several cycles
ahead reports drift that reads like local damage. On 2026-09-15 this repository turned out to be a
full generator cycle behind and nothing had said so; it surfaced only because a re-render was
forced for an unrelated reason, and it arrived as 528 unexpected insertions across nine scripts.

Do not expect `sift doctor` to cover that gap. Its generator-version row compares only the MAJOR
of `meta.generator_version` against the generator's own `sift.__version__`, which has read
`0.1.0` since 2026-08-06 and has never moved — so the comparison is `"0" != "0"` for every
repository that has ever been rendered, and the row reports OK every time (dmg-sift #739). The row
being green is not evidence. This repository would not even reach that check, having no config for
it to read.

Until #389 gives this repository a config the generator reads, the only honest way to know which
cycle these scripts came from is to look: `git -C $SIFT_GENERATOR log --oneline -1` beside the
commit that last rewrote them here.
"""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "skills" / "recruiting-support" / "scripts"
GENERATOR = Path(os.environ.get("SIFT_GENERATOR", ROOT.parent / "sift")).expanduser()

# --- the knobs: this repository's contract, one line each, sourced -------------------------------

# The bake-off's winner, read from the decision record rather than retyped here — `embedding.json`
# is what `match.py`'s own reader already consults, so one file states the model or nothing does.
EMBEDDING_DECISION = ROOT / "embedding.json"
MODEL_VERSION = "1"  # the model id carries no version of its own; the calibration key needs one
DIMS = 384  # all-MiniLM-L6-v2's output width

# Register-matched to this corpus and off its domain — the floor every verb measures against
# (field report 4, Finding 13: a domain-neutral probe and a register-matched one are different
# numbers under the same stat name). A job posting in the corpus's own voice, about work this
# practice will never place: the shape is right, the subject is not.
NULL_PROBE = (
    "Grounds Supervisor, Parks and Recreation. The department is hiring a grounds supervisor to "
    "run day-to-day turf and tree care across eleven municipal parks: schedule the seasonal crews, "
    "keep the mowing and irrigation equipment serviced, and coordinate field closures with the "
    "youth leagues that book them. The post is on site year-round, reports to the parks "
    "superintendent, and carries a weekend rotation through the growing season."
)

RECORD_DATE_KEY = "retrieved"  # the JD input contract's own "first seen" key (#424, Finding 10)
ELICITATION_STATUS_KEY = "elicitation_status"  # #432's default; the profile contract carries it
CANDIDATE_MARKET_KEY = "market"  # #432's default; the sweep's segments derive from this field
STANDING_MARKET = "healthcare data & analytics leadership"  # the practice's own stated market
STALE_AFTER_DAYS = 60  # unchanged: a domain judgment about executive JDs, argued in round 2
CLOSING_SOON_WITHIN_DAYS = 14  # #431's default; two weeks is the lead time this practice acts on
LEXICAL_ENABLED = False  # no scoping measurement recommended a lexical channel for this corpus

# The tenth script's own two report defaults (#25) — baked into coverage.py's `--window-days` /
# `--expected-thickness` argparse defaults. Rarely load-bearing: every caller in this repository
# (mcp/server.py's coverage_report tool) always passes both explicitly, either read off a
# candidate's own search_plan.coverage or supplied for a whole-practice reading, per
# candidate-profile-contract.md. These are only what a bare `coverage.py report --ledger …` gets
# with neither flag.
COVERAGE_WINDOW_DAYS = 30
COVERAGE_EXPECTED_THICKNESS = 1

# Which key carries the prose a record is ranked on. Both sides of this corpus must spell it the
# same way, because the ranking reads one field name off the query and the pool alike — see
# field-reports/2026-09-01-round5-promotion.md, finding 1. A candidate profile authors its
# `narrative`; a role composes one from its title, mandate and context.
TEXT_FIELD = "narrative"

# `standing_market`/`candidate_market_key` are read by the generator's sourcing pack renderer, not
# by any of the four scripts. They are declared here anyway so this repository states its contract
# once: skills/sourcing-sweep/SKILL.md's segments section is their consumer today, by hand.


def _generator_config():
    """This repository's contract as the generator's own config objects."""
    import json

    from sift.config.models import Corpus, Embedding

    decision = json.loads(EMBEDDING_DECISION.read_text(encoding="utf-8"))
    embedding = Embedding(
        provider="fastembed",
        model=decision["model"],
        model_version=MODEL_VERSION,
        dims=DIMS,
        query_prefix=decision["query_prefix"],
    )
    corpus = Corpus(
        record_date_key=RECORD_DATE_KEY,
        elicitation_status_key=ELICITATION_STATUS_KEY,
        candidate_market_key=CANDIDATE_MARKET_KEY,
        standing_market=STANDING_MARKET,
        stale_after_days=STALE_AFTER_DAYS,
        closing_soon_within_days=CLOSING_SOON_WITHIN_DAYS,
        null_probe=NULL_PROBE,
    )
    return embedding, corpus


class CannotCheck(Exception):
    """The generator is missing or will not import — this run answered nothing, drifted or not.

    Kept distinct from "checked and drifted" (`main`'s own `drifted` list): a reviewer reading a
    bare exit code must be able to tell "the gate did not run" from "the gate ran and failed"
    (#66's second sighting) — `main` maps this to exit 3, drift to exit 2.
    """


def rendered() -> dict[str, str]:
    """The four scripts this practice keeps, keyed by filename, exactly as the generator emits them.

    The generator renders ten. Six of them — `record`, `float`, `track`, `board`, `gaps`, `train`
    — exist to write, read and learn from a judgment ledger, and this practice retired that ledger
    on 2026-09-17: a rank is inferred from the candidate's stated facets and never learns from past
    passes, and what happened to a pair lives wherever the practice keeps its pipeline. Which
    renders a practice keeps is the practice's call, made here and nowhere in the generator; the
    six are simply not rendered, so they are under neither the lock nor parity.

    `match.py` is the one script rendered through the low-level entry point rather than the
    config-read one: `Corpus` has no field naming which key carries a record's prose, so
    `render_match_script_for_embedding` cannot set `text_field` and would emit a script that
    refuses every record in this pool. Every other knob it takes is the same value the
    config-read path would have passed.
    """
    try:
        from sift.render.tiny_corpus_artifact import splice
    except ImportError as exc:  # pragma: no cover - the operator ran it the wrong way
        raise CannotCheck(
            f"cannot import the generator ({exc}). Run this inside the generator's own "
            f"environment:\n    uv run --project {GENERATOR} --no-sync python "
            "tools/render_scripts.py --write"
        ) from exc

    embedding, corpus = _generator_config()
    channel = embedding.lexical_channel
    return {
        "calibrate.py": splice.render_calibrate_script_for_embedding(embedding, corpus),
        "match.py": splice.render_match_script(
            model=embedding.model,
            query_instruction=embedding.query_prefix,
            lexical_enabled=channel.enabled,
            dense_weight=channel.dense_weight,
            lexical_weight=channel.lexical_weight,
            null_probe=corpus.null_probe,
            text_field=TEXT_FIELD,
        ),
        "verify.py": splice.render_verify_script_for_corpus(corpus),
        "coverage.py": splice.render_coverage_script(
            window_days=COVERAGE_WINDOW_DAYS, expected_thickness=COVERAGE_EXPECTED_THICKNESS
        ),
    }


def main() -> int:
    """Verify (default) or write; a script that differs from its render is named, not silently kept.

    Exit 3 means this run could not check at all (no `$SIFT_GENERATOR`, or a generator that will
    not import) — distinct from exit 2, "checked and found drift", so a reviewer or CI reading a
    bare exit code cannot mistake an unrun gate for a failing one (#66's second sighting).
    """
    write = "--write" in sys.argv
    if not (GENERATOR / "sift" / "render" / "tiny_corpus_artifact" / "splice.py").exists():
        print(f"cannot check: no sift generator at {GENERATOR} — set $SIFT_GENERATOR", file=sys.stderr)
        return 3
    try:
        scripts = rendered()
    except CannotCheck as exc:
        print(f"cannot check: {exc}", file=sys.stderr)
        return 3
    drifted = []
    for name, source in sorted(scripts.items()):
        path = SCRIPTS / name
        current = path.read_text(encoding="utf-8") if path.exists() else None
        digest = hashlib.sha256(source.encode()).hexdigest()[:12]
        if current == source:
            print(f"{name}: matches its render ({digest})")
            continue
        if write:
            path.write_text(source, encoding="utf-8")
            print(f"{name}: {'rewritten' if current else 'written'} ({digest})")
        else:
            drifted.append(name)
            print(f"{name}: DRIFTED — {'absent' if current is None else 'differs from'} its render")
    if drifted:
        print(f"\n{len(drifted)} script(s) differ from what the generator emits: "
              f"{', '.join(drifted)}. Re-render with --write; never hand-edit them.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
