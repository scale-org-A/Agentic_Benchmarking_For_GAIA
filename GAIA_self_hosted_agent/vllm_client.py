"""Configure the OpenAI Agents SDK to talk to a self-hosted vLLM endpoint."""

from __future__ import annotations

import os

from agents import set_default_openai_client, set_default_openai_api
from openai import AsyncOpenAI

VLLM_BASE_URL = os.getenv("VLLM_BASE_URL")
"""Base URL of the vLLM server (e.g. ``http://<pod_ip>:8000/v1``)."""

VLLM_API_KEY = os.getenv("VLLM_API_KEY", "x")
"""Optional API key if authentication is enabled."""

VLLM_MODEL = os.getenv("VLLM_MODEL", "openai/Qwen/Qwen3-30B-A3B-Thinking-2507")
"""Default model name used for agent calls."""

if not VLLM_BASE_URL:
    raise RuntimeError("VLLM_BASE_URL environment variable not set")

_client = AsyncOpenAI(base_url=VLLM_BASE_URL, api_key=VLLM_API_KEY)
set_default_openai_client(_client, use_for_tracing=False)
set_default_openai_api("chat_completions")
# set_default_openai_api("responses")

__all__ = ["VLLM_MODEL", "VLLM_BASE_URL"]
