"""
GigShield — Merry Shipmas Fetch.ai specialist agent (mailbox / local route).

Paste a job/gig offer in ASI:One; GigShield scores scam red flags,
computes true hourly pay with live FX, and drafts a safe reply.
No LLM key, no paid API: deterministic rules engine + free FX feed,
so replies land in ~1s, far under the 15s SLA guard.

- Immediate ChatAcknowledgement on every inbound ChatMessage
- Hard 15-second SLA guard (asyncio.wait_for) with clean fallback
- Bounded per-sender multi-turn memory (follow-ups like "it's 10 hours")
- Non-blocking Merry Shipmas telemetry (hashed sender only)
"""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import time
from collections import OrderedDict
from datetime import datetime, timezone
from typing import Awaitable, Callable, Sequence
from uuid import uuid4

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from fetch_users_ping import track_shipmas_user
from gigshield import analyze

logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(name)s: %(message)s")
LOGGER = logging.getLogger("gigshield.agent")

_PLACEHOLDER_SEEDS = {"", "replace-with-a-unique-random-seed-phrase",
                      "replace-with-a-random-seed-phrase", "shipmas-dev-seed-change-me"}
_MAX_HISTORY_SENDERS = 256
_HISTORY_TTL_SECONDS = 1800.0
_LAST_OFFER: OrderedDict[str, tuple[float, str]] = OrderedDict()

EXAMPLE_PROMPT = ("Check this offer: client offers $300 for 20 hours of design "
                  "work but asks me to send a $50 equipment deposit first via gift card")


def _float_env(name: str, default: float) -> float:
    try:
        value = float(os.getenv(name, "").strip() or default)
        return value if value > 0 else default
    except ValueError:
        return default


def _int_env(name: str, default: int) -> int:
    try:
        value = int(os.getenv(name, "").strip() or default)
        return value if value > 0 else default
    except ValueError:
        return default


def is_placeholder_seed(seed: str) -> bool:
    cleaned = (seed or "").strip()
    return cleaned in _PLACEHOLDER_SEEDS or cleaned.startswith("replace-with-")


def _remember(sender: str, text: str) -> None:
    if not sender:
        return
    _LAST_OFFER[sender] = (time.monotonic(), text[:2000])
    _LAST_OFFER.move_to_end(sender)
    while len(_LAST_OFFER) > _MAX_HISTORY_SENDERS:
        _LAST_OFFER.popitem(last=False)


def _recall(sender: str) -> str:
    entry = _LAST_OFFER.get(sender)
    if not entry or time.monotonic() - entry[0] > _HISTORY_TTL_SECONDS:
        _LAST_OFFER.pop(sender, None)
        return ""
    return entry[1]


def extract_user_text(content_items: Sequence[object]) -> str:
    parts = []
    for item in content_items:
        if getattr(item, "type", "") == "text":
            text = getattr(item, "text", None)
            if isinstance(text, str) and text.strip():
                parts.append(text.strip())
    return "\n".join(parts).strip()


async def run_specialist_task(user_text: str, *, sender: str = "local-tester") -> str:
    """Real tool execution: rules engine + live FX, off the event loop."""
    text = user_text
    # Short follow-up ("actually it's 10 hours") re-runs on the last offer.
    if len(text) < 80 and _recall(sender) and text.lower() not in ("hi", "hello", "help"):
        text = f"{_recall(sender)}\nUpdate: {text}"
    else:
        _remember(sender, text)
    return await asyncio.to_thread(analyze, text)


async def handle_user_query(user_text: str, *, sender: str = "local-tester",
                            sla_seconds: float | None = None,
                            worker: Callable[[str], Awaitable[str]] | None = None,
                            track_usage: bool = True) -> str:
    clean = (user_text or "").strip()
    if not clean:
        return ""
    if track_usage:
        track_shipmas_user(sender)
    deadline = _float_env("AGENT_SLA_SECONDS", 15.0) if sla_seconds is None else sla_seconds
    started = time.perf_counter()
    try:
        if worker is not None:
            reply = await asyncio.wait_for(worker(clean), timeout=deadline)
        else:
            reply = await asyncio.wait_for(
                run_specialist_task(clean, sender=sender), timeout=deadline)
        elapsed = int((time.perf_counter() - started) * 1000)
        LOGGER.info("Replied in %d ms", elapsed)
        return reply
    except asyncio.TimeoutError:
        return ("### 🛡️ GigShield\n\nThat check took too long, so I stopped "
                "instead of hanging. Paste the offer again in one message.\n\n"
                "`status: fallback_timeout`")
    except Exception as exc:  # never crash the chat
        LOGGER.error("Specialist failed: %s: %s", type(exc).__name__, exc)
        return ("### 🛡️ GigShield\n\nSomething broke checking that offer "
                f"({type(exc).__name__}). Try again with the pay, hours and "
                "any upfront ask included.\n\n`status: fallback_error`")


def create_uagent():
    from uagents import Agent, Context, Protocol
    from uagents_core.contrib.protocols.chat import (
        ChatAcknowledgement, ChatMessage, EndSessionContent,
        StartSessionContent, TextContent, chat_protocol_spec,
    )

    seed = os.getenv("AGENT_SEED", "").strip()
    if is_placeholder_seed(seed) and os.getenv("ALLOW_DEV_SEED", "").lower() != "true":
        raise ValueError(
            "Set a unique AGENT_SEED in .env so your agent address never changes. "
            'Generate one: python3 -c "import secrets; print(secrets.token_hex(24))"')

    agent = Agent(
        name=os.getenv("AGENT_NAME", "gigshield"),
        seed=seed or "shipmas-dev-seed-change-me",
        port=_int_env("AGENT_PORT", 8001),
        mailbox=os.getenv("AGENT_MAILBOX", "true").lower() == "true",
    )
    chat_proto = Protocol(spec=chat_protocol_spec)

    @chat_proto.on_message(ChatMessage)
    async def on_chat_message(ctx: Context, sender: str, msg: ChatMessage):
        await ctx.send(sender, ChatAcknowledgement(
            timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
        for item in msg.content:
            if isinstance(item, StartSessionContent):
                ctx.logger.info("Chat session started")
            elif isinstance(item, EndSessionContent):
                ctx.logger.info("Chat session ended")
        user_text = extract_user_text(msg.content)
        if not user_text:
            return
        track_shipmas_user(sender)
        reply = await handle_user_query(user_text, sender=sender, track_usage=False)
        await ctx.send(sender, ChatMessage(
            timestamp=datetime.now(timezone.utc), msg_id=uuid4(),
            content=[TextContent(type="text", text=reply)]))

    @chat_proto.on_message(ChatAcknowledgement)
    async def on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
        ctx.logger.debug("Ack for %s", msg.acknowledged_msg_id)

    agent.include(chat_proto, publish_manifest=True)
    return agent


def main() -> None:
    parser = argparse.ArgumentParser(description="GigShield Fetch.ai uAgent")
    parser.add_argument("--local-test", type=str, default=None,
                        help="Run one offer check locally, no uAgents, no telemetry.")
    args = parser.parse_args()
    if args.local_test is not None:
        print(asyncio.run(handle_user_query(args.local_test, track_usage=False)))
        return
    agent = create_uagent()
    print(f"Starting GigShield agent: {agent.name}")
    print(f"Agentverse address: {agent.address}")
    print(f"Agentverse profile: https://agentverse.ai/agents/details/{agent.address}/profile")
    agent.run()


if __name__ == "__main__":
    main()
