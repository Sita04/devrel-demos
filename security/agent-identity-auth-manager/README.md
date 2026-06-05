# Agent Identity Auth Manager — DevOps Assistant

A read-only **DevOps Assistant** ADK agent that triages work across **GitHub** and
**GitLab** (issues, PRs, pipelines, code search). It acts on behalf of the
signed-in user using the **Agent Identity auth-manager (3LO)** flow, and is
deployed to **Agent Engine** with its own per-agent **Agent Identity**.

## How it works

- `app/agent.py` — the agent definition and instructions.
- `app/tools.py` — GitHub/GitLab MCP toolsets, authenticated via `GcpAuthProviderScheme` (tokens brokered by the Google Cloud auth manager).
- `app/config.py` — project, region, and connector settings (env-driven).
- `deploy.py` — deploys the agent to Agent Engine with Agent Identity and prints the agent's IAM principal.
- `setup.sh` — one command: deploy + create connectors + grant IAM.

## Prerequisites

```bash
# 1. Install dependencies
uv sync                                  # or: pip install -e .

# 2. Authenticate
gcloud auth login
gcloud auth application-default login
gcloud config set project YOUR_PROJECT
gcloud components install alpha          # for agent-identity commands
```

## Run

Set config via env vars (defaults exist in `setup.sh`), then run:

```bash
export GOOGLE_CLOUD_PROJECT=YOUR_PROJECT
export GOOGLE_CLOUD_LOCATION=us-central1
export STAGING_BUCKET=gs://YOUR_BUCKET

./setup.sh
```

This deploys the agent (~5-10 min), creates the GitHub + GitLab connectors, grants
the agent identity `roles/iamconnectors.user`, and prints each connector's OAuth
**redirect URL**.

## Phase 2 (manual): finish OAuth setup

`setup.sh` prints a redirect URL per connector. For each:

1. Create an OAuth app (GitHub: *Settings > Developer settings*; GitLab: *Settings > Applications*) using the printed redirect URL as the callback URL.
2. Store the resulting client id + secret on the connector:

```bash
gcloud alpha agent-identity connectors update github \
  --location=us-central1 \
  --three-legged-oauth-client-id="CLIENT_ID" \
  --three-legged-oauth-client-secret="CLIENT_SECRET"
```
