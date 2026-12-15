# Merry Shipmas — Fetch.ai track · SUBMISSION tracker

User approved start Mon 14 Dec 2026 ~17:51 Lagos. All times Lagos first.
**Nothing submitted, no accounts created, $0 spent.**

## Verified rules (official sources, read 14 Dec 2026)

Sources: merryshipmas.com/challenges (crawled 14 Dec 16:44 UTC) +
Fetch.ai Innovation Lab hackpack (innovationlab.fetch.ai).

- **Track:** Fetch.ai "Get your agent hired" — ship an agent inside
  ASI:One that executes real work (tool/API/card/payment), fast.
  **1st $1,000, 2nd $500 cash.** Also eligible: People's Choice $500
  (ASI:One vote), Judge's Prize $500, Community Cup, Founder Institute.
  Shelled AI power-up +$700 optional; Nebius power-up is credits only
  and builders pay their own token usage → **skip Nebius ($0 rule)**.
- **Deadline: Sun 20 Dec 2026, 08:59 Lagos** (Sat 19 Dec 23:59 PT /
  Sun 20 Dec 07:59 UTC). Gallery opens Wed 16 Dec 18:00 Lagos.
  People's Choice voting Sun 20 Dec 09:00 Lagos → Thu 24 Dec 00:59 Lagos.
  Judging 21–23 Dec, scores lock Thu 24 Dec 13:00 Lagos,
  **results Fri 25 Dec 2026**.
- **Required proof:** verified `agent1q...` address on Agentverse,
  working direct handle `https://asi1.ai/ai/<handle>`, 1-line example
  prompt; immediate ChatAcknowledgement, reply <20s (target 4–12s,
  guard 15s); at least 1 real task execution.
- **Fetch.ai hackpack mandatory list (stricter — follow this):**
  Agentverse-registered agent, Agent Chat Protocol (ACP), discoverable
  + usable in ASI:One, clear real-world problem, meaningful tool
  execution, full workflow inside ASI:One chat, **public GitHub repo**
  with run/test instructions, **demo video** of the agent working in
  ASI:One, submission via a designated ASI:One submission agent
  (London / Bengaluru / San Francisco / New York).
  Note: challenges page says no repo required for Fetch.ai alone;
  hackpack says public repo required. Follow the stricter one.
- **2/2/1 peer gate (blocks Submit):** give 2 peer reviews (45+ sec
  live testing each), receive 2 peer reviews, ship 1 feedback-driven
  update — all before Sun 20 Dec 08:59 Lagos.
- **Scoring:** 40% Move (progress/versions, tie-break) / 20% Works /
  20% Users (verified outside users) / 20% Craft.
- **Accounts/fees:** ASI:One account free, no credit card (official
  page). Agentverse registration via ACP. **No fee found anywhere.**
  Indexing Agentverse→ASI:One takes **8–24h** — register Day 1,
  keep AGENT_SEED/address stable all week.
- **Eligibility:** global online sprint, teams of 1–2. No Nigeria or
  age restriction stated on challenges page or hackpack — confirm in
  app.merryshipmas.com rules at registration (unverified until then).

## Concept chosen: GigShield 🛡️

Paste a job/gig offer → scam risk score 0–100 with named weighted
flags, true $/hour after upfront asks, live FX conversion (₦/$/£/€…),
safe-reply draft or +20% counter-offer. Why: real problem for
freelancers/students, genuine tool execution (parser + rules engine +
live FX API, not an LLM wrapper), ~1s replies, $0 running cost,
memorable in a 30-second judge check, follow-up turns supported.
Example prompt: "Check this offer: client offers $300 for 20 hours of
design work but asks me to send a $50 equipment deposit first via
gift card" → 🚨 WALK AWAY 70/100, $12.50/h true rate.

## Built & tested (14 Dec 2026, local)

- `gigshield.py` engine, `agent.py` mailbox uAgent (ACP, instant ack,
  15s SLA guard, follow-up memory, hashed telemetry),
  `hosted_agent.py` single-file Agentverse Hosted paste version,
  `register_stub.py`, README, .env.example, requirements.
- 7/7 offline tests pass (scam/legit/FX maths/follow-up/SLA/help).
- Live local runs verified: scam example 70/100 in ~0.9s; ₦150,000/10h
  → $108.90, $10.89/h with live FX dated 14 Dec 2026.
- Real uagents install verified: `create_uagent()` builds, Chat
  Protocol included, deterministic address derived (test seed only).
  Hosted file verified with mocked pre-created `agent` global.
- NOT yet done: accounts, Agentverse deploy, ASI:One handle, GitHub
  repo push, app registration, peer gate, video, submission.

## His remaining steps, in order (one at a time)

1. **TODAY Mon 14 Dec — accounts + deploy stub (indexing clock):**
   ASI:One account (free, no card) + Agentverse account, create
   hosted agent, paste `hosted_agent.py`, Start, fill Profile.
   Screenshot the agent page. (Detailed taps in parent report.)
2. **Tue 15 Dec:** test direct handle `asi1.ai/ai/<handle>` with the
   example prompt; screenshot reply + timing. Muse fixes any issue,
   ships v2 improvement (Move score).
3. **Tue–Wed 16 Dec:** Muse pushes public GitHub repo (his GitHub);
   register project at app.merryshipmas.com/ms/build, paste Agentverse
   profile URL + handle + example prompt, copy MS_PROJECT_ID /
   MS_INGEST_KEY into agent env (telemetry = Users proof).
4. **Wed 16 Dec 18:00 Lagos gallery opens → Fri 18 Dec:** 2/2/1 gate —
   he reviews 2 peer projects (45s+ each), shares GigShield for 2
   reviews, Muse ships 1 feedback update. Get 2–3 real outside users
   (friends/classmates paste real offers) for Users score.
5. **Sat 19 Dec:** record demo video in ASI:One (phone screen record,
   example prompt end-to-end). Final check handle replies <20s.
6. **Before Sun 20 Dec 08:59 Lagos:** submit via ASI:One submission
   agent (London) + confirm app submission complete. Screenshot both.
7. **20–23 Dec:** People's Choice — share handle, 3 votes/account,
   never vote own project. Keep agent online through judging.
8. **Fri 25 Dec:** results.

Optional later: Shelled AI power-up (+$700) only if time after core
submission is safe; Nebius skipped (own token spend, credits prize).
