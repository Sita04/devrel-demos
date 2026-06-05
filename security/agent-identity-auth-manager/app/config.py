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

from __future__ import annotations

import os

GOOGLE_CLOUD_PROJECT = os.environ.get("GOOGLE_CLOUD_PROJECT", "")                    
GOOGLE_CLOUD_LOCATION = os.environ.get("GOOGLE_CLOUD_LOCATION", "us-central1")


# --- GitLab ----------------------------------------------------------------
# GitLab instance host (use your self-managed host for GitLab Enterprise).
GITLAB_INSTANCE_URL: str = os.environ.get("GITLAB_INSTANCE_URL", "gitlab.com")              
GITLAB_MCP_URL: str = os.environ.get(
    "GITLAB_MCP_URL", f"https://{GITLAB_INSTANCE_URL}/api/v4/mcp"
)
# Where the user is redirected after granting consent (auth manager 3LO).
GITLAB_AUTH_MANAGER_CONTINUE_URI: str = os.environ.get("GITLAB_AUTH_MANAGER_CONTINUE_URI", "https://vertexaisearch.cloud.google.com/oauth-redirect")  # <---  3. FILL HERE to use Gitlab
GITLAB_AUTH_CONNECTOR: str = os.environ.get("GITLAB_AUTH_CONNECTOR", "gitlab")
# ---------------------------------------------------------------------------



# --- GitHub ----------------------------------------------------------------
GITHUB_MCP_URL: str = os.environ.get(
    "GITHUB_MCP_URL", "https://api.githubcopilot.com/mcp/"
)   
GITHUB_AUTH_MANAGER_CONTINUE_URI: str = os.environ.get("GITHUB_AUTH_MANAGER_CONTINUE_URI", "https://vertexaisearch.cloud.google.com/oauth-redirect")  # <---  4. FILL HERE to use Github
GITHUB_AUTH_CONNECTOR: str = os.environ.get("GITHUB_AUTH_CONNECTOR", "github")                        # <---  5. FILL HERE to use Github
# ---------------------------------------------------------------------------
