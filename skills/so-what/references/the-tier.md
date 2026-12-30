# Step 3 — Acted upon: the tier

**Which tiers are open has a home now: `practice.json`, at the repository root** (owner's ruling,
2026-09-09, #129 and #76). Read it fresh every time — `pool_stats`' `practice` block carries the
same file — never assume a default and never carry yesterday's read into today's card.

| Tier | Default | What it does | Who acts |
|---|---|---|---|
| `draft` | on | a draft **for you to send by email**, plus a talk track | you |
| `sequence_draft` | on | a multi-step sequence draft **for you to send** | you |
| `sequence_create_and_run` | off | proposes the sequence draft above and, **behind the consumer's gate**, creates and runs it (`outreach.sequence_create`, `outreach.sequence_add_contacts`) | the gate, then the connector |
| `send_via_email_cc` | off | proposes the email draft above and, **behind the consumer's gate**, sends it as you with you in copy (`outreach.email_send`) | the gate, then the connector |

**The two sending tiers are opt-in.** They ship off; turn one on by setting its `tiers.<name>` to
`true` in `practice.json`. `draft` and `sequence_draft` need no outreach connector.

**Reachable and chosen are both on disk now, and they are still two different facts.**
`connectors/apollo.connector.json` records what this practice's declared toolset *can* reach — five
transforms carry `hitl: gate` and `enabled: true`: `outreach.sequence_create`, `outreach.sequence_add_contacts`, `outreach.email_send`, and `person.reveal_contact` (the reveal,
`references/card-shape.md` and step 4 below). `practice.json` records which tiers this *practice* has
turned on. Both must
hold before you act above `draft`: a tier `practice.json` has off is refused **by name and by
file** — say "`practice.json`'s `tiers.<name>` is off" rather than a shrug — and a tier
`practice.json` has on but the connector does not carry gated and enabled is a declaration bug, not
yours to route around.

**When `practice.json` itself is missing, refuse by name rather than guessing.** `pool_stats`
reports `practice.present: false` when no `practice` content was handed to it, the same way it
reports an empty pool — named, not a silent "every tier reads off". This server reads no
`practice.json` of its own (#157): pass its parsed content to `pool_stats` yourself. Tell the
operator to write `practice.json` at the repository root with the shape above (`{"tiers": {...},
"reveal": {"per_session_cap": n}}`); do not invent a default and do not treat "no file" as "every
tier on" either.

**The gate is the consumer's, and this practice only declares it.** `deploy.md` states it plainly:
Tower's part holds the tool, asks the person, and this machine never sends and never gates. A
gated-and-enabled transform is not a green light from here — it is this practice's own statement of
what it would call if the operator says go.

**`draft` is the bar, in the owner's words: "a reasonable draft about the candidate and why now,
based on the right context."** Right context means the card above it — this company, this trigger,
this person, this reader. A draft that would serve any candidate at any company has failed before
anyone reads it.

**`sequence_create_and_run` proposes before it acts.** Draft the sequence steps first, exactly as
`sequence_draft` would, and only then does the gate cover creating and enrolling it. Never activate
outside this order and never enrol without the gate having already said go.

**`send_via_email_cc` keeps the operator in copy, always.** This supersedes the spec's deferred
`send_as_operator`: the practice never sends *as* the operator with no trace, it sends *with* the
operator on the thread.

## The floors this tier sits on

The five outreach steps in `../../recruiting-support/SKILL.md` are **floors on the act, not on the
tool**, and this skill adds tiers above them and never a floor of its own. In order, and none is
optional: draft first · inactive on creation · confirm before enrolling or activating · cost stated
before and measured after · **warmth stated, never inferred**.

## The reveal — its floor, opened by #130

`person.reveal_contact` is declared, gated, and capped as of the owner's ruling of 2026-09-09 (#130).
None of this makes it a default: a reveal is the operator's own act, every time.

- **Estimated cost stated before**, from the transform's own `cost` tag — `person.reveal_contact`'s
  cost is the connector's own metering at call time and this declaration states no fixed number, so the
  estimate is the connector's own honest range, never an invented integer.
- **The consumer's gate says go.** A reveal is never implied by the card being good.
- **The session's cap is `practice.json`'s `reveal.per_session_cap`.** Count `reveal:` rows written
  this session; at the cap, refuse by name — "the session's reveal cap (`practice.json`'s
  `reveal.per_session_cap`) is reached" — and say how many were revealed, never a silent stop.
- **No email and no phone appears in a card before that row exists.** That is the order: the row,
  then the value. Not the value, then the paperwork.
- The row's note carries both numbers. `card-shape.md` holds its exact shape.
