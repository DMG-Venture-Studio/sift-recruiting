# You do not need a vector store for this

You have 500 items and expect up to 0.01 queries a second. At that size the whole corpus fits
in memory and a query can be compared against every single item directly — one matrix multiply,
a few milliseconds. An approximate index exists to avoid work you do not have.

## The numbers

| | |
|---|---|
| Corpus size | 500 items |
| Peak query rate | 0.01 queries/second |
| Where this stops being true | about 10,000 items, or over 10 queries/second |

## How to ship it

1. Embed all 500 items once, inside your own application, and hold the vectors in a single
   normalised array — one row per item, plus a parallel list of ids.
2. At query time, embed the query, take the dot product against that array, and read off the
   top k. At 500 rows this is one call into whichever numeric library you already have.
3. Rebuild the array when the corpus changes, or when you change embedding model. At this size
   a full rebuild is cheaper than keeping an index in step.

There is no store to provision, no service to run, and no second system to keep synchronised
with your data.

## What this does not say

- It does not say embeddings are the wrong tool. Everything above is still a vector search — it
  just lives inside your process instead of behind a network call.
- It does not settle which embedding model to use. That is a real question, and it is answered
  by what you are matching, not by where you keep the vectors.
- Past about 10,000 items, above 10 queries a second, or once more than one application needs
  the same index, this conclusion expires. Come back then.

## A service exists, and this verdict still holds — 2026-09-15

There is a deployed MCP endpoint (`.mcp.json`, `fly.toml`, `deploy.md`). Read on its own, that
reads as a contradiction of everything above. It is not one, and the reason is worth stating where
someone meeting the contradiction will find it.

**Nothing above was about where the code runs. It was about whether a vector store is warranted**
— whether this corpus needs a provisioned index, kept in step with the data, as a second system
that can be down. At 18 records it does not, and the served path does not add one: the endpoint
holds no durable state at all (the owner's ruling of 2026-09-07, recorded on #13, and the
manifest it produced at `mcp/state_contract.json`). A corpus arrives by value on each call, under
a per-caller digest; every tool re-reads its inputs and forks a subprocess; the only things that
survive a call are derived caches that rebuild themselves. The array in step 2 above is still the
whole implementation — it is simply built inside a request rather than inside a CLI process.

**Why it exists: a consumer that cannot run the scripts.** The served surface is for a headless
agent that speaks protocol and has no checkout to run `match.py` in. That is a reach problem, not
a scale problem, and the scale conclusion above is untouched by it.

**Two consequences worth knowing before choosing a path.**

- **For the operator's own use at this corpus size, the local plugin path is strictly simpler.**
  Same scripts, same numbers, no token, no deploy, no network. Reach for the endpoint when the
  caller genuinely cannot run the scripts — not by default.
- **The served path moves work to the consumer, and that is the coupling being bought.** Because
  the machine owns nothing, the consumer carries every working file, its own connector reaches,
  and the whole corpus on every session. That is the deliberate trade: the server stays disposable
  and has no retention policy, schema or outage anyone else has to reason about, and the price is
  paid in what each caller must carry.

The expiry conditions above are unchanged: about 10,000 items, or above 10 queries a second, or
once more than one application needs the same index. A second consumer of the *served* surface is
not that — two callers pushing different corpora land at two different digests and cannot collide.
