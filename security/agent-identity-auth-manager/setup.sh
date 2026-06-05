#!/usr/bin/env bash
#
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# Deploys the agent to Agent Engine (with Agent Identity), creates the
# auth-manager (3LO) connectors for GitHub and GitLab, and grants the agent's
# identity access to those connectors.
#
# Setup is TWO PHASES because OAuth credentials only exist after you register
# an app with the redirect URL that Google generates for each connector:
#
#   Phase 1 (this script):
#     - deploys the agent and captures its identity
#     - creates the GitHub and GitLab connectors
#     - runs `connectors describe`, which returns the OAuth REDIRECT URL for
#       each connector (printed at the end)
#     - grants the agent identity access to the connectors
#
#   Phase 2 (you, manually):
#     - register an OAuth app in GitHub / GitLab using the printed redirect URL
#       as the "Authorization callback URL"
#     - copy the generated client id + secret
#     - run the `connectors update` commands (printed at the end and shown in
#       the comments below) to store those credentials on the connector
#
# Prerequisites:
#   - gcloud CLI authenticated (`gcloud auth login`)
#   - Python with google-cloud-aiplatform[agent_engines,adk] installed
#
# Configuration via environment variables (override before running):
#   GOOGLE_CLOUD_PROJECT   (required)
#   GOOGLE_CLOUD_LOCATION  (default: us-central1)
#   STAGING_BUCKET         (required, e.g. gs://my-bucket)

set -euo pipefail

# --- Configuration (environment variables) ---------------------------------
PROJECT_ID="${GOOGLE_CLOUD_PROJECT:-YOUR_PROJECT"
LOCATION="${GOOGLE_CLOUD_LOCATION:-us-central1}"
STAGING_BUCKET="${STAGING_BUCKET:-gs://YOUR_BUCKET_NAME}"

# Python interpreter used to run deploy.py.
PYTHON="${PYTHON:-python3}"
# ---------------------------------------------------------------------------

# --- Deploy the agent and capture its identity -----------------------------
# deploy.py prints the agent's IAM principal to stdout (logs go to stderr).
echo "==> Deploying agent to Agent Engine"
AGENT_PRINCIPAL="$(
  GOOGLE_CLOUD_PROJECT="${PROJECT_ID}" \
  GOOGLE_CLOUD_LOCATION="${LOCATION}" \
  STAGING_BUCKET="${STAGING_BUCKET}" \
    "${PYTHON}" deploy.py
)"
echo "Agent identity: ${AGENT_PRINCIPAL}"

# Creates a connector, then reads back its generated OAuth redirect URL.
# The redirect URL is output-only (Google generates it on create) and is what
# you register as the callback URL when creating the OAuth app. The URL is
# returned by `connectors describe` in the `redirectUrl` field.
create_connector() {
  local name="$1" auth_url="$2" token_url="$3"

  echo "==> Creating ${name} connector" >&2
  gcloud alpha agent-identity connectors create "${name}" \
    --location="${LOCATION}" \
    --three-legged-oauth-authorization-url="${auth_url}" \
    --three-legged-oauth-token-url="${token_url}" >&2

  gcloud alpha agent-identity connectors describe "${name}" \
    --location="${LOCATION}" \
    --format="value(redirectUrl)"
}

# --- GitHub connector ------------------------------------------------------
GITHUB_REDIRECT_URL="$(
  create_connector github \
    "https://github.com/login/oauth/authorize" \
    "https://github.com/login/oauth/access_token"
)"

# --- GitLab connector ------------------------------------------------------
# For self-managed Gitlab, point to your instance host.
GITLAB_REDIRECT_URL="$(
  create_connector gitlab \
    "https://gitlab.com" \
    "https://gitlab.com/oauth/token"
)"

# --- Grant the agent permission to use the connectors ----------------------
echo "==> Granting connector access to the agent"
gcloud projects add-iam-policy-binding "${PROJECT_ID}" \
  --role="roles/iamconnectors.user" \
  --member="${AGENT_PRINCIPAL}"

# --- Phase 2: register OAuth apps, then update the connectors ---------------
# Use the redirect URLs printed below as the OAuth "Authorization callback URL".
# After you have the client id + secret, run the update commands. They are also
# reproduced here for reference:
#
#   gcloud alpha agent-identity connectors update github \
#     --location="${LOCATION}" \
#     --three-legged-oauth-client-id="GITHUB_CLIENT_ID" \
#     --three-legged-oauth-client-secret="GITHUB_CLIENT_SECRET"
#
#   gcloud alpha agent-identity connectors update gitlab \
#     --location="${LOCATION}" \
#     --three-legged-oauth-client-id="GITLAB_CLIENT_ID" \
#     --three-legged-oauth-client-secret="GITLAB_CLIENT_SECRET"
cat <<EOF

Next steps (Phase 2)
====================
1. Create a GitHub OAuth app (https://github.com/settings/developers) using
   this callback URL:
     ${GITHUB_REDIRECT_URL}
   Then run:
     gcloud alpha agent-identity connectors update github \\
       --location="${LOCATION}" \\
       --three-legged-oauth-client-id="GITHUB_CLIENT_ID" \\
       --three-legged-oauth-client-secret="GITHUB_CLIENT_SECRET"

2. Create a GitLab OAuth app (Settings > Applications) using this callback URL:
     ${GITLAB_REDIRECT_URL}
   Then run:
     gcloud alpha agent-identity connectors update gitlab \\
       --location="${LOCATION}" \\
       --three-legged-oauth-client-id="GITLAB_CLIENT_ID" \\
       --three-legged-oauth-client-secret="GITLAB_CLIENT_SECRET"
EOF

echo "Done."
