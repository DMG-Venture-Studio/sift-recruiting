# Can a Fly machine hold an authorized Apollo session headlessly?

Field report, 2026-09-07. Research for #34, the one validation the owner asked for before #31's
ruling is treated as final. Everything below was run today; every URL was read today.

**The answer has two halves, and an earlier draft of this report got the second one wrong.**

**Half one — the vendor's hosted MCP cannot be held headlessly, and the refusal is Apollo's, not
Fly's.** Apollo's authorization server advertises `client_credentials` — the one grant a machine
could use unattended — but does not honour it: a client registered against Apollo's own
registration endpoint comes back with `client_credentials` **silently stripped from its grants**,
and using the grant anyway returns `unauthorized_client`. Measured twice, once from this
workstation and once from a Fly machine in `iad` holding the credential in a Fly secret. Every
remaining path runs through `authorization_code`, whose authorization endpoint 302s to a JavaScript
single-page-app route (`https://app.apollo.io/#/oauth/authorize?...`) behind a loopback
`redirect_uri`. A headless machine can neither render that page nor receive that redirect.

**Half two — that is a fact about `mcp.apollo.io/mcp`, not about reaching Apollo.** Apollo's REST
API at `api.apollo.io` authenticates with a **static, long-lived `x-api-key`**, and Apollo's own
documentation directs headless agents to it. All four capability surfaces this repository declares
exist there. So a Fly machine *can* reach Apollo unattended — through a surface this repository did
not declare and this lane did not initially think to test.

**Recommendation: #31's ruling should stand, but it must be re-decided on its real grounds.** The
ruling was made on the premise that no headless path exists. That premise is false. The ruling is
still defensible — arguably more so — but for a different and better reason: the headless path
requires putting a **static, long-lived, frequently master-scoped** Apollo credential on the machine
that holds the résumés, which is a materially worse security posture than the current per-user OAuth
model, and it would break the egress promise `deploy.md` and `fly.toml` both make. That is a
decision the owner is *choosing*, not a constraint the vendor imposes — and it should be recorded
as a choice. See [Recommendation](#recommendation) for what changes on which tickets.

**One leg is still unmeasured.** The REST path is documented, not yet proven here: no Apollo API key
was available to this lane. Until it is run, half two rests on Apollo's docs plus one secondary
source, and this report says so rather than pretending otherwise.

---

## What was actually asked, and the correction to the question

The ticket names `deploy.md`'s route 1 (`fly mcp launch`) and Fly's MCP tooling as the thread to
pull. **That thread does not reach the question**, and this is the first finding rather than a
quibble: Fly's MCP tooling authenticates the *inbound* caller reaching a Fly-hosted MCP server. It
has no notion of an *outbound* session to a third party. Route 1 could have worked perfectly and
still told us nothing about Apollo.

So the question was re-pointed at the surface that actually decides it — Apollo's authorization
server — and Fly was used for what it can genuinely be tested for: whether a machine holding a
credential in a Fly secret can complete the exchange. It cannot, and it fails at Apollo's end.

---

## Part 1 — the docs

### Fly's MCP tooling: inbound auth only

`flyctl v0.4.78` (`Commit: e5cda843417df2664878e13888b08b77d9a9bc20`), the same version `deploy.md`
was prepared against. Read from the binary, not from memory:

    $ flyctl mcp launch --help
          --bearer-token                Use bearer token for authentication (default true)
          --password string             Password to authenticate with
          --user string                 User to authenticate with
          --secret stringArray          Set of secrets in the form of NAME=VALUE pairs.
          --file-secret stringArray     Set of secrets in the form of /path/inside/machine=SECRET

    $ flyctl mcp wrap --help
    [experimental] Wrap an MCP stdio program. ... If user is specified, HTTP authentication
    will be required.
          --bearer-token string   Bearer token to authenticate with. Defaults to the value of
                                  the FLY_MCP_BEARER_TOKEN environment variable.

Every credential flag is a gate on the way *in*. `--secret` and `--file-secret` are plain
`NAME=VALUE` storage — no OAuth client, no token endpoint, no refresh loop. Fly's own
documentation is explicit about the scope:

- **<https://fly.io/docs/mcp/access-control/http-authorization/>** (read 2026-09-07) offers Basic
  and Bearer for stdio transports, and says of the alternative: *"OAuth is substantial overkill
  for this purpose."* It notes HTTP Streaming specifies OAuth 2.1 but that *"As of Spring 2025,
  this is not yet widely implemented."* Nothing about holding or refreshing an upstream session.
- **<https://fly.io/docs/mcp/launch/>** (read 2026-09-07): *"`fly mcp launch` command will create a
  new Fly machine, install the MCP server, and configure the MCP client to connect to it"*, and
  *"By default, bearer token authentication will be set up on both the server and client."* No
  mention of OAuth or of third-party upstreams.
- **<https://fly.io/docs/blueprints/remote-mcp-servers/>** (read 2026-09-07) is the one page that
  addresses upstream OAuth, and it confirms the absence by describing the work as yours: the shim
  *"securely stores and refreshes tokens as needed"* — a component you build. Its advice for
  third-party OAuth is to reach outside Fly's MCP tooling entirely: *"If you'd like your MCP
  servers to connect to third party OAuth APIs without having to directly handle API tokens,
  consider using ssokenizer (or tokenizer for generic, non-OAuth flows)."*

**Fly ships no mechanism for a machine to obtain or refresh an upstream OAuth session.** It ships
secret storage, which is not the hard part.

### Apollo's docs: browser, and no lifetime stated

**<https://docs.apollo.io/docs/apollo-mcp>** (page stamp `2026-08-21T18:39:12.000Z`, read
2026-09-07): *"Authentication: OAuth 2.0"*, *"API key required: No"*, and the instruction to
*"complete the OAuth flow in your browser to connect your Apollo account."* The listed clients are
all interactive workstation clients — Claude Code, OpenAI Codex, VS Code with GitHub Copilot,
Claude Desktop, Antigravity, "Other MCP-compatible clients". The page states **no token lifetime,
no refresh cadence, and nothing about non-interactive use.** That silence is why this had to be
measured rather than summarised.

