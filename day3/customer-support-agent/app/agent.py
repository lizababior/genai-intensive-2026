# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os
from typing import Any

from pydantic import BaseModel, Field

import google.auth
from google.adk.agents import LlmAgent
from google.adk.agents.context import Context
from google.adk.apps import App
from google.adk.events.event import Event
from google.adk.models import Gemini
from google.adk.workflow import Workflow, START
from google.genai import types

# Gracefully load default credentials to prevent import crashes
try:
    _, project_id = google.auth.default()
except Exception:
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT", "placeholder-project")

os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"


# --- Data Schemas ---


class Classification(BaseModel):
    is_shipping_related: bool = Field(
        description="True if the query is related to shipping (rates, tracking, delivery, returns). False otherwise."
    )


# --- Workflow Nodes ---


def save_user_query(ctx: Context, node_input: str) -> Event:
    """Saves the user's initial query in the workflow state."""
    ctx.state["user_query"] = node_input
    return Event(output=node_input)


classifier_agent = LlmAgent(
    name="classifier_agent",
    model=Gemini(
        model="gemini-2.5-flash",
    ),
    instruction=(
        "You are a routing classifier for a shipping company. "
        "Analyze the user query and determine if it is related to shipping "
        "(e.g., shipping rates, package tracking, delivery schedules, return policies, customs, packaging). "
        "Output structured JSON matching the Classification schema."
    ),
    output_schema=Classification,
)


def route_query(ctx: Context, node_input: Any) -> Event:
    """Routes the query based on classification results, forwarding the original query."""
    if isinstance(node_input, Classification):
        is_related = node_input.is_shipping_related
    elif isinstance(node_input, dict):
        is_related = node_input.get("is_shipping_related", False)
    else:
        is_related = False
    user_query = ctx.state.get("user_query", "")
    ctx.route = "shipping_related" if is_related else "unrelated"
    return Event(output=user_query)


shipping_faq_agent = LlmAgent(
    name="shipping_faq_agent",
    model=Gemini(
        model="gemini-2.5-flash",
    ),
    instruction=(
        "You are a polite customer support representative for a shipping company. "
        "Answer the customer's shipping-related query (rates, tracking, delivery, returns) "
        "clearly and politely."
    ),
)


def decline_node(node_input: str) -> Event:
    """Politely declines to answer non-shipping queries."""
    decline_text = (
        "I apologize, but I can only assist with shipping-related queries "
        "(such as rates, tracking, delivery, or returns). Please let me know "
        "if you have any shipping questions!"
    )
    return Event(
        content=types.Content(
            role="model", parts=[types.Part.from_text(text=decline_text)]
        ),
        output=decline_text,
    )


# --- Workflow Graph Definition ---

root_agent = Workflow(
    name="customer_support_workflow",
    input_schema=str,
    edges=[
        (START, save_user_query),
        (save_user_query, classifier_agent),
        (classifier_agent, route_query),
        (
            route_query,
            {
                "shipping_related": shipping_faq_agent,
                "unrelated": decline_node,
            },
        ),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
