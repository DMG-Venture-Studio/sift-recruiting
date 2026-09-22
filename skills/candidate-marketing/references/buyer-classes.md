# The eight buyer classes

A **buyer class** is a kind of person who can decide to take a call about a candidate nobody posted a
seat for. This file is the domain judgment behind the supply-led motion: for each class, **who they
are**, **which target hands them to you**, **whose domain you search**, **the titles you search for**,
and **what they actually decide**.

The vocabulary is closed. It is `candidate_marketing.buyers` in
`../../recruiting-support/references/categories.md`, and a ninth value is added there first and
validated against `contract.json`'s `query_fields.search_plan` shape — nothing in this repository may
spell one that is not in both.

## Which category names which class

**Read it off `categories.md`'s `candidate-marketing` column; it is deliberately not copied here.**
That file carries a 180-day window and this directory carries 30, so a copy would outlive the original
by the difference and no lock spans the two directories to catch it. At runtime the mapping is not the
path anyway — Step 1 reads `buyers` off the candidate's own `search_plan`, which `search-init` already
derived from that column. A candidate carrying two categories gets the union, as every other block
does.

**One thing worth saying that the column cannot**: the `ic` row names a single class, and that is the
point rather than an oversight. For a working engineer the buyer is the hiring manager at a
key-matched discovery target — the list is short and local, and running the motion anyway is what
makes "nobody is posting, and here is who to approach" a result rather than an assumption
(`categories.md`).

## The table

**Whose domain** is the column that silently ruins a buyer list if you get it wrong — the same failure
the entity rule closes on the trigger side (`../../hiring-triggers/references/source-rules.md`). Three
of these classes are searched at the **sponsor's** domain and one at the **funded company's**, off the
same event.

| class | who they are | seeded by | whose domain | titles to search | what they decide |
|---|---|---|---|---|---|
| `pe_operating_partners` | The sponsor's operating bench — the people who install leadership into a platform company. | `pe_platform` — and only that row, which states this bench by name | **the sponsor's** | `operating partner` · `partner, portfolio operations` · `head of portfolio operations` · `managing director, operations` · `chief talent officer` | Which executive goes into which platform company, and when. |
| `portfolio_talent_teams` | The sponsor's in-house talent function, standing between a fund and its companies. | `growth_round`, `pe_platform` — "the sponsor's talent team is the buyer, not the company" | **the sponsor's** | `head of talent` · `talent partner` · `director of talent` · `vice president of talent` · `head of executive search` | Who gets introduced to which portfolio CEO. They rarely hire; they route. |
| `vc_talent_partners` | The same function at a venture firm, usually called platform. | `growth_round` | **the sponsor's** | `talent partner` · `head of talent` · `partner, talent` · `head of platform` · `head of people` | Which of the fund's companies hears about this person at all. |
| `post_round_ceos` | The CEO of a company three to twelve months past a round, whose funded plan has outgrown the team that wrote it. | `growth_round` — and here the entity is **the funded company**, not the sponsor | **the target's own** | `chief executive officer` · `ceo` · `founder` · `co-founder` · `president` | Whether to create a seat that was never going to be posted. The only class that can invent the job. |
| `carve_out_boards` | The board being assembled for an entity being spun out, hiring a standalone C-suite from nothing. | `carve_out` — **see the gap below** | the sponsor's, then the spun entity's once it has one | `board member` · `director` · `chairman` · `operating partner` · `managing director` | The standalone CIO/CFO/CHRO the parent used to provide. |
| `retained_search_firms` | Retained executive search — competitor and channel at once, and the spec says so without softening it. | **no event seeds this class** — see "the class with no target" below | **the firm's own** | `partner` · `managing partner` · `principal` · `practice leader` · `managing director` | Whether to put this candidate into a search they are already running for someone else. |
| `hiring_managers` | The person the seat would report to, one level above it. | a `discovery` target with matching `stack.evidence`; an `agency_posting` target whose employer was identified | **the target's own** | the function at `head of` / `vice president of` / `director of`, plus the seat's own title one level up | Whether to interview. |
| `ta_teams` | The company's own recruiting function. | the same targets as `hiring_managers` | **the target's own** | `head of talent acquisition` · `talent acquisition manager` · `head of recruiting` · `recruiting manager` · `technical recruiter` | Whether to run a process — never whether to create the seat. |

## Board or operator — the elicited answer that re-weights the list

`../../recruiting-support/references/elicitation-playbook.md` asks every `executive` and
`over_market_executive` whether they want to **run it or govern it**, and states plainly that "a
board-curious executive and an operating executive get different buyer lists and different briefs."
That answer is elicited, it lands in `elicitation_notes` in the candidate's own words, and **this
file is where it changes something**:

| the elicited answer | which classes lead |
|---|---|
| **operator** — wants to run the function | `pe_operating_partners`, `portfolio_talent_teams`, `vc_talent_partners`, `post_round_ceos` |
| **board-curious** — wants to govern it | `carve_out_boards` first, then the sponsor classes, because a sponsor who knows a person as a board candidate introduces them differently |
| **both**, or not asked | the whole row for the category, and the brief says which it was |

It re-weights the order the classes are worked; it never removes one, for the same reason a
preference annotates and never filters (`../../recruiting-support/SKILL.md`). **And "not asked" is a
real third state** — the playbook lists this as the question people skip. A brief built without it
says so rather than assuming the candidate wants to operate.

## Continued in

- `references/buyer-search.md` — the `seeded by` gap, the class with no target, how the search is run, what comes back, and how titles are argued with
