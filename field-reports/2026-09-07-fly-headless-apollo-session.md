# Can a Fly machine hold an authorized Apollo session headlessly?

Field report, 2026-09-07, **completed 2026-09-08**. Research for #34, the one validation the owner
asked for before #31's ruling is treated as final.

> **Read Part 5 first if you only read one thing.** On 2026-09-08 the owner supplied a scoped Apollo
> API key through a Doppler → Fly sync, and the last open leg was run. **The deployed production
> machine called Apollo headlessly and got `200` at zero credits.** A headless path does not merely
> exist in documentation — it is now the deployed state of `sift-recruiting`. Everything in Parts
> 1–4 stands as measured; the recommendation at the end has been rewritten around the new fact.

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

**Half two is no longer documentation — it is measured, and it is deployed.** On 2026-09-08 a scoped
Apollo API key reached `api.apollo.io/api/v1/mixed_people/api_search` with `200` and 30,261 matches
at zero credits, first from this workstation under `doppler run` and then **from production machine
`83e220f77d6668` itself**. The hosted MCP rejected the same key with `401 invalid_token`, which
closes half one on its decisive test. Full commands and outputs in Part 5.

**Recommendation: #31's ruling has been overtaken by events and needs re-issuing, not re-arguing.**
It said "no token on the machine." A token is now on the machine, deployed and used, by the owner's
explicit decision taken with the consequences in front of him. The live questions are no longer
"is it possible" but the ones AC-2 of #31 always pointed at: storage, rotation, attribution, and
which surface the connector declares. See [Recommendation](#recommendation).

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

## Part 5 — the leg that was owed, run 2026-09-08

Part 4 closed by naming what was still owed: the REST path, live. The owner supplied it — a **scoped**
Apollo API key (Apollo's default; not a master key), delivered through a **Doppler → Fly sync** onto
the `sift-recruiting` app rather than pasted into a transcript. The key's value never entered this
lane's output at any point; every command below either ran under `doppler run` or read the key from
the machine's own injected environment.

### The owner's three commands, run on his workstation

1. `GET api.apollo.io/api/v1/auth/health` with `x-api-key` → **`200`**, `{"healthy":true,"is_logged_in":true}`.
   The key is live.
2. `POST mcp.apollo.io/mcp` with `Authorization: Bearer <api-key>` → **`401`**,
   `www-authenticate: Bearer realm="Apollo.io", error="invalid_token"`, body
   `{"error":"Unauthorized: Invalid or expired access token for one of [initialize]"}`.
   **This is the decisive test for half one.** The hosted MCP does not accept an API key. It is
   OAuth or nothing, exactly as Part 2 measured and Apollo's docs say. The connector cannot stay
   pointed at `mcp.apollo.io/mcp` and merely gain a credential.
3. `POST api.apollo.io/api/v1/mixed_people/search` → **deprecated**, `SEARCH.ROUTING.LEGACY_PEOPLE_SEARCH_DEPRECATED`.
   That was an error in this lane's instructions: the live endpoint is `mixed_people/api_search`,
   which is what the connector's own transform key (`apollo_mixed_people_api_search`) already names.

### The corrected call, from this workstation, under `doppler run`

`doppler run --project sift-dev --config dev -- ./rest-probe.sh`, which reads `$APOLLO_API_KEY` from
the injected environment and never prints it:

    ### key injected: 22 chars, value not shown
    ### R1  POST /api/v1/mixed_people/api_search   (0 credits)
    HTTP 200
    total_entries: 30261
    returned: 3
      - Manu | Ka***a | Hire Rightt - Executive Search & HR Advisory | Global Director -Sales/Talent
      - Jon | La***n | Italent Middle East | Director
      - Rehnuma | Ch***y | Fifth Alliance Global Trading Ltd. | Managing Director Business Development
    LEAKED contact fields: none

Identical to what the operator's OAuth session returned in Part 3 — same people, same masking, no
email, no phone. Apollo's reference confirms the shape: `POST /api/v1/mixed_people/api_search`,
**0 credits**, *"This endpoint doesn't return email addresses or phone numbers."*

### And then from the deployed machine itself

The owner chose the real app over a throwaway, having been shown that it restarts production and
contradicts the egress statement. Recorded because that was a deliberate call, not a default.

    $ fly secrets deploy -a sift-recruiting          # 6 staged secrets; rolling restart
    ✔ Machine 83e220f77d6668 [app] update succeeded

    $ fly secrets list -a sift-recruiting
     SIFT_RECRUITING_MCP_TOKEN │ fa6da488b21c9be1 │ Deployed
     APOLLO_API_KEY            │ 54ec3eaa43ec1230 │ Deployed
     FLY_API_TOKEN             │ 4be481968ab42a1f │ Deployed
     DOPPLER_PROJECT/CONFIG/ENVIRONMENT                │ Deployed

Then, on the machine, reading the key from its own environment:

    ### machine=83e220f77d6668 region=iad utc=2026-09-08T14:40:41Z
    ### APOLLO_API_KEY present: True (22 chars, value not shown)
    ### HTTP 200
    total_entries: 30261
      - Manu | Ka***a | Hire Rightt - Executive Search & HR Advisory
      - Jon | La***n | Italent Middle East
      - Rehnuma | Ch***y | Fifth Alliance Global Trading Ltd.
    LEAKED contact fields: none

**That is AC-1, answered on the exact machine the ticket named.** The deployed practice — the machine
holding the résumés — reached an Apollo surface headlessly, with no human, no browser, and no OAuth.

### Credits, and production health

    before:  lead_credit  consumed 135  left_over 3035
    after:   lead_credit  consumed 135  left_over 3035

Zero, across both REST searches. And the restart broke nothing — checked from outside afterwards:

    a. no token  → HTTP 401  {"error": "a bearer token is required"}
    b. with token→ HTTP 200  initialize handshake returns

### What Part 5 changes

- **"For how long does a stored session last" is answered, and the answer is different in kind.**
  There is no session to expire. A static `x-api-key` has no `expires_in`; it lives until someone
  deletes or regenerates it in Apollo's console. The OAuth-lifetime question that Parts 1–4 could not
  measure turns out to be the wrong question for the path that actually works.
- **The security argument this report made against the headless path is weaker than stated.** Part 4
  and an earlier `deploy.md` sentence called such keys "often master-scoped… blast radius is the
  whole Apollo account." That was inference and it was wrong. Apollo keys are **scoped by default** —
  its own guidance is *"Use a scoped key limited to the endpoints your integration calls, and create
  a master key only when an endpoint requires one"* — and the key used here is scoped. The real
  residual cost is narrower: the key is static, long-lived, and **account-level rather than
  per-user**, so no Apollo call from this deployment can be attributed to a person. That is the same
  blind spot `skills/deployment-audit/SKILL.md` documents for `/mcp` callers, now extended to the
  vendor.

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

**#31's ruling is overtaken. Re-issue it against the deployed state.** The ruling of 2026-09-07 said
Apollo calls run from the operator's session and no token sits on the machine. As of 2026-09-08 that
is not what is deployed: `APOLLO_API_KEY` is Deployed on `sift-recruiting`, and the machine has used
it. The owner made that call knowing it restarts production and contradicts the egress statement —
it is a decision, not a drift — but the ticket record should say so rather than leaving a
superseded ruling as the standing answer.

What is now owed, in order:

1. **#31's AC-2 fires — the storage-and-rotation ticket is due.** Its own words: "WHEN the headless
   path is chosen, THEN the token's storage and rotation SHALL be its own ticket **before any lane
   mounts it**." The path is chosen and the key is deployed, so this ticket is now overdue rather
   than conditional. Its content is smaller than the OAuth version would have been: a static key has
   no exchange loop. Doppler already holds it and the Fly sync already delivers it, so the ticket is
   really about **rotation cadence and revocation** — Apollo's console does mint-new-then-delete-old,
   and Doppler's own Rotated Secrets does not cover Apollo, so rotation is a manual runbook step.
2. **`connectors/apollo.connector.json` must repoint or split.** This is the sharpest structural
   consequence and it is not optional: the declaration proxies `https://mcp.apollo.io/mcp`, and that
   endpoint **rejects the API key** (`401 invalid_token`, measured). So the deployed key cannot serve
   the declared connector as written. Either the connector repoints at Apollo's REST API — which
   means the four transforms stop being `mcp_proxy` tool renames and become OpenAPI operations, a
   real change to how `compose_connectors` reads it — or the repository declares a second,
   REST-backed connector and the hosted-MCP one stays for the operator's session. That is a design
   fork for #16's file and deserves its own ticket and a nod.
3. **`$SIFT_RECRUITING_APOLLO` no longer means what its refusal text says.** The gate governs one
   connector; it does not govern the machine's reach, which is now open by credential with no
   variable gating it. `mcp/server.py:1223`'s "OAuth-only (no API key)" is wrong twice over — it is
   OAuth-only *for that endpoint*, and there is an API key, on the machine.
4. **#25 gains the opt-in it was denied.** The declarations should describe a surface that can be
   fulfilled headlessly, because it now is.
5. **Attribution is the residual risk, not blast radius.** The key is scoped (Apollo's default) so
   the account is not wide open. But it is account-level rather than per-user, so no Apollo call from
   this deployment can be attributed to a person — `skills/deployment-audit/SKILL.md`'s "this
   deployment cannot tell you who called it" now extends to the vendor. If Apollo spend or reveals
   ever run from here, that gap is the thing to close first.

`deploy.md` has been corrected in the same change: its egress section now says four hosts rather
than three, states that the machine holds the credential and has used it, and retracts this report's
earlier "often master-scoped" claim. **`fly.toml:15` still says "Apollo is not on it at all" and is
now false** — it is outside this lane's declared footprint, so it is flagged rather than edited, and
it should be fixed in the same breath as the ticket above.

## Disclosure — what this lane did, and what it touched

Per `skills/deployment-audit/SKILL.md`'s contamination rule.

**2026-09-08 — production actions, taken on the owner's explicit instruction.** These are not
read-only and they are in the machine's log:

- `fly secrets deploy -a sift-recruiting` at ~14:40:00Z — a rolling restart of machine
  `83e220f77d6668`, deploying all six staged secrets at once (`APOLLO_API_KEY`, `FLY_API_TOKEN`,
  `SIFT_RECRUITING_MCP_TOKEN` — digest unchanged, not rotated — and the three `DOPPLER_*` values).
- `fly ssh console -a sift-recruiting -C ...` at 14:40:41Z — wrote `/tmp/p.py`, ran it, removed it.
  Nothing on `/data` was read or written.
- Two outside-in `POST /mcp` requests afterwards to confirm the restart broke nothing (401 without
  the token, 200 with).
- The owner was shown, before any of this, that it restarts production and contradicts the egress
  statement, and chose the real machine over a throwaway. Recorded as a decision, not a default.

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