(Search results for "Apollo MCP OAuth" are polluted by **Apollo GraphQL's** unrelated
`apollo-mcp-server`, which does implement the MCP auth spec with pluggable IdPs. It is a different
vendor and does not apply. Only `docs.apollo.io` and `mcp.apollo.io` are evidence here.)

### What Apollo's authorization server advertises

    $ curl -sS https://mcp.apollo.io/.well-known/oauth-authorization-server
    issuer:                    "https://mcp.apollo.io"
    authorization_endpoint:    "https://mcp.apollo.io/mcp/oauth_metadata/redirect_to_authorize"
    token_endpoint:            "https://mcp.apollo.io/api/v1/oauth/token"
    revocation_endpoint:       "https://mcp.apollo.io/api/v1/oauth/revoke"
    registration_endpoint:     "https://mcp.apollo.io/api/v1/oauth/applications/register_oauth_client"
    grant_types_supported:     ["authorization_code", "refresh_token", "client_credentials"]
    token_endpoint_auth_methods_supported: ["client_secret_basic", "client_secret_post", "none"]
    code_challenge_methods_supported:      ["S256"]
    response_types_supported:  ["code"]
    scopes_supported:          [70 scopes, including mixed_people_api_search]

This is the reason the research was worth running rather than reasoning about. Three things here
contradict the assumption in #31 that "no key-shaped credential exists":

1. **`client_credentials` is advertised** — a grant with no user and no browser at all.
2. **`refresh_token` is advertised** — so a stored session could in principle be rotated.
3. **A registration endpoint is open** — RFC 7591 dynamic client registration, which mints exactly
   the key-shaped `client_id` / `client_secret` pair a Fly secret was made to hold.

