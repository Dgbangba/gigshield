"""Print GigShield's deterministic Agentverse address + registration card."""
from __future__ import annotations

import os
from urllib.parse import quote

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

from agent import EXAMPLE_PROMPT, is_placeholder_seed


def main() -> None:
    seed = os.getenv("AGENT_SEED", "").strip()
    name = os.getenv("AGENT_NAME", "gigshield")
    handle = os.getenv("NEXT_PUBLIC_FETCH_HANDLE", "").strip().lstrip("@")
    address = "(set AGENT_SEED in .env first)"
    if not is_placeholder_seed(seed):
        try:
            from uagents import Agent

            address = str(Agent(name=name, seed=seed).address)
        except ImportError:
            address = "(pip install -r requirements.txt to derive address)"
    print("=== GigShield Registration Card ===")
    print(f"Agent name:         {name}")
    print(f"Agentverse address: {address}")
    if address.startswith("agent1"):
        print(f"Public profile URL: https://agentverse.ai/agents/details/{address}/profile")
    if handle:
        print(f"Direct ASI:One URL: https://asi1.ai/ai/{quote(handle, safe='')}")
    print(f"Example prompt:     {EXAMPLE_PROMPT}")
    print(f"Shipmas telemetry:  {'READY' if os.getenv('MS_PROJECT_ID') and os.getenv('MS_INGEST_KEY') else 'set MS_PROJECT_ID/MS_INGEST_KEY from app.merryshipmas.com/ms/build'}")
    if is_placeholder_seed(seed):
        print('\nACTION: generate a seed: python3 -c "import secrets; print(secrets.token_hex(24))"')
        print("Put it in .env as AGENT_SEED and NEVER change it (address must stay stable).")


if __name__ == "__main__":
    main()
