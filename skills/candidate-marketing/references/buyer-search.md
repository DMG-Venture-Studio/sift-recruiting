# Searching for buyers

Continues `references/buyer-classes.md`: the `seeded by` gap, the class with no target, how the search is run, what comes back, and how titles are argued with.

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

**Two more crossings, named here so the posture is consistent rather than selective.** A file that
refuses three gaps loudly and walks past two in silence has not applied a rule, it has applied a mood:

- **`pe_add_on` seeds nothing for this category, and is not in the `seeded by` column above.** Its row
  states seats for `ic`, `functional_leader` and `executive` only, and `categories.md` does not list it
  among `over_market_executive`'s trigger kinds either — so unlike the three above, **neither** table
  places it here. An add-on target therefore hands off no buyer for an over-market executive, and one
  is not invented for it.
- **`post_round_ceos` is searched at the funded company's domain, and the `growth_round` row says the
  buyer is "the sponsor's talent team, *not the company*".** The class is nonetheless authorized —
  spec §4.5 names "CEOs three to twelve months past a B/C/D round (the `growth_round` targets already
  on file)" explicitly, and `categories.md` carries `post_round_ceos` in the `executive` and
  `over_market_executive` buyer lists. So this class rests on the spec and the category table, **not**
  on a `source-rules.md` cell, and that is stated rather than smuggled in under the row. It is the
  third disagreement, and it is the one where the row is narrower than the spec.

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

Both passes are the same free endpoint — `counterparty-source` / `person.search_by_title_at_domain`, **0 credits**,
`connectors/apollo.connector.json`.

- **The title pass**: `q_organization_domains_list: ["<the domain>"]` plus `person_titles` from the row
  above. Similar titles are included by default, which is what you want — "Head of Talent" and "Talent
  Director" are the same seat at two firms.
- **The seniority pass**, when the title pass comes back thin: the same domain with
  `person_seniorities` instead. `["partner", "c_suite", "vp", "director"]` is the set measured to work
  against the live key; a small firm's whole bench is usually under ten people.
- **Say which pass produced each row.** A person found by title is a stated buyer; a person found by
  seniority is a candidate for being one, and you decided.

**Which title set a pass runs, settled:** at a sponsor's domain, run the **union of the title sets for
every sponsor-side class the candidate's plan names**, and record that union verbatim in the
`buyers[].why` of anything it finds. The class a person lands in is decided **from the title that comes
back**, never chosen before the search — because one firm's talent function is another's operating
partner, and the Delta-v run is the standing example: the title set found an Operating Partner at a
firm carrying no talent seat at all, and that person is the routing buyer. Narrowing the pass to the
one class the target's kind seeds would have missed him.

**The live measurement behind these numbers**, run against the paid key on 2026-09-07 and carried in
`field-reports/audits/2026-09-07-candidate-marketing-run.md`: `deltavcapital.com`, the sponsor named
by `targets/hiddenlayer.json`'s `growth_round` event — the title pass returned 1, the seniority pass
returned 6, and the lead-credit balance was 136 of 3,170 consumed before (3,034 left) and 135 of 3,170 after (3,035 left) — the meter moved by −1 across a run in which every call was on a `cost:free` surface and nothing can refund a credit; attributed to the vendor re-counting the single organization-enrichment charge from earlier that day (`field-reports/audits/2026-09-07-vendor-credit-cost.md`), and reported as measured rather than rounded to unchanged. No `email` and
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