There is **no `urn:ietf:params:oauth:grant-type:device_code`**, so the usual headless escape hatch —
device-code flow, where a machine polls while a human approves elsewhere — is not on offer.

Advertised is not implemented. That gap is the whole measurement.

---

## Part 2 — the measurement

### Step 1: does the token endpoint even route `client_credentials`?

Unauthenticated, from this workstation, creating nothing:

    $ curl -i -X POST https://mcp.apollo.io/api/v1/oauth/token \
        -H 'Content-Type: application/x-www-form-urlencoded' \
        -d 'grant_type=client_credentials'

    HTTP/2 401
    www-authenticate: Bearer realm="Doorkeeper", error="invalid_client",
      error_description="Client authentication failed due to unknown client, no client
      authentication included, or unsupported authentication method."
    {"error":"invalid_client", ...}

`invalid_client`, not `unsupported_grant_type` — the request got *past* grant dispatch and failed
at client authentication. At this point the headless path looked live. `realm="Doorkeeper"` names
the provider: Apollo runs the Ruby Doorkeeper gem, whose advertised metadata reflects its
configured `grant_flows`.

### Step 2: register a client (RFC 7591)

One POST. Zero credits. Nothing revealed.

    $ curl -X POST https://mcp.apollo.io/api/v1/oauth/applications/register_oauth_client \
        -H 'Content-Type: application/json' \
        -d '{"client_name":"sift-recruiting headless probe (lane 34)",
             "redirect_uris":["http://127.0.0.1:8976/callback"],
             "grant_types":["client_credentials","authorization_code","refresh_token"],
             "response_types":["code"],
             "token_endpoint_auth_method":"client_secret_post",
             "scope":"read_user_profile mixed_people_api_search"}'

    HTTP 201
    client_id:                 "WlJI2u-NJFwUwzI3Hv4gLuHxOCdjmpkMfb8U9crr0mI"
    client_secret:             <43 chars, not recorded here>
    client_secret_expires_at:  0                      # the secret itself never expires
    token_endpoint_auth_method:"client_secret_post"
    grant_types:               ["authorization_code", "refresh_token"]     # <-- note
    scope:                     "read_user_profile app_scopes mixed_people_api_search"

**`client_credentials` was requested and is absent from the response.** Apollo accepted the
registration and silently narrowed the grants. That is the first half of the answer, delivered by
the server without being asked a question.

The response carried no `registration_access_token` and no `registration_client_uri`, so Apollo
offers no RFC 7592 client management — a registered client cannot be deleted through the advertised
surface. See *What was left behind*.

### Step 3: use the grant anyway

