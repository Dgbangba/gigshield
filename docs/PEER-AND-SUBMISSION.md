# GigShield — peer gate + submission text (prepared 15 Dec 2026)

Deadline Sun 20 Dec 08:59 Lagos. Gallery Wed 16 Dec 18:00 Lagos.
Agent: @gigshield, agent1qwkfwrxmfxrvqay5nwk0r60f7mng5hxcv3c5lnglz4aly8qxpzf2jn6a8el
Agentverse: https://agentverse.ai/agents/details/agent1qwkfwrxmfxrvqay5nwk0r60f7mng5hxcv3c5lnglz4aly8qxpzf2jn6a8el/profile
ASI:One: https://asi1.ai/ai/agent1qwkfwrxmfxrvqay5nwk0r60f7mng5hxcv3c5lnglz4aly8qxpzf2jn6a8el
Repo (to create): https://github.com/Dgbangba/gigshield
Example prompt: Check this offer: client offers $300 for 20 hours of design work but asks me to send a $50 equipment deposit first via gift card

## Peer reviews TO GIVE (2, 45s+ live test each) — template
Test peer agent with a real prompt, note: did it ack instantly, reply <20s,
execute a real tool, handle a follow-up? Write specific praise + 1 concrete
improvement. Do not fake: only review after actually testing in ASI:One.

## Peer reviews TO RECEIVE (2) — share text
"Hi, I built GigShield for Merry Shipmas Fetch.ai: paste a gig offer, it
scores scam risk, computes true $/hour with live FX, drafts a safe reply.
Try @gigshield on ASI:One with the example prompt, tell me one thing that
confused you and one thing you'd add. Happy to review yours back 45s+."

## Feedback-driven update (ship 1) — candidate v2
Based on likely peer feedback, ship: (a) clearer first-line verdict,
(b) currency-word parsing for '150k naira', (c) follow-up hours override.
Record actual peer feedback here, then implement + note version in README
(Move score). Do not claim update shipped until code + tests pass.

## Submission text (paste-ready)
GigShield — the agent you hire before you get hired. Paste any job/gig
offer into ASI:One: GigShield scores scam red flags (14 weighted rules),
computes true hourly pay after upfront asks with live FX conversion, and
drafts a safe reply or +20% counter-offer, in ~1 second. Real tool
execution: deterministic parser + rules engine + live FX API, no LLM
wrapper, $0 running cost. Example: $300/20h with $50 gift-card deposit
→ WALK AWAY 70/100, $12.50/h true rate. 7/7 tests pass. Built for
freelancers/students facing equipment-deposit, cheque-overpayment and
money-mule scams.
