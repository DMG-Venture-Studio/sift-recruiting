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