Both client authentication methods Apollo advertises:

    $ curl -X POST .../oauth/token -d grant_type=client_credentials \
        -d client_id=$CID -d client_secret=$CSEC            # client_secret_post
    HTTP 401
    {"error":"unauthorized_client","error_description":"The client is not authorized to
     perform this request using this method."}

    $ curl -X POST .../oauth/token -u "$CID:$CSEC" -d grant_type=client_credentials
    HTTP 401
    {"error":"unauthorized_client", ...}

`unauthorized_client`, not `invalid_client`. **The client authenticated successfully and was then
refused the grant.** The distinction matters: this is not a malformed request or a bad secret. It
is Apollo declining, per-client, the only grant that needs no human.

### Step 4: where does the remaining grant send a headless client?

`authorization_code` is all that is left. A well-formed PKCE (`S256`) authorization request:

    $ curl -i -G https://mcp.apollo.io/mcp/oauth_metadata/redirect_to_authorize \
        --data-urlencode response_type=code --data-urlencode client_id=$CID \
        --data-urlencode 'redirect_uri=http://127.0.0.1:8976/callback' \
        --data-urlencode scope=mixed_people_api_search \
        --data-urlencode code_challenge=E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM \
        --data-urlencode code_challenge_method=S256

    HTTP/2 302
    location: https://app.apollo.io/#/oauth/authorize?client_id=...&code_challenge=...
              &redirect_uri=http%3A%2F%2F127.0.0.1%3A8976%2Fcallback&response_type=code
              &scope=mixed_people_api_search&state=lane34&utm_medium=mcp_client&utm_source=mcp

Note the `#`. Consent is not a server-rendered form a headless client could POST — it is a
**client-side route behind a URL fragment**, in Apollo's single-page app. A fragment is never sent
to the server; only a browser executing Apollo's JavaScript, with a logged-in `app.apollo.io`
session, can resolve that page. And the `redirect_uri` is loopback, which a Fly machine has no way
to be handed by a browser on someone's desk.

This is what `mcp/server.py:1216-1230` already reports at runtime — the mount "stalled waiting on
an interactive authorization this process will not perform." This report is that line's evidence.

### Step 5: the same thing, from a Fly machine, with the credential in a Fly secret

The ticket asked for the experiment on Fly, so it was run on Fly. A **throwaway app**, never the
practice's own — `sift-recruiting` promises in both `deploy.md` and `fly.toml` that "Apollo is not
on that list at all", and reaching Apollo from that machine would break the egress statement the
owner asked to have said out loud.

    $ fly apps create sift-apollo-probe --org personal
    New app created: sift-apollo-probe

    $ fly secrets set APOLLO_CLIENT_ID=... APOLLO_CLIENT_SECRET=... -a sift-apollo-probe --stage
    Secrets have been staged, but not set on VMs.

    $ fly secrets list -a sift-apollo-probe
     NAME                   │ DIGEST           │ STATUS
     * APOLLO_CLIENT_ID     │ 1f78406fd0d6c134 │ Staged
     * APOLLO_CLIENT_SECRET │ ddc154de5057cb16 │ Staged

    $ fly machine run alpine:3.20 -a sift-apollo-probe -r iad \
        --vm-size shared-cpu-1x --vm-memory 256 --restart no -n apollo-probe \
        -- /bin/sh -c 'apk add --no-cache curl >/dev/null 2>&1; sleep 900'
    Machine ID: 814399f90644e8   State: started   region iad

The machine really does hold the credential — Fly's secret injection is not the weak link:

    $ fly ssh console -a sift-apollo-probe -C "/bin/sh -c '...'"
    host=814399f90644e8 region=iad
    id_len=43 secret_len=43
    curl 8.14.1 (x86_64-alpine-linux-musl) libcurl/8.14.1 OpenSSL/3.3.7 ...

Then the three probes, run **on the machine**, at `2026-09-07T17:31:40Z`:

    ### P1  unauthenticated tools/call mixed_people_api_search  (the free people-search)
    HTTP 401
    {"error":"Unauthorized: Missing or invalid Authorization header for one of [tools/call]"}

    ### P2  client_credentials from the Fly-secret-held credential, on this machine
    HTTP 401
    {"error":"unauthorized_client","error_description":"The client is not authorized to
     perform this request using this method."}

    ### P3  the only remaining grant: authorization_code -- where does it send a headless client?
    HTTP/2 302
    location: https://app.apollo.io/#/oauth/authorize?client_id=...&redirect_uri=http%3A%2F%2F
              127.0.0.1%3A8976%2Fcallback&...&utm_medium=mcp_client&utm_source=mcp

**P2 is the ticket's experiment, and it is negative.** What Apollo issues to a headlessly-registered
client *was* stored in a Fly secret, *was* held by a Fly machine, and Apollo *still* refused to mint
a token. The machine never got far enough to call `people_search` at all.

An unauthenticated `initialize` against `https://mcp.apollo.io/mcp` returns the same `401` with
`www-authenticate: Bearer realm="Apollo.io", resource_metadata=".../oauth-protected-resource"` —
the MCP auth challenge, pointing back at the same authorization server that just refused.

---

## Part 3 — the contrast: the ruled path works

The single free people-search the ticket authorised, run through the operator's own client (the
claude.ai Apollo connector) — the path #31 ruled — with the balance either side:

    before:  lead_credit  limit 3170  consumed 136  left_over 3034
    search:  currently_using_any_of_technology_uids=["laravel"],
             organization_num_employees_ranges=["11,50"],
             person_seniorities=["director"], per_page=3
    result:  total_entries 30249; 3 people returned; last names masked ("Ka***a", "La***n",
             "Ch***y"); no email address, no phone number in any row
    after:   lead_credit  limit 3170  consumed 136  left_over 3034

Unchanged. Nothing revealed, nothing enrolled, nothing sent. The declared free surface behaves
exactly as `connectors/apollo.connector.json` says it does — from a session that holds the OAuth
grant, which is the only kind of session that has one.

---

## Part 4 — the surface this lane did not test, and the assumption that hid it

Everything above tests `https://mcp.apollo.io/mcp`, because that is what
`connectors/apollo.connector.json` declares. The reason it was the only thing tested is an
assumption inherited from that file, at line 5:

> "Apollo's MCP is OAuth-only (…the vendored plugin README confirms there is no API-key header).
> **There is therefore no key to bake:** the host that mounts this holds the authorized session."

The first clause is correct and this report's measurements confirm it. **The "therefore" is the
error** — it treats the hosted MCP as the only way to reach Apollo. `mcp/server.py:1223` carries the
same phrasing ("OAuth-only (no API key)"), and an earlier draft of this report propagated it into a
whole-question conclusion. Apollo has two surfaces, and they authenticate differently:

| | hosted MCP — `mcp.apollo.io/mcp` | REST API — `api.apollo.io` |
|---|---|---|
| auth | OAuth 2.0 only, per user, browser consent | static `x-api-key` header |
| headless | **no** (measured, Part 2) | **yes** (documented, unmeasured here) |
| OAuth | the only option | partners only |
| scope | the authorizing user's own permissions | the key's, often master-scoped |
| declares | what this repo proxies | what this repo does not |

Apollo's own authentication reference (<https://docs.apollo.io/reference/authentication>, read
2026-09-07) is unambiguous on the REST side: *"Pass the key in the `x-api-key` header of every
request."* A secondary source that compares the two surfaces directly — Scalekit, "Apollo MCP vs
Apollo API", published 2026-07-21 (<https://www.scalekit.com/blog/apollo-mcp-vs-api>) —
independently states both halves of this report's answer:

