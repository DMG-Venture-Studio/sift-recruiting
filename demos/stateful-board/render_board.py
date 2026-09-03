#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""render_board.py — turn one board.py state into the stateful HTML page that draws it.

The round-5 ruling split this in two: `board.py build` emits the board's data, and a skill turns
that data into a page. This is that second half, written out as a script so the confirmation can be
re-run byte for byte. It reads `board.py build --out`'s JSON and the pending-actions file beside it,
splices both into `assets/board.template.html`, and writes a page ready to publish as an Artifact.

The page it writes is stateful in one specific sense: it declares the `artifact` capability, so an
action taken on it is written back into the page as a new published version of itself. It never
holds state in the browser, and it never writes the ledger — see HOW-TO.md.

`--sync-command` has no default on purpose: the page prints that line to the operator as the way to
close the loop, and a default would eventually print a command nobody in this tree can run.

Usage:
    render_board.py --board state/board.json --sync-command '<the board.py sync line>' \
        [--actions state/pending.jsonl] [--template assets/board.template.html] \
        [--out build/board.html]

Exit 2 means a refusal: an input that is not the shape this reads, named.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

STATE_PLACEHOLDER = "__BOARD_STATE__"
ACTION_REQUIRED_FIELDS = ("candidate", "role", "action")
HERE = Path(__file__).resolve().parent


class RenderContractError(ValueError):
    """A board state, a pending-actions file, or the template is not the shape this reads."""


def parse_pending_actions(text: str) -> list[dict[str, Any]]:
    """Every non-blank line of a pending-actions file, parsed, in the order the surface wrote them.

    A malformed line refuses by its 1-based number rather than being skipped, the posture
    `board.parse_pending_actions` already holds: a dropped action is a judgment somebody made that
    no longer exists anywhere. The whole object is kept, including keys this script does not read,
    so a machine snapshot rides through to the page that will act on it.
    """
    actions: list[dict[str, Any]] = []
    for lineno, line in enumerate(text.splitlines(), start=1):
        if not line.strip():
            continue
        try:
            raw = json.loads(line)
        except json.JSONDecodeError as exc:
            raise RenderContractError(f"pending action line {lineno} is not valid JSON: {exc}") from exc
        if not isinstance(raw, dict):
            raise RenderContractError(
                f"pending action line {lineno} holds a {type(raw).__name__}, not an action object"
            )
        missing = [key for key in ACTION_REQUIRED_FIELDS if not raw.get(key)]
        if missing:
            raise RenderContractError(
                f"pending action line {lineno} names no {', '.join(missing)} — an action says who "
                "it is about, which record, and what was decided"
            )
        actions.append(raw)
    return actions


def page_state(board: dict[str, Any], pending: list[dict[str, Any]], sync_command: str) -> dict:
    """The three things the page needs: the board's data, what is waiting, and how to sync it.

    Pending comes from the actions file rather than from `board["boards"][*]["pending"]`, which
    board.py deliberately projects without the machine snapshot. The page needs the snapshot: an
    action captured on a row records the numbers the operator was looking at when they took it.
    """
    if not isinstance(board.get("boards"), list):
        raise RenderContractError(
            "the board state names no 'boards' list — this reads what `board.py build --out` writes"
        )
    return {"board": board, "pending": pending, "sync_command": sync_command}


def page_html(template: str, state: dict[str, Any]) -> str:
    """The template with the page's state spliced into its one placeholder.

    `<` is escaped so the embedded JSON can never close the script element that carries it — the
    same reason the page escapes it again when it republishes itself.
    """
    if STATE_PLACEHOLDER not in template:
        raise RenderContractError(
            f"the template carries no {STATE_PLACEHOLDER} placeholder — there is nowhere to put "
            "the board's state, and a page with no state is not a board"
        )
    blob = json.dumps(state, indent=2).replace("<", "\\u003c")
    return template.replace(STATE_PLACEHOLDER, blob)


def read_json(path: Path, what: str) -> dict[str, Any]:
    """One JSON object off disk, refusing by name rather than raising a traceback."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise RenderContractError(f"cannot read the {what} at {path}: {exc}") from exc
    except ValueError as exc:
        raise RenderContractError(f"the {what} at {path} is not valid JSON: {exc}") from exc
    if not isinstance(raw, dict):
        raise RenderContractError(f"the {what} at {path} is not a JSON object")
    return raw


def read_pending(path: Path | None) -> list[dict[str, Any]]:
    """The pending-actions file, or nothing at all when there is none.

    A missing file is a complete, ordinary state — nobody has touched the board yet — and is the
    one absence here that is never an error.
    """
    if path is None or not path.exists():
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise RenderContractError(f"cannot read the pending actions at {path}: {exc}") from exc
    return parse_pending_actions(text)


def main() -> int:
    """Read the three inputs, write the page, and name a refusal rather than raising."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board", required=True, help="the JSON `board.py build --out` wrote")
    parser.add_argument("--sync-command", required=True, help="the sync line the page shows")
    parser.add_argument("--actions", default=None, help="the pending actions not yet recorded")
    parser.add_argument("--template", default=str(HERE / "assets" / "board.template.html"))
    parser.add_argument("--out", default=str(HERE / "build" / "board.html"))
    args = parser.parse_args()
    try:
        state = page_state(
            read_json(Path(args.board), "board state"),
            read_pending(Path(args.actions) if args.actions else None),
            args.sync_command,
        )
        html = page_html(Path(args.template).read_text(encoding="utf-8"), state)
    except (RenderContractError, OSError) as exc:
        print(f"refused: {exc}", file=sys.stderr)
        return 2
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{out}: {len(state['board']['boards'])} board(s), {len(state['pending'])} pending")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
