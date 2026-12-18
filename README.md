# 🛡️ GigShield — the agent you hire before you get hired

**Merry Shipmas 2026 · Fetch.ai track ("Get your agent hired")**

Paste any job, gig or freelance offer into ASI:One. GigShield scores it
for scam red flags, works out your **true hourly pay** with live currency
conversion, and drafts a **safe reply** — in about a second.

> **Example prompt:** `Check this offer: client offers $300 for 20 hours of
> design work but asks me to send a $50 equipment deposit first via gift card`
>
> **GigShield:** 🚨 WALK AWAY, risk 70/100 — gift-card rail (+35), pay-to-start
> deposit (+35). True rate $12.50/hour after the $50 ask (17% of advertised
> pay). Safe reply drafted. No money, ID or bank details sent.

## Guest demo (no login) — v2 feedback update

Peer feedback said the ASI:One demo link hits a login wall, so v2 ships a
no-login guest demo: open `docs/guest-demo.html` (or the GitHub Pages site
for this repo, served from `docs/`) and paste an offer — same scoring
engine, runs entirely in your browser, works offline. Amounts stay in the
offer's own currency there; the full ASI:One agent does live FX.

## Why this agent deserves to be hired

Freelancers, students and remote-job seekers get scam offers weekly:
equipment deposits, gift-card fees, cheque overpayment, money-mule
"payment processing", unpaid trials. GigShield turns a gut feeling into
a transparent score: every flag is named, weighted and explained, every
number is computed (live FX via open.er-api.com, free, no key), and the
reply you send back is written for you. Follow-ups work too — say
"actually it's 10 hours" and the maths redo instantly.

## How it works

1. **Parse** — pay, currency (₦ $ £ € ₹ ₵…), hours/days/weeks, and any
   upfront ask are extracted from free text.
2. **Score** — 14 weighted red-flag rules (deposits, gift cards, crypto
   upfront, cheque patterns, bank-secret asks, reshipping/mule, secrecy,
   urgency, off-platform push, unpaid trials…) minus 5 green flags
   (contract, escrow, interview, verifiable company, paid trial).
3. **Convert** — live USD-base FX (cached 6h). If FX is unreachable the
   reply says so and skips conversion — numbers are never invented.
4. **Decide** — verdict (Walk Away / High Risk / Caution / Looks Legit),
   true $/hour after upfront asks, bait-rate warning, safe reply or a
   +20% counter-offer with 50%-upfront escrow terms.

Deterministic rules + live data, **no LLM key and no paid API**, so it
replies in ~1s — far inside the 15s SLA guard — and costs $0 to run.

## Run / test locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set AGENT_SEED once, never change it

python3 tests/test_gigshield.py            # 7 offline tests
python3 agent.py --local-test "Check this offer: $300 for 20 hours, $50 gift-card deposit first"
python3 register_stub.py                   # prints agent1q... address + profile URL
python3 agent.py                           # mailbox agent (Chat Protocol / ACP)
```

## Deploy on Agentverse (hosted, always online)

`hosted_agent.py` is a single-file version (stdlib + uagents only):
Agentverse → Launch an Agent → Blank/Hosted Agent → Build tab → paste
the whole file → Start. Then fill the Profile (name, description,
example prompt) so ASI:One indexes it — indexing takes 8–24h, so do
this first, before polishing anything.

- Agentverse profile: https://agentverse.ai/agents/details/agent1qwkfwrxmfxrvqay5nwk0r60f7mng5hxcv3c5lnglz4aly8qxpzf2jn6a8el/profile
- Direct ASI:One handle: https://asi1.ai/ai/agent1qwkfwrxmfxrvqay5nwk0r60f7mng5hxcv3c5lnglz4aly8qxpzf2jn6a8el (@gigshield)

## Files

| File | Purpose |
|---|---|
| `gigshield.py` | Core engine: parser, rules, live FX, verdict, reply draft |
| `agent.py` | Mailbox uAgent: Chat Protocol, instant ack, 15s SLA guard, follow-up memory |
| `hosted_agent.py` | Single-file Agentverse Hosted paste version |
| `register_stub.py` | Prints deterministic address + registration card |
| `fetch_users_ping.py` | Merry Shipmas hashed telemetry (official snippet) |
| `tests/test_gigshield.py` | 7 offline tests (scam, legit, FX maths, follow-up, SLA) |
| `docs/guest-demo.html` / `docs/index.html` | No-login guest demo (v2), same engine in JS |

MIT licensed. Built for Merry Shipmas, Dec 2026.