- *"MCP auth is OAuth 2.0 only, per user, browser-based, at https://mcp.apollo.io/mcp. **It cannot
  run headless.**"* — which corroborates Part 2 from outside this lane's own measurements.
- *"**Use the Apollo API when: Your agent runs headless:** nightly enrichment jobs, scheduled
  sequence enrollment, pipeline scoring, deal syncs."* — with *"Apollo users pass a static key in
  the `x-api-key` header"*, and OAuth on the API *"restricted to Apollo partners"*.

Its endpoint-coverage table puts **people/company search, enrichment, contacts, sequences, tasks,
analytics and lists on both surfaces**, with deals, dialer records, conversation intelligence,
notes, custom fields, bulk CRUD and webhooks on the REST API only. So all four capability surfaces
this repository declares — `record-source`, `record-enrichment`, `counterparty-source`,
`outreach-channel` — are reachable through a credential a Fly machine can hold. Repointing is
feasible, not hypothetical.

Treat Scalekit as secondary: it is a vendor blog, not Apollo's documentation. It agrees with
Apollo's own reference and with this lane's measurements on every point where they overlap, which is
why it is cited; it is not the basis for any claim on its own.

**What is still owed:** the live run. Three commands against a real Apollo API key —
`auth/health` to prove the key is live; `Authorization: Bearer <key>` against
`mcp.apollo.io/mcp` to settle whether the *hosted* endpoint accepts a key (the docs say no, and if
they are wrong the connector needs only a credential rather than repointing); and a free
`mixed_people/search` over REST at zero credits. Then the same from a Fly machine with the key in a
Fly secret — the experiment #34 actually asked for, on the credential that might work. No key was
available to this lane.

