# syntax=docker/dockerfile:1

# The image for sift-recruiting's MCP server on Fly — route 2 of field-reports/2026-09-01-fly-deploy-plan.md.
#
# A woken machine must answer the first request it is handed, so three things are baked at build
# time and nothing is fetched at run time:
#
#   1. the embedding model, so no model host is ever contacted and cold start stays fast;
#   2. every rendered script's uv environment, because mcp/server.py drives each script as
#      `uv run --script` and an unwarmed one would resolve against PyPI on the first tool call;
#   3. UV_OFFLINE, so any gap in (2) fails loudly instead of quietly reaching for PyPI in prod.
#
# No corpus data is baked. See .dockerignore: the pool, the bench, the ledger and the computed
# embeddings are all excluded from the build context, and /data supplies them at run time as a
# cache `load_corpus` fills — a caller pushes its corpus by value over the same MCP connection
# every other tool uses; nothing here fetches it (#157: the git clone this used to mean is gone).

FROM ghcr.io/astral-sh/uv:0.9.30-python3.11-bookworm-slim

# Which commit this image was built from — nothing else records it: the Fly image reference
# encodes no SHA, and relock.py checks content drift, not deploys. Defaulted to "unknown" so a
# plain `docker build .` (no --build-arg) still builds; `deploy.md`'s deploy command supplies the
# real values. /health reports both, behind the bearer gate like everything else it answers.
ARG GIT_SHA=unknown
ARG GIT_BRANCH=unknown

# What points into the volume, per the deployment plan's topology and the owner's 2026-09-07
# ruling on state ownership: the corpus cache, and the derived caches beside it. There is no
# RECRUITING_JUDGMENTS here any more (#61) — the served surface owns no durable state, so the
# judgments ledger is the practice's own repository file, never read or written from here.
# RECRUITING_CORPUS_CACHE_DIR is where `load_corpus` materializes whatever a caller pushes, keyed
# by its own digest (#157: there is no clone and no RECRUITING_REPO_DIR/POOL_DIR/BENCH_DIR any
# more — nothing on this machine resolves a pool or bench directory of its own). RECRUITING_RANKINGS_DIR
# is where match_roles/match_bench cache the ranking a later make_judgment validates against:
# derived, rebuildable by ranking again, and nothing prunes it yet — a retention window is a
# decision, not a default. RECRUITING_CONTRACT is deliberately NOT set: contract.json is authored
# practice knowledge that ships with the code, the same reason the skills are not on the volume,
# so the server's own default finds it here.
ENV RECRUITING_CORPUS_CACHE_DIR=/data/corpus \
    RECRUITING_RANKINGS_DIR=/data/rankings \
    MCP_TRANSPORT=http \
    MCP_HOST=0.0.0.0 \
    MCP_PORT=8080 \
    FASTEMBED_CACHE_PATH=/opt/fastembed-cache \
    UV_CACHE_DIR=/opt/uv-cache \
    UV_COMPILE_BYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    GIT_SHA=$GIT_SHA \
    GIT_BRANCH=$GIT_BRANCH

# No git, openssh-client or ca-certificates any more (#157): those were installed for
# reload_inputs' `git pull --ff-only` in the working-files clone, and both the clone and the pull
# are gone. This image reaches no host at all now, and an image that still installed a client for
# a deleted feature would be a Dockerfile lying about what the machine can do.

WORKDIR /app
COPY . /app

# (1) Bake the model this repository has declared, read out of embedding.json rather than repeated
# here — a model named twice is a model that will disagree with itself. The download lands in
# FASTEMBED_CACHE_PATH in fastembed's own layout, which every fastembed version reads, so it does
# not matter that this warms it from a throwaway environment.
RUN MODEL="$(python3 -c 'import json;print(json.load(open("embedding.json"))["model"])')" \
    && echo "baking embedding model: $MODEL" \
    && uv run --no-project --with 'fastembed>=0.4,<1' python -c \
       "import sys; from fastembed import TextEmbedding; TextEmbedding(sys.argv[1]).embed(['warm'])" "$MODEL"

# (2) Warm one uv environment per rendered script plus the server's own. `--help` is the cheapest
# argument that still builds the environment, and every one of the nine exits 0 on it.
RUN set -eux; \
    for script in skills/recruiting-support/scripts/*.py; do \
        uv run --script "$script" --help > /dev/null; \
    done

# The server's own environment (fastmcp, starlette), warmed the same way. It has no --help, so
# this asks it for a transport it does not serve: the refusal is the proof the environment built.
RUN MCP_TRANSPORT=warm-the-cache uv run --script mcp/server.py 2>&1 | grep -q 'is not a transport'

# (3) From here on a cache miss is an error, not a silent PyPI fetch. This removes PyPI from the
# machine's runtime egress surface entirely; it restricts nothing else — see deploy.md.
ENV UV_OFFLINE=1

# The volume's mountpoint. Fly mounts over this; it exists so the image also runs without one, in
# which case the corpus cache falls back to a temp directory and nothing served fails to start —
# `pool_stats`' `next` block is what an agent gets on a practice with nothing loaded, whether or
# not the volume is there, since #157 no directory this server resolves depends on it existing.
RUN mkdir -p /data

EXPOSE 8080
CMD ["uv", "run", "--script", "mcp/server.py"]
