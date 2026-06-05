# ruff: noqa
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

"""DevOps Assistant — the Agent Identity agent."""

import os

import google.auth
from google.adk.agents import Agent
from google.adk.models import Gemini
from google.genai import types

from app.tools import _github_toolset, _gitlab_toolset


INSTRUCTION = f"""\
You are the DevOps Assistant. You help engineers triage their work.
Your capabilities:

Git tools (Github, Gitlab), acting on behalf of the signed-in user):
   - Read issues, read pull requests, read pipelines, and search code.
   - Do not create or modify anything. Never write speculatively.
Rules:
- Never fabricate Git data. If a tool returns an error, report it
  clearly and, when relevant, hint at the likely cause (e.g. missing consent,
  missing IAM grant, or a security policy filtering results).
- Be concise. Prefer real tool calls over guessing.
"""

root_agent = Agent(
    name="root_agent",
    model=Gemini(
        model="gemini-3-flash-preview",
        retry_options=types.HttpRetryOptions(attempts=3),
    ),
    instruction=INSTRUCTION,
    tools=[_gitlab_toolset(), _github_toolset()],
)