## What this establishes, and what it does not

**Established:**

- Fly's MCP tooling (`launch`, `wrap`, `proxy`) authenticates inbound callers and holds no upstream
  session. Route 1 in `deploy.md` is orthogonal to this question and cannot answer it either way.
- Apollo advertises `client_credentials` but does not grant it to a dynamically-registered client:
  stripped at registration, `unauthorized_client` on use, confirmed from two hosts.
- Apollo offers no device-code flow.
- Apollo's consent step is a fragment-routed SPA page behind a loopback redirect — unreachable to a
  headless client by construction, not by policy.
- A Fly machine can hold Apollo-issued credentials in a Fly secret perfectly well. That was never
  the obstacle.
- **Apollo's REST API is a headless path to the same capabilities**, on a static `x-api-key`, and
  Apollo's documentation points headless agents at it. Established from documentation, not from a
  live call — see below.
- **`connectors/apollo.connector.json:5` states a false consequence.** "OAuth-only… **therefore** no
  key to bake" is wrong: there is a key, on a surface that file does not declare. The same phrasing
  is at `mcp/server.py:1223`. Both are #16's files; flagged here, not edited by this lane.

**Not established, and honestly out of reach here:**

- **The REST path, live.** No Apollo API key was available to this lane, so half two of the answer
  rests on Apollo's own reference plus one secondary source. The three commands that would settle it
  are in Part 4, and the Fly leg after them. **This is the largest open item and it should be run
  before the ruling is re-recorded** — the ticket asked for evidence, and on this half there is
  documentation instead.
- **Whether `mcp.apollo.io/mcp` accepts an API key as a bearer.** Apollo's docs and the secondary
  source both say no. Untested here, and it matters: if they are wrong, the connector keeps its
  current `url` and needs only a credential, rather than repointing at REST.

- **How long an authorized session lasts.** AC-1 asks for this, and it cannot be answered without
  completing the browser `authorization_code` flow and holding a real token — which the owner
  declined for this lane, so that the live Apollo session never passed through it. The question is
  also moot in the direction that matters: a machine cannot obtain a first token, so there is no
  stored session whose lifetime could be measured. `refresh_token` *is* a registered grant, so if a
  token were ever obtained interactively and copied to a machine, rotation would plausibly work
  until the refresh token is revoked or expires — **plausibly, untested, and it would still require
  a human at a browser to bootstrap and again after every revocation.** Do not build on that
  sentence without measuring it.
- Whether Apollo grants `client_credentials` to a **manually created** application in the Apollo UI
  (as opposed to a dynamically registered one). Not tested — creating one is an owner action in
  Apollo's console, not a lane's. If someone wants to reopen this, that is the one remaining stone,
  and it is a small one: the SPA consent screen and the absence of a device-code flow would still
  govern every other grant.

---

## Recommendation

**Keep #31's outcome; replace its reason.** The ruling of 2026-09-07 — Apollo calls run from the
operator's session, the served declaration is how a skill knows the surface, no token on the machine
— should stand. But it was ruled on the premise that a headless path does not exist, and that
premise is false. Re-record it as a choice, on the grounds that actually hold:

- **The credential is the problem, not the plumbing.** A headless path costs a static, long-lived,
  frequently master-scoped Apollo key living on the machine that holds the résumés. Apollo's REST
  reference notes many endpoints require a master key "that grants access to every endpoint" —
  so the blast radius of that key is the whole account, not the four declared surfaces. The current
  per-user OAuth model is scoped to what the authorizing user can do. That is a real security
  argument and it survives the correction; "it is impossible" does not.
- **It would break a promise already made in writing.** `deploy.md` and `fly.toml` both say "Apollo
  is not on that list at all". Adding it is a deliberate amendment to the egress statement the owner
  asked to have said out loud, not a config change.

Consequences, restated:

