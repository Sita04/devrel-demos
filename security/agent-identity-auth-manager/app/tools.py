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

"""Git MCP toolsets — the user-delegated (3LO) authentication: Gitlab and Github."""

from __future__ import annotations

from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
    StreamableHTTPConnectionParams,
)
from mcp import StdioServerParameters

from app import config

# Register the Google Cloud auth provider exactly once for the auth-manager path.
_auth_provider_registered = False


def _ensure_auth_provider_registered() -> None:
    """Lazily register the GcpAuthProvider (needs the preview connector package)."""
    global _auth_provider_registered
    if _auth_provider_registered:
        return
    from google.adk.auth.credential_manager import CredentialManager
    from google.adk.integrations.agent_identity import (  # type: ignore[import-not-found]
        GcpAuthProvider,
    )

    CredentialManager.register_auth_provider(GcpAuthProvider())
    _auth_provider_registered = True


def _auth_manager_scheme(connector: str, continue_uri: str):
    """An auth scheme whose token is brokered by the auth manager (3LO)."""
    _ensure_auth_provider_registered()
    from google.adk.integrations.agent_identity import (  # type: ignore[import-not-found]
        GcpAuthProviderScheme,
    )

    # Create the Auth Provider scheme using the auth provider's full resource name.
    return GcpAuthProviderScheme(
        name=f"projects/{config.GOOGLE_CLOUD_PROJECT}/locations/{config.GOOGLE_CLOUD_LOCATION}/connectors/{connector}",
        continue_uri=continue_uri,  # Where the user is redirected after granting consent.
    )


def _gitlab_toolset() -> McpToolset:
    """GitLab MCP: auth manager 3LO"""
    return McpToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command="npx",
                args=[
                    "-y",
                    "mcp-remote",
                    config.GITLAB_MCP_URL,
                    "--static-oauth-client-metadata",
                    '{"scope": "mcp"}',
                ],
            ),
            timeout=30,
        ),
        auth_scheme=_auth_manager_scheme(
            config.GITLAB_AUTH_CONNECTOR, config.GITLAB_AUTH_MANAGER_CONTINUE_URI
        ),
    )


def _github_toolset() -> McpToolset:
    """GitHub MCP: auth manager 3LO"""
    return McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=config.GITHUB_MCP_URL,
            headers={
                # The access token is brokered by the auth manager (auth_scheme).
                "X-MCP-Toolsets": "all",
                "X-MCP-Readonly": "true",
            },
        ),
        auth_scheme=_auth_manager_scheme(
            config.GITHUB_AUTH_CONNECTOR, config.GITHUB_AUTH_MANAGER_CONTINUE_URI
        ),
    )
