# Architecture conventions

The standing guardrails the architecture review checks each diff against. Scope is **module
shape** — depth, seams, coupling, dependency direction — not domain intent (that is
canon-conformance) and not lint-tier maintainability (that is dmg-code-quality's sensors).

**Contract of this file.** A line lands here only when it has been observed three times, or when
a review establishes it deliberately and says so in `review-log.md`. Each convention is stated so
that a reader can check a diff against it without asking the author what was meant. A convention
that fights a recorded decision is not silently applied — the decision is recommended for
reopening instead.

Seeded 2026-09-07 from the first recorded review (`cluster/connectors`, 87bcfb5).

---

## C1 — Judgment lives in a declaration; code reads it and never restates it

This repository's capture surfaces are declarations under `connectors/` plus thin readers in
`mcp/server.py`. The seam is: **the declaration says what, the code says how.** A value that
appears in a declaration must not also appear as a literal in code — a rate limit, a URL, a form
type, a kind. If code needs it, code reads it. A duplicated value is a silent-drift generator:
the file that is edited is the one that does not take effect.

Corollary: a declaration's own comment about which code enforces it (`"enforced_by": ...`) is
evidence the value should be read, not evidence it need not be.

## C2 — A declaration has exactly one reader, and the reader is named from the declaration

The repository's signature defect is working machinery with no way in. A declaration read by
nothing is that defect in data form. A declaration read by *many* things is a shared module
accreting concerns. One reader, named in the file, is the shape.

When one file is read by two functions for two unrelated slices — a transport URL here, a
judgment table there — that is a seam smell: two concerns are sharing a filename. Split the file
or accept it explicitly in the review log.

**Corollary, added 2026-09-07 (`ticket/24`): the naming lands in the diff that adds the reader.**
The obligation above is one line in the cited file, and one line is inside every footprint — a diff
large enough to add a reader is large enough to say so where the declaration lives. Three
consecutive reviews deferred it instead, each time as "pre-existing and out of footprint" (#45's W9
mitigation, #23's finding 6, #24's finding 6), and the result is `categories.md`: no Readers section
at all, three readers, and `check_targets.py:16` carrying a note that says so
("a second reader of both tables' column order, which neither doc names yet") that nothing has ever
acted on. Deferring is what makes the count grow; the fix does not get cheaper by waiting. The same
line covers the second half — a declaration must also **declare the fields a reader joins to**:
`derive.py:40` joins to top-level profile `titles` and `stack` that
`candidate-profile-contract.md` does not declare anywhere.

## C3 — The refusal contract survives the declaration

A tool whose interface promises `{"refused": <reason>}` as a value, never an exception, must
honour that for **malformed declaration data** as well as for unreachable networks. Parse errors,
missing keys and shape violations in `connectors/*.json` are inputs like any other. A tool that
refuses an unreachable feed by name but raises on a trailing comma has an interface narrower than
it claims.

## C4 — `$`-prefixed keys are comments, stripped in one place

Declarations carry prose in `$note` / `$comment` / `$verified` keys. The strip is a property of
reading a declaration, so it belongs in the declaration reader — not re-implemented at each call
site that happens to iterate a declared mapping.

## C5 — A plural name must iterate; a singular implementation gets a singular name

One-adapter-hypothetical: do not build (or *name*) the abstraction until the second concrete case
exists. A function called `mount_declared_connectors` that hardcodes one filename and one gate
variable is an abstraction announced and not built — the next reader either trusts the name and is
wrong, or reads the body and wonders which is authoritative. Either iterate for real or name the
one case.

The inverse leak also counts: a genuinely general helper named for the single declaration that
first used it makes the next caller write a second copy.

## C6 — A detached thread must not mutate the server after its deadline has been reported

A bounded probe that abandons a worker is honest only if abandonment is enforced. A daemon thread
still holding a reference to the live server object can complete after the timeout line has been
printed and mutate the tool registry mid-session — which makes the reported outcome false at an
arbitrary later moment. Bound the work *and* fence the mutation: check a cancellation flag
immediately before the mutating call.

## C7 — Cross-file coupling stated in prose needs a mechanical drift detector

When one file says "if you change a row here, change that file with it", that coupling is real and
the prose is not the guard. Either the derived file is generated, or a check in `tools/` fails on
divergence, or the coupling is recorded in the review log as accepted with its blast radius named.
`tools/relock.py` is this repository's existing shape for that; a skill directory that is
load-bearing for a declaration and absent from its `SKILLS` map is a gap.

## C8 — A registry may name tools that do not exist yet; the *name join* must be checked

`bindings.json` is rung (a) of a resolution ladder: it declares which tool fills which capability
slot, and the live tool list is rung (b). Naming a tool that only exists when a connector is
mounted is therefore **correct**, not dangling. What is not correct is leaving the derivation
unchecked: a bound name like `vendor_people_search` is `{connector.id}_{transforms[*].name}`
joined by a mount-namespace convention that lives in a third-party library. Nothing in the diff
recomputes that join, so a rename inside a declaration silently empties a slot. The check is a
test, not an abstraction.

## C9 — `mcp/server.py` is one file by decision; seams are recorded, not cut

The plugin manifest, `Dockerfile` (`CMD ["uv", "run", "--script", "mcp/server.py"]`) and the Fly
deployment all name that one PEP-723 script, and the image is warmed offline against exactly its
inline dependency block. The single-file property is a **decision**, and this review does not
re-litigate it. When a coherent seam appears inside the file, it is named in the review log with
its trigger condition, so the eventual cut is a recorded move rather than a surprise.

## C10 — A checker's scope is a walk, not a hand-kept list

A check that carries a list of the things it checks does not fail when something new lands outside
the list; it stays green and says nothing, which is this repository's signature defect wearing a
passing exit code. Three instances, the first already ruled:

1. `tools/relock.py`'s `WINDOWS` — iterated a list and never saw `skills/hiring-triggers`,
   `skills/company-discovery` or `skills/posted-demand` for two whole tickets. Inverted to a walk
   in #33.
2. `mcp/server.py`'s `_bindings_name_check` (deleted in #95 along with the local Apollo mount it
   validated) scanned exactly three files for stale tool names. Ten files in the tree name
   `vendor_*`; #19 added three of them.
3. `.dockerignore` — a hand-kept list of the corpus directories that must never reach a registry.
   `targets/`, a corpus directory by the target contract's own words, landed outside it in #19 and
   nothing said so.

The shape: enumerate the tree, and red by name on anything a declared window / exclusion / reason
does not cover. A deliberate exception is a dated, reasoned entry (`EXCLUDED`, `cq-allow`), never
an absence.

Corollary for the inverse: a walk must be bounded by what is *under review*. `directory_hash`
walking `rglob("*")` sweeps in build artifacts, which is a walk over the wrong tree — the scope is
tracked content, not bytes on disk.

## C11 — A store owns what cannot be re-fetched; everything else is a dated cache

The deletion test, applied to state rather than to code: delete this record and ask whether the
fact can be fetched again.

- **It cannot** — the record is the only copy, and that is the reason the store exists. A capture
  window that has rolled past, a confirmation somebody made once, a date corrected off a filing, the
  day a posting first appeared, a dated *reading* of a judgment table.
- **It can** — the record is holding a cache. It carries the date it was taken and is never
  presented as current. A cache with no date is worse than no cache, because it reads as live.
- **A live surface answers it at render time** — then it is read at render time and not written at
  all. `warmth` is the standing example and the reason this third case is named separately: it is
  not a store decision, it is the absence of one.

The line is drawn **once, at the store's own contract**, not per-writer: where several motions write
one directory, a writer inherits the line rather than re-deciding it that day. That places an
obligation on where the contract lives — a store written by several modules needs a contract that
sits in none of them.

Established deliberately 2026-09-07 (`ticket/19`) rather than on three sightings, because the
amended target contract forward-references this file for it. Instances already conforming: `pool/`
(`retrieved` + `verifier` on every record), `warmth`, and now `targets/`. (The append-only
`judgments.jsonl` conformed too, until the ledger was retired on 2026-09-17.)

**Corollary, added 2026-09-08 (`ticket/62`): a store's contract includes its lifetime, and a store
whose lifetime is shorter than the change it exists to detect is not a store.** The dated-cache half
above asks *when was this taken*; this asks *how long does it survive*, and on a wake-on-request
deployment the two are different questions. `fly.toml` sets `auto_stop_machines = "stop"` with
`min_machines_running = 0`, so anything held in process memory dies on every idle stop —
`deploy.md:162-163` already ruled on exactly that for MCP sessions, measured rather than assumed,
which is why the server is `stateless_http=True`. A module-level dict holding "what the disk looked
like last time" therefore answers only for changes that happened while the process happened to be
awake, and the caller cannot see whether it was. Two more obligations follow from the same line, and
both are one sentence at the store: **who owns the state** (one shared bearer token means the
previous reading belongs to an anonymous other caller, and this caller's read destroys it), and
**what the annotations then claim** — `idempotentHint: True` is false for any tool whose answer
depends on whether it was called before. Sightings: the MCP session (designed away), `_rankings_dir()`
(the good shape while it existed — a store whose docstring stated how long a trace lived and on
what medium; retired with the judgment ledger, 2026-09-17), and `mcp/server.py`'s `_SNAPSHOTS`
(the missing one). Where a caller can hold the previous reading
itself, that is the deeper seam and this repository already has it under its own heading:
`exclude`, "the session you carry yourself" (it read `exclude` and `trace_id` until the ranking
trace went with the judgment ledger, 2026-09-17).

## C12 — A citation across skill directories is a dependency the lock cannot see; state the edge, never copy across it

`skills-lock.json` hashes one directory at a time. A file in skill A that cites a file in skill B
therefore carries a dependency edge that reds nothing when B changes: A's hash is unchanged, A's
window keeps running, and A's reader acts on a reading of B that B no longer supports. Three
obligations, all cheap:

1. **The cited file names its prose readers**, not only its code ones — C2's second half, extended
   past `mcp/server.py` to the skills that cite it through `../`.
2. **The citing file says what it takes** — a value, a rule, or the whole authority — so that an
   edit to the cited file can be recognised as crossing the edge.
3. **A citing skill whose staleness window is longer than the cited file's may not copy its
   content.** The copy is guaranteed to outlive the original by the difference:
   `skills/candidate-marketing` at 30d quoting `source-rules.md`'s cells at 14d means the quote can
   be two windows stale before anything reds. This is C1 across a directory boundary, and the
   staleness arithmetic is what makes it worse than C1 inside one file.

The best-shaped instance in the tree is the counter-example worth naming:
`candidate-marketing/references/brief-shape.md:7-9` states its relation to the file it depends on
("`role-brief`'s own SKILL.md is the parent text and its rules hold except where inverted here")
and states which governs on disagreement. That is an adapter absorbing a parent downward. A table
of the parent's cells copied into the child is the same dependency with the absorption skipped.

Promoted 2026-09-07 (`ticket/21`) on three occurrences: `hiring-triggers/SKILL.md`'s citations into
`sourcing-sweep` and `recruiting-support` (#19, recorded as W7); `check_targets.py` against
`source-rules.md` and `categories.md` (#45, W9's stated mitigation); `candidate-marketing`'s fifteen
`../` citations across four sibling skills (#21).

## C13 — A runtime module cites its store's contract; the contract cites the convention

`docs/architecture/conventions.md` is this review's own memory and its C-numbers are an *index*, not
a stable interface: they are assigned in promotion order, and a renumber or a merge would leave every
citer pointing at a rule it did not mean. A skill, a reference or a skill-local script that cites
`C11` by number has reached one altitude past its own dependency — around the store contract that
exists precisely to hold the rule for it — into the review layer above.

The direction is one-way and it already exists in the tree:
`target-contract.md:200-203` cites C11 for the store it governs, and a reader of `targets/` gets the
rule by reading that contract. `tools/` is the exception that proves it: `check_targets.py` cites
"C11's mechanical half" because it *is* the mechanical half — the gate tier and the convention tier
are the same altitude.

Fix shape, always one line: cite the store's own contract row (`target-contract.md`'s **Read, never
stored** / **Cached** rows), not the convention number.

**Correction, 2026-09-08 (`ticket/62`): those three rows moved.** They now live in
`mcp/state_contract.json` at `expected_from_agent` → `targets` → `fields`, served as the
`state://contract` resource, with `target-contract.md` carrying a pointer. The prescription is
unchanged — cite the store's own contract row, never the convention number — but a citer written
against the old location now resolves through one hop, and the six that exist
(`tools/check_targets.py:63`, `so-what`'s `SKILL.md:98-99`, `card-shape.md:31,34`, `pairs.py:27`)
were all written on this fix shape. When one of those files is next edited, point it at where the row
is. The moved rows are also the first content in this repository to sit under no staleness window; see
`review-log.md` 2026-09-08, W16.

Promoted 2026-09-08 (`ticket/23`) on five sightings across two tickets, after the ruling was recorded
in `review-log.md` and reproduced in the very next diff. **Three of the five no longer stand**, and
the count is the evidence for promoting, not a census of live defects:

| sighting | state |
|---|---|
| `candidate-marketing/SKILL.md:149` (#21) | ruled, and since deleted |
| `candidate-marketing/references/brief-shape.md:105` (#21) | **the one standing instance** — still cites `(C11)` |
| `so-what`'s `SKILL.md`, `references/card-shape.md`, `scripts/pairs.py` (#23) | **fixed in-lane before the PR opened**, on the architecture review's finding 2; all three now cite the contract's own **Cached** / **Read, never stored** rows (`SKILL.md:98-99`, `card-shape.md:31,34`, `pairs.py:26-27`) |

A ruling that lives only in the log is one a lane has to have read; this file is the one it is
checked against — and #23 is the case that argues it, because the lane reproduced the ruling three
times and then cleared it the same day the convention was written down.

## C14 — An artifact reached through two interfaces gets exactly one adapter *per contract* — not one per mechanism

A generated or foreign artifact consumed both as a CLI and as an imported module is being reached
through two interfaces, and the second one is usually unversioned, undocumented, and not this
repository's to edit. It gets **one named adapter**: the path is inserted once rather than per call,
an `ImportError` leaves as the same `Refused` a subprocess failure produces, and the docstring is the
single place a reader learns the second contract exists at all.

The unit is the **contract**, not the four lines of `sys.path`-and-`import_module`. Two adapters
whose bodies are nearly identical are correct when they cross two different contracts, because the
adapter's product is the docstring naming which contract you are crossing and a refusal string that
names what is missing and why it matters. Collapsing them into `_imported(dir, name)` saves four
lines and leaves both of those with nowhere to live, and gives two unrelated failures one message.
C5 still governs the naming: one concrete case gets a singular name and no parameter it does not
iterate over.

Promoted 2026-09-08 (`ticket/62`), on the shape `ticket/61`'s addendum recorded in full and reserved
this number for. Three occurrences of the first contract — `validate_record`'s inline `import verify`,
`_coverage_module`, `_match_module` — became `mcp/server.py`'s `_rendered(name)`, which reaches
the generator's rendered scripts. `mcp/server.py`'s `_checker()` is the first instance against a
**different** contract (`tools/check_targets.py`, this repository's own, sharing `EMAIL_RE` and
`PHONE_RE`), and it is what establishes that the unit is the contract: its reason to exist is not
fragility but that a pattern must have exactly one home, and it says so on the line.

## C15 — When definition order and registration order are deliberately different, one function reconciles them, and the reconciler's window must be the whole file

A file may register its served surface in an order its own layout does not produce. That is
legitimate and sometimes required: the order a cold client meets a practice is a decision about the
front door, and encoding it in file layout puts it where nothing states it and where inserting a
function silently rewrites it. What makes the split legal is not the order tuple — it is the
**reconciler**: one function that compares *what is marked* against *what is listed* and refuses at
import when they disagree, in both directions.

Both directions, because they fail differently and both fail silently:

- **Marked and not listed** — a tool that exists and nothing can call. This repository's signature
  defect, wearing a passing import.
- **Listed and not marked** — registered without its annotations, so a read-only binding quietly
  loses it and the loss is invisible on both sides of the wire.

Two obligations follow, and the second is the one that is easy to miss:

1. **The marked side is a walk, not a second list** — C10, applied to the surface a client sees.
   Enumerate the module; do not keep a register of the things you register.
2. **The walk's window must be the whole file, and a `globals()` walk cannot have that
   property.** `globals()` holds what has been defined *so far*, so the walk is bounded by where it
   is called, not by the file. Anything below the call sits in neither set and both halves of the
   check stay silent — C10's failure mode with none of C10's visibility, arriving at exactly the
   moment someone adds a tool. Two things follow, and they are not the same thing:

   - **Mitigation, at the call site:** the reconciler's one call is the **last statement in the
     module**. That is checkable by eye and it is the most a `globals()` walk can do. It does not
     close the class — code appended below it, or after an `if __name__` guard, is still outside —
     so the call carries a comment saying it is a floor and not a fence.
   - **Closure, one tier up:** the reconciliation that cannot be evaded is a **gate that reads the
     source** — parse the module for the marker decorator and compare that set to the order
     declaration. At the `tools/` tier, parsing a file costs nothing and is already the idiom;
     inside the module it would mean import-time filesystem work, which this repository has removed
     once by ruling. Until that gate exists, the residual is a recorded watch, never a closed
     finding.

A file with more than one registration mechanism states which the reconciler covers and which it
does not — an uncovered mechanism is fine when it is named and a hazard when it is merely absent.

Established deliberately 2026-09-08 (`cluster/fresh-run`, #112) rather than on three sightings,
because `mcp/server.py`'s `served` / `REGISTRATION_ORDER` / `_register` is the first instance of this
seam class in the tree and the next lane to copy it will copy the tuple, which is the half that is
safe on its own only by accident. **Cited by name and not by line, deliberately:** this file is read
against every future diff and a coordinate in it is stale on the next commit — which is exactly what
happened to the three this convention was promoted with, inside the same cluster. Line numbers belong
in `review-log.md`, where an entry is dated and its coordinates are true of the commit it names.

**Obligation 2 amended the same day, at `60b343e`, and the tree is why.** As first written it said
only "invoke the reconciler after every definition it is meant to see". The lane satisfied that
exactly — the `_register(REGISTRATION_ORDER)` call is the last statement in the module, with a
comment giving the reason — and the defect the obligation exists to prevent was still live:
a `@served` function injected between that line and `if __name__` imports without a word. A rule that
can be fully met and still leave its own defect standing is under-specified, so it now names the
mitigation as a mitigation and says where the closure lives. Recorded rather than rewritten, on
C13's precedent: the prescription's spirit is unchanged, its mechanics were wrong.
**Both halves now have an instance, one commit after the amendment was written** (`0d2ec1f`):
`mcp/server.py` carries the mitigation, and `tools/relock.py`'s `check_registration_order` is the
closure — it parses the module, finds the reconciler's call, and reds on any marked function below
it. **Its window is module top level, deliberately** (`6674567`): a marked function nested inside
another function never executes at import and is not a ghost tool, so widening the walk would red on
a correct shape. A closure states the window it covers — that is the same obligation this convention
puts on a file with more than one registration mechanism, one tier out. Read that pair as the worked example of this convention. See `review-log.md` 2026-09-08, finding
7 and the two addenda.
