# The eight buyer classes

A **buyer class** is a kind of person who can decide to take a call about a candidate nobody posted a
seat for. This file is the domain judgment behind the supply-led motion: for each class, **who they
are**, **which target hands them to you**, **whose domain you search**, **the titles you search for**,
and **what they actually decide**.

The vocabulary is closed. It is `candidate_marketing.buyers` in
`../../recruiting-support/references/categories.md`, and that file is where a fifth value would have
to be added first — nothing in this repository may spell one that is not there.

## Which category names which class

Read off `categories.md`'s `candidate-marketing` column. A candidate carrying two categories gets the
union, as every other block does.

| class | `ic` | `functional_leader` | `executive` | `over_market_executive` |
|---|---|---|---|---|
| `hiring_managers` | ● | ● | | |
| `ta_teams` | | ● | | |
| `post_round_ceos` | | | ● | ● |
| `carve_out_boards` | | | ● | ● |
| `retained_search_firms` | | | ● | ● |
| `pe_operating_partners` | | | | ● |
| `portfolio_talent_teams` | | | | ● |
| `vc_talent_partners` | | | | ● |

**The `ic` row is one class and that is the point**, not an oversight: for a working engineer the
buyer is the hiring manager at a stack-matched discovery target, the list is short and local, and
running the motion anyway is what makes "nobody is posting, and here is who to approach" a result
rather than an assumption (`categories.md`).

## The table

**Whose domain** is the column that silently ruins a buyer list if you get it wrong — the same failure
the entity rule closes on the trigger side (`../../hiring-triggers/references/source-rules.md`). Three
of these classes are searched at the **sponsor's** domain and one at the **funded company's**, off the
same event.

| class | who they are | seeded by | whose domain | titles to search | what they decide |
|---|---|---|---|---|---|
| `pe_operating_partners` | The sponsor's operating bench — the people who install leadership into a platform company. | `pe_platform`, `pe_add_on` — the row states this bench by name | **the sponsor's** | `operating partner` · `partner, portfolio operations` · `head of portfolio operations` · `managing director, operations` · `chief talent officer` | Which executive goes into which platform company, and when. |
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

## The gap this file will not paper over

`carve_out`, `ipo_prep` and `new_ceo` are listed as `over_market_executive` trigger kinds in
`categories.md`, and **their rows in `source-rules.md` state no `over_market_executive` cell at all** —
they state seats for the other three categories only. So `carve_out_boards` has a class here and no row
that hands it to you.

**The two tables disagree, and neither is edited from this motion.** The rule the skill applies: a
target of one of those kinds that already carries a seeded `buyers` array is usable, because the array
is the fact and the cell is only the reasoning; one that does not is reported as a gap and **no buyer
is invented for it**. This is the same posture `targets/netcapital.json` already records for
`exec_departure`, filed as evidence rather than resolved past a lane's footprint.

## The class with no target

`retained_search_firms` is seeded by no event, because a search firm never appears in a funding release
or an 8-K — it is reached because a candidate exists, not because a market moved. That is exactly what
`origin: marketing` is for in `../../hiring-triggers/references/target-contract.md`: a record whose
whole claim is the candidate rather than an event, with an empty `events` array, written by this motion.

**The rule for when a buyer becomes a target of its own**, and it is structural rather than a judgment
made per record:

- **The buyer decides for an entity already on file** → a `buyers` row on *that* target, never a target
  of its own. Delta-v Capital is a `buyers` row on `targets/hiddenlayer.json`; the `growth_round` row
  is explicit that "the investor is context and a `buyers` seed — never the target".
- **The buyer is itself the entity this practice would approach**, and no event named it → a target
  with `origin: marketing`, `events: []`, and its partners in `buyers`. A retained search firm is the
  standing case.

No such target is on file today, so the second half of that rule has no instance yet. It is written
here rather than discovered later, because a `marketing` origin the contract declares and nothing ever
writes is the defect shape this repository keeps closing.

## How the search is actually run

Both passes are the same free endpoint — `counterparty-source` / `vendor_people_search`, **0 credits**,
`connectors/apollo.connector.json`.

- **The title pass**: `q_organization_domains_list: ["<the domain>"]` plus `person_titles` from the row
  above. Similar titles are included by default, which is what you want — "Head of Talent" and "Talent
  Director" are the same seat at two firms.
- **The seniority pass**, when the title pass comes back thin: the same domain with
  `person_seniorities` instead. `["partner", "c_suite", "vp", "director"]` is the set measured to work
  against the live key; a small firm's whole bench is usually under ten people.
- **Say which pass produced each row.** A person found by title is a stated buyer; a person found by
  seniority is a candidate for being one, and you decided.

**The live measurement behind these numbers**, run against the paid key on 2026-09-07 and carried in
#21's pull-request body: `deltavcapital.com`, the sponsor named
by `targets/hiddenlayer.json`'s `growth_round` event — the title pass returned 1, the seniority pass
returned 6, and the lead-credit balance was 136 of 3,170 before and 136 of 3,170 after. No `email` and
no `phone` field appeared in either response; last names came back masked.

## What comes back, and what it is not

The free surface returns `first_name`, `last_name_obfuscated`, `title`, `id`, the employer — and
**availability flags**: `has_email`, `has_direct_phone`. Those flags say a reveal *could* return a
value. They are not values, they are not permission, and the reveal is not exposed by the connector
declaration at all. A buyer list is a list of people and their seats; it is never a contact list.

## Titles rot; this file is where they are argued with

These title sets are this practice's judgment about what the deciding seat is called this year, and
firm-side titles drift — a fund renames platform to talent, a sponsor folds portfolio operations into
its own C-suite. They are declared here, in one place, so that changing one changes every search
afterwards rather than being re-improvised per run. The skill's staleness window in
`tools/relock.py` is set against this file, not against the framing rules beside it.