- **#31's AC-2 now fires, conditionally.** It reads "WHEN the headless path is chosen, THEN the
  token's storage and rotation SHALL be its own ticket." The path exists, so if it is ever chosen,
  that ticket is owed — and a static `x-api-key` is a friendlier thing to store and rotate than an
  OAuth refresh token: no exchange loop, rotation is mint-new-then-revoke-old in Apollo's console,
  and it is the shape a secrets manager syncs natively (Doppler's Fly.io sync, for instance, pushes
  name/value pairs into a Fly app's secrets continuously — though Doppler's own rotation covers a
  fixed provider list that does not include Apollo, so rotation would stay manual).
- **#25's opt-in is a live option again, not a foreclosed one.** It should be recorded as declined
  for the reasons above rather than as impossible.
- **`deploy.md` says so** — the sentence alongside this report, satisfying #34's AC-2, states the
  narrow truth (the hosted MCP cannot be held headlessly) and names the choice being made about the
  REST surface.
- **`connectors/apollo.connector.json:5` and `mcp/server.py:1223` need correcting** — both assert
  there is no key. There is; it is on another surface. A one-line fix on #16's files, for whoever
  owns them.
- `mcp/server.py`'s `$SIFT_RECRUITING_APOLLO` gate and its named refusal remain correct behaviour
  and should stay; only the *reason* in the refusal text is overstated.

---

## Disclosure — what this lane did, and what it touched

Per `skills/deployment-audit/SKILL.md`'s contamination rule.

**Against the production app `sift-recruiting`:** read-only only — `fly status`, `fly machine list`,
`fly secrets list` (names and digests; no value was read). Nothing was started, deployed, or
written by any command in this lane. **One thing to subtract from the log anyway:** this lane's
session has a `sift-recruiting-live` MCP connector configured whose bearer token is stale — it
failed at session start with `401 {"error":"a bearer token is required"}` — and its connection
attempts reach `/mcp` and wake the machine. The machine's `LAST UPDATED` moved from
`2026-09-07T17:24:41Z` to `2026-09-07T17:31:17Z` during this lane without any command of mine
touching it. Attribute those wakes to this session, not to a caller. (The stale token is a real
finding but not this ticket's; it is recorded in the PR body, not filed.)

**Against Fly:** one throwaway app `sift-apollo-probe` created, two staged secrets, one
`shared-cpu-1x`/256MB machine in `iad` alive for roughly four minutes, then
`fly apps destroy sift-apollo-probe --yes` → `Destroyed app sift-apollo-probe`. `fly apps list`
confirms only `sift-recruiting` and the unrelated `tarmac-crawl` remain. Cost: a few machine-minutes
at 256MB.

**Against Apollo:** one dynamic client registration, three token requests (all refused), two
authorization-endpoint GETs (both 302s, never followed into a browser), one unauthenticated
`initialize`, one unauthenticated `tools/call`, and — through the operator's own authorized session
— one credit-usage read, one free people-search, one credit-usage read. **Zero credits spent**
(3034 before, 3034 after). No email address or phone number was requested or returned; no contact
was enriched, revealed, created, or enrolled; nothing was sent.

## What was left behind

One OAuth client on the owner's Apollo account: `client_name` "sift-recruiting headless probe
(lane 34)", `client_id` `WlJI2u-NJFwUwzI3Hv4gLuHxOCdjmpkMfb8U9crr0mI`. **It cannot be deleted
through Apollo's advertised surface** — the registration response carried no
`registration_client_uri` and no `registration_access_token`, so RFC 7592 client management is not
on offer, and the `revocation_endpoint` revokes tokens rather than clients. No user ever authorized
it and no token was ever issued to it, so it can reach nothing; its `client_secret` was held only in
this lane's scratch directory and in the Fly secrets destroyed with the probe app. Remove it from
Apollo's console if a surface for that exists. Worth knowing generally: **Apollo's dynamic client
registration is open and its clients appear to be un-deletable**, so probes of this kind accumulate.
