# /// script
# requires-python = ">=3.11"
# dependencies = ["fastmcp>=3,<4", "fastembed>=0.4,<1", "numpy>=1.26,<3", "starlette>=0.40,<2"]
# ///
"""list_board_openings and check_posting_still_open never relay a board's raw payload (#145), a
404 says how a real slug is found (#148), and every board fetch names itself (#150) — against
fixture payloads and a mocked urlopen, never the live board APIs.

#145's own motivating measurement: `list_board_openings(greenhouse, strivehealth)` relayed
1,616,020 characters for 55 openings. This pins, against fixtures, that a reply never exceeds its
stated bound, that a 404 names skill://posted-demand/references/what-to-sweep.md rather than just
the failure, that content on request is capped and says so when cut, that `pool_stats`' `next`
points at the same reference when a bench plan outreaches the pool (#148 AC-2), that every board
fetch carries a `User-Agent` and `Accept: application/json`, and that a 403 names them (#150).
Run with `uv run --script mcp/board_payload_test.py`.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "mcp"))
import server as srv  # noqa: E402 -- sibling module, path set immediately above

REFERENCE = "skill://posted-demand/references/what-to-sweep.md"
FAILURES = 0


def _fail(message: str) -> None:
    global FAILURES
    FAILURES += 1
    print(f"FAIL {message}")


def _ok(message: str) -> None:
    print(f"ok   {message}")


def _greenhouse_url(slug: str) -> str:
    return srv._BOARD_ENDPOINTS["greenhouse"].format(slug=slug)


def _fake_board_get(fixtures: dict[str, object]):
    """A stand-in for `_board_get` that answers only the urls it was given — anything else is a
    test bug, not a real fetch, and raises loudly rather than reaching the network.
    """
    def _get(url: str) -> object:
        if url not in fixtures:
            raise AssertionError(f"test fixture asked for an unregistered url: {url}")
        value = fixtures[url]
        if isinstance(value, Exception):
            raise value
        return value
    return _get


class _FakeResponse:
    """A context-managed stand-in for `urllib.request.urlopen`'s return value."""

    def __init__(self, body: bytes) -> None:
        self._body = body

    def __enter__(self) -> _FakeResponse:
        return self

    def __exit__(self, *exc_info: object) -> bool:
        return False

    def read(self) -> bytes:
        return self._body


def check_board_request_headers() -> None:
    """Every board fetch sends a `User-Agent` naming this practice by contract version, and
    `Accept: application/json` — Ashby 403s a request carrying neither (#150).
    """
    import urllib.request
    from unittest import mock

    captured: list = []
    with mock.patch.object(
        urllib.request, "urlopen",
        side_effect=lambda request, timeout=30: captured.append(request) or _FakeResponse(b'{"jobs": []}'),
    ):
        srv._board_get(_greenhouse_url("acme"))
    if not captured:
        _fail("_board_get never called urlopen")
        return
    sent = captured[0]
    user_agent, accept = sent.get_header("User-agent"), sent.get_header("Accept")
    if user_agent and user_agent.startswith("sift-recruiting/") and srv._BOARD_REPO_URL in user_agent:
        _ok(f"board fetch sent User-Agent {user_agent!r}")
    else:
        _fail(f"board fetch's User-Agent is wrong: {user_agent!r}")
    if accept == "application/json":
        _ok("board fetch sent Accept: application/json")
    else:
        _fail(f"board fetch's Accept header is wrong: {accept!r}")


def check_403_names_headers() -> None:
    """A 403 (or any non-404 HTTP failure) names the request headers this practice sent, so the
    next 403 is a real one rather than a repeat of #150.
    """
    import urllib.error
    import urllib.request
    from unittest import mock

    def _forbidden(request: urllib.request.Request, timeout: int = 30) -> None:
        raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", {}, None)

    with mock.patch.object(urllib.request, "urlopen", side_effect=_forbidden):
        try:
            srv._board_get(_greenhouse_url("acme"))
        except RuntimeError as exc:
            message = str(exc)
        else:
            _fail("a 403 did not raise RuntimeError")
            return
    if "403" in message and "User-Agent" in message and "Accept" in message:
        _ok(f"a 403 refusal names the headers sent: {message}")
    else:
        _fail(f"a 403 refusal does not name the request headers: {message}")


