# Step 3 — Acted upon: the tier

**Which tiers are open is already declared** — read it off `bindings.json` and
`connectors/apollo.connector.json`, not off a config file this repository does not have:

| Tier | Default | What happens | How you know it is *reachable* |
|---|---|---|---|
| `draft` | **on** | a reasonable outreach draft about the candidate and *why now*, plus a phone talk track, plus the contacts above | needs no bound tool at all, which is why it is the default |
| `sequence_inactive` | off, opt-in | the approved draft becomes an Apollo sequence, **created inactive**; enrolment stays a separate confirmed act | `vendor_sequence_create` is `enabled: true`, free, and creates inactive |
| `send_as_operator` | off, deferred | a one-off email as the operator | `apollo_emailer_messages_send_now` carries `enabled: false` **with the reason on it** |

**Reachability is not the same as the practice's choice, and only one of the two is on disk.**
`bindings.json` and the connector declaration record what this practice *can* reach; §4.7 put the
tiers' on/off in `config.yaml`'s `so_what.tiers`, which this repository does not have. So **nothing
on disk records that `sequence_inactive` is off** — the Default column above is this skill's own
statement of the owner's §9 ruling, and it is the only place that ruling is written. Until it has a
home, treat `sequence_inactive` and `send_as_operator` as off unless the operator opens one in the
session and says so; **the missing home is reported as a gap**, never invented here.

**`draft` is the bar, in the owner's words: "a reasonable draft about the candidate and why now,
based on the right context."** Right context means the card above it — this company, this trigger,
this person, this reader. A draft that would serve any candidate at any company has failed before
anyone reads it.

**Refuse `send_as_operator` with the reason, never with a shrug.** It is *declared and off*, which
is a different fact from "this practice cannot send": the tier is opt-in and deferred to the
headless inbox/outbox work, and it needs a voice profile on file that does not exist (spec §9,
rulings 2 and 3). Say that. A caller is owed the difference.

**`sequence_inactive` is opt-in and stops where the floors stop.** Create inactive, never activate,
never enrol. Enrolment is `vendor_sequence_add_contacts`, it is irreversible once the first emails
dispatch, and it is confirmed by the operator every single time.

## The floors this tier sits on

The five outreach steps in `../../recruiting-support/SKILL.md` are **floors on the act, not on the
tool**, and this skill adds tiers above them and never a floor of its own. In order, and none is
optional: draft first · inactive on creation · confirm before enrolling or activating · cost stated
before and measured after · **warmth stated, never inferred**.

## The reveal — declared here, performed nowhere

When the tier ruling opens it, a reveal runs under the cost floor and is a ledger row before it is
anything else:

- **Estimated cost stated before**, from the transform's own `cost` tag, and **actual measured
  after** — the meter's reading, not the number you expected.
- **No email and no phone appears in a card before that row exists.** That is the order: the row,
  then the value. Not the value, then the paperwork.
- The row's note carries both numbers. `card-shape.md` holds its exact shape.
