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

"""Deploy the DevOps Assistant agent to Agent Engine (Agent Runtime).

Deploys with a per-agent Agent Identity and prints that identity's IAM
principal to stdout (all other logs go to stderr) so it can be captured by
setup.sh and used to grant IAM roles.

Usage:
    GOOGLE_CLOUD_PROJECT=my-project \
    GOOGLE_CLOUD_LOCATION=us-central1 \
    STAGING_BUCKET=gs://my-staging-bucket \
        python deploy.py
"""

from __future__ import annotations

import os
import sys

import vertexai
from vertexai import types
from vertexai.agent_engines import AdkApp

from app.agent import root_agent

PROJECT_ID = os.environ.get("GOOGLE_CLOUD_PROJECT", "")
LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")
STAGING_BUCKET = os.environ.get("STAGING_BUCKET", "")


def main() -> None:
    if not PROJECT_ID:
        raise SystemExit("Set GOOGLE_CLOUD_PROJECT")
    if not STAGING_BUCKET:
        raise SystemExit("Set STAGING_BUCKET (e.g. gs://my-bucket)")

    # v1beta1 is required for Agent Identity support.
    client = vertexai.Client(
        project=PROJECT_ID,
        location=LOCATION,
        http_options=dict(api_version="v1beta1"),
    )

    print(
        f"Deploying agent to Agent Engine in {PROJECT_ID} ({LOCATION})...",
        file=sys.stderr,
    )
    remote_agent = client.agent_engines.create(
        agent=AdkApp(agent=root_agent),
        config={
            "staging_bucket": STAGING_BUCKET,
            # Give the agent its own Agent Identity (no service account set).
            "identity_type": types.IdentityType.AGENT_IDENTITY,
            "requirements": [
                "google-cloud-aiplatform[agent_engines,adk]",
                "google-adk[agent-identity]",
                "mcp",
            ],
            "extra_packages": ["app"],
        },
    )

    print(f"Deployed: {remote_agent.api_resource.name}", file=sys.stderr)

    # The IAM member principal is the effective identity prefixed with principal://.
    principal = f"principal://{remote_agent.api_resource.spec.effective_identity}"
    print(f"Agent Identity: {principal}", file=sys.stderr)

    # Only the principal goes to stdout so callers can capture it directly.
    print(principal)


if __name__ == "__main__":
    main()
