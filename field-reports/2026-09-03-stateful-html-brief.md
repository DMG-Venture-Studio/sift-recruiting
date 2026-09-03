## Lane 23 — stateful-HTML board confirmation   [judgment → chair model]  [review: lite]

The owner's question: does a STATEFUL HTML board actually work — capture an operator's float/pass
actions, persist them, and sync back through the record write path — and does a CONSUMING AGENT
understand it can leverage this, and how? This is a confirmation with evidence, not a feature.
Read: the artifact-capabilities skill (load it), sift-recruiting/skills/... board skill + board.py
(what data it emits), the round-5 board ruling (generator emits data, a skill draws the page).
Deliverable in sift-recruiting: a working minimal stateful-HTML board over the 3-role/1-candidate
corpus that (a) renders the board's data, (b) captures a float/pass as page state that survives
reload, (c) shows the sync path back through record.py (the page never writes the ledger directly),
and (d) a short how-to for a consuming agent: what capability makes it stateful, how the agent
publishes/reads it, how sync closes the loop. Answer the question yes or no with the demo as proof;
if a capability is missing, say exactly which and what it would take. Does NOT count: a static HTML
mockup with no persistence; a page that writes judgments.jsonl directly (record is the funnel);
claiming it works without a reload-survives demonstration.