def check_bounded_rows() -> None:
    """Three openings, one carrying ~40,000 characters of escaped-HTML content, list as rows under
    the cap with a bounded excerpt and never the raw `content` field.
    """
    long_content = "&lt;p&gt;" + ("word " * 8000) + "&lt;/p&gt;"
    payload = {"jobs": [
        {"id": 1, "title": "Role One", "location": {"name": "Remote"},
         "updated_at": "2026-09-01T00:00:00-04:00", "absolute_url": "https://x/1"},
        {"id": 2, "title": "Role Two", "location": {"name": "Remote"},
         "updated_at": "2026-09-02T00:00:00-04:00", "absolute_url": "https://x/2",
         "content": long_content},
        {"id": 3, "title": "Role Three", "location": {"name": "Remote"},
         "updated_at": "2026-09-03T00:00:00-04:00", "absolute_url": "https://x/3"},
    ]}
    srv._board_get = _fake_board_get({_greenhouse_url("acme"): payload})
    result = srv.list_board_openings("greenhouse", "acme")
    if result.get("openings_total") != 3 or len(result.get("openings", [])) != 3:
        _fail(f"expected 3 openings, got {result}")
        return
    _ok("three openings listed, none dropped")
    if "truncated_at" in result:
        _fail("truncated_at present under the row cap")
    row_two = result["openings"][1]
    if "content" in row_two:
        _fail("a row carries the raw `content` field — the whole point is that it must not")
    elif row_two.get("excerpt") and len(row_two["excerpt"]) <= srv.EXCERPT_CHARS:
        _ok(f"row 2's excerpt is {len(row_two['excerpt'])} chars, under the {srv.EXCERPT_CHARS}-char cap")
    else:
        _fail(f"row 2 carries no bounded excerpt: {row_two.get('excerpt')!r}")


def check_row_cap() -> None:
    """150 openings answer with exactly `LIST_ROW_CAP` rows and a stated `truncated_at`."""
    payload = {"jobs": [
        {"id": i, "title": f"Role {i}", "location": None, "updated_at": None, "absolute_url": None}
        for i in range(150)
    ]}
    srv._board_get = _fake_board_get({_greenhouse_url("bigco"): payload})
    result = srv.list_board_openings("greenhouse", "bigco")
    ok = (
        result.get("openings_total") == 150
        and len(result.get("openings", [])) == srv.LIST_ROW_CAP
        and result.get("truncated_at") == srv.LIST_ROW_CAP
    )
    if ok:
        _ok(f"150 openings capped at {srv.LIST_ROW_CAP} rows, openings_total and truncated_at both stated")
    else:
        _fail(
            f"row cap not honoured: openings_total={result.get('openings_total')}, "
            f"rows={len(result.get('openings', []))}, truncated_at={result.get('truncated_at')}"
        )


def check_404_names_the_reference() -> None:
    """A 404 on both tools says how a slug is actually found, never just the failure."""
    url = _greenhouse_url("guessed")
    srv._board_get = _fake_board_get(
        {url: srv._BoardSlugNotFound(f"board API answered 404 for {url}")}
    )
    listed = srv.list_board_openings("greenhouse", "guessed")
    checked = srv.check_posting_still_open("greenhouse", "guessed", "1")
    if REFERENCE in listed.get("refused", ""):
        _ok("list_board_openings' 404 names the posted-demand reference")
    else:
        _fail(f"list_board_openings' 404 does not name {REFERENCE}: {listed}")
    if REFERENCE in checked.get("evidence", ""):
        _ok("check_posting_still_open's 404 names the posted-demand reference")
    else:
        _fail(f"check_posting_still_open's 404 does not name {REFERENCE}: {checked}")


def check_content_on_request() -> None:
    """`content=True` returns one posting's plain text, capped, with `truncated` stated."""
    board_url = _greenhouse_url("acme")
    job_url = f"{board_url}/999"
    long_content = "&lt;p&gt;" + ("word " * 6000) + "&lt;/p&gt;"  # strips to well over the cap
    srv._board_get = _fake_board_get({
        board_url: {"jobs": [{"id": 999, "title": "Big Role", "location": None,
                               "updated_at": None, "absolute_url": None}]},
        job_url: {"content": long_content},
    })
    result = srv.check_posting_still_open("greenhouse", "acme", "999", content=True)
    content = result.get("content", {})
    if content.get("truncated") is True and len(content.get("text", "")) == srv.CONTENT_CHAR_CAP:
        _ok(f"content capped at {srv.CONTENT_CHAR_CAP} chars with truncated: true stated")
    else:
        _fail(
            f"content not capped/stated correctly: truncated={content.get('truncated')}, "
            f"len={len(content.get('text', ''))}"
        )


def check_thin_pool_hint() -> None:
    """`pool_stats`' `next` names the posted-demand skill when a bench plan outreaches the pool
    (#148 AC-2), and stays silent once the pool meets it.
    """
    bench_records = [{"id": "cand-1", "search_plan": {"coverage": {"expected_thickness": 5}}}]
    thin = srv._thin_pool_hint(2, bench_records)
    if thin and REFERENCE in thin:
        _ok("a thin pool against a bench plan names the posted-demand reference")
    else:
        _fail(f"a thin pool against a bench plan did not name {REFERENCE}: {thin!r}")
    met = srv._thin_pool_hint(10, bench_records)
    if met is None:
        _ok("a pool that already meets expected_thickness produces no hint")
    else:
        _fail(f"a pool that meets expected_thickness still produced a hint: {met!r}")


def main() -> int:
    """Every board-payload behaviour #145, #148 and #150 promise, checked against fixtures."""
    check_board_request_headers()
    check_403_names_headers()
    check_bounded_rows()
    check_row_cap()
    check_404_names_the_reference()
    check_content_on_request()
    check_thin_pool_hint()
    print(f"\n{FAILURES} failure(s)" if FAILURES else "\nall board-payload checks passed")
    return 2 if FAILURES else 0


if __name__ == "__main__":
    raise SystemExit(main())
