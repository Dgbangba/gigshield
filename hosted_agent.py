"""
GigShield — Agentverse HOSTED single-file version.
Paste this whole file into Agentverse -> your agent -> Build tab, then Start.
Hosted agents: `agent` is pre-created by Agentverse; do not create Agent()
and do not call agent.run(). Stdlib + uagents only, no API keys, no fees.
"""
from __future__ import annotations

import json
import re
import time
import urllib.request
from dataclasses import dataclass, field

FX_URL = "https://open.er-api.com/v6/latest/USD"
_FX_CACHE: dict = {"rates": None, "fetched_at": 0.0, "date": ""}
_FX_TTL_SECONDS = 6 * 3600

CURRENCY_SYMBOLS = {
    "$": "USD", "£": "GBP", "€": "EUR", "₦": "NGN", "₹": "INR",
    "₵": "GHS", "KSh": "KES", "R": "ZAR",
}
CURRENCY_WORDS = {
    "usd": "USD", "dollars": "USD", "dollar": "USD", "bucks": "USD",
    "ngn": "NGN", "naira": "NGN", "gbp": "GBP", "pounds": "GBP",
    "eur": "EUR", "euros": "EUR", "inr": "INR", "rupees": "INR",
    "ghs": "GHS", "cedis": "GHS", "kes": "KES", "shillings": "KES",
    "zar": "ZAR", "rand": "ZAR", "cad": "CAD", "aud": "AUD",
    "usdt": "USDT", "usdc": "USDC",
}

# (pattern, weight, label, advice) — weights sum into a 0-100 risk score.
RED_FLAGS: list[tuple[str, int, str, str]] = [
    (r"\b(deposit|upfront fee|registration fee|training fee|activation fee|"
     r"equipment fee|processing fee|pay (a|the|an) fee|send (me |us )?\$\d+ (first|to start))\b",
     35, "Asks you to pay money before you earn any",
     "Legit employers never charge workers to start. This alone is a walk-away."),
    (r"\b(gift ?cards?|steam cards?|itunes|google play cards?)\b",
     35, "Payment or fees via gift cards",
     "Gift cards are untraceable and unrecoverable — a classic scam rail."),
    (r"\b(crypto|bitcoin|btc|usdt|ethereum)\b.{0,40}\b(first|upfront|deposit|fee|send)\b|"
     r"\b(send|pay|deposit)\b.{0,40}\b(crypto|bitcoin|btc|usdt)\b",
     30, "Upfront crypto payment requested",
     "Same as a cash deposit, but irreversible."),
    (r"\b(cash ?app|zelle|venmo|wire transfer|western union|moneygram)\b.{0,40}"
     r"\b(first|upfront|deposit|fee|send)\b",
     25, "Upfront payment via instant-transfer rail",
     "Instant transfers to strangers cannot be clawed back."),
    (r"\b(cheque|check)\b.{0,60}\b(deposit|buy equipment|send (the )?rest|refund|forward)\b",
     35, "Cheque + buy/send-the-rest pattern",
     "The cheque bounces after you've sent real money. Textbook overpayment scam."),
    (r"\b(bank (account|details|login)|online banking (login|password)|"
     r"card number|cvv|otp|one[- ]time (code|password)|bvn|nin|ssn|social security)\b",
     30, "Asks for bank/identity secrets",
     "No hiring process needs your OTP, BVN, card CVV or banking login."),
    (r"\b(no interview|no experience (needed|required)|anyone can (do|apply)|"
     r"start (today|immediately|now),? no (questions|interview))\b",
     12, "No interview / no experience needed",
     "Real hiring screens people, especially for well-paid remote work."),
    (r"\b(telegram|whatsapp)\b.{0,50}\b(only|contact|message|dm|chat)\b|"
     r"\b(contact|message|dm)\b.{0,30}\b(telegram|whatsapp)\b",
     10, "Pushed off-platform to Telegram/WhatsApp only",
     "Off-platform = no escrow, no dispute process, easy to disappear."),
    (r"\b(keep it (secret|confidential)|don'?t tell|do not tell|"
     r"between (you and me|us only))\b",
     15, "Secrecy pressure",
     "Legit work doesn't need secrecy from your own bank or family."),
    (r"\b(urgent|act (now|fast|today)|limited (spots|slots)|"
     r"offer expires|only \d+ (spots|slots) (left|remaining))\b",
     8, "Urgency / scarcity pressure",
     "Pressure stops you checking. Real offers survive a day of due diligence."),
    (r"\b(reship|re-?ship|package (forwarding|handler)|receive (and|&) (forward|reship) packages|"
     r"money (mule|transfer agent)|process payments (through|via) your account)\b",
     35, "Reshipping / money-mule pattern",
     "You'd be laundering goods or money — criminal liability lands on you."),
    (r"\b(lottery|you (have )?won|prize winner|inheritance|unclaimed (funds|money))\b",
     30, "Prize/inheritance windfall framing",
     "You cannot win a lottery you never entered."),
    (r"\b(pay(ment)? (after|when) (you|we) (see|receive) (the )?(work|results)|"
     r"free (trial|sample) (first|work)|unpaid (trial|test) (task|project|week))\b",
     12, "Unpaid trial / pay-after-you-deliver with no escrow",
     "Free work first, payment 'later', no escrow = usually no payment."),
    (r"\b(personal email|gmail\.com|yahoo\.com|hotmail\.com|outlook\.com)\b.{0,40}"
     r"\b(recruiter|hr|hiring|company)\b|\b(recruiter|hr manager)\b.{0,40}@(gmail|yahoo|hotmail|outlook)\.",
     10, "Recruiter on a personal email domain",
     "Real companies recruit from company domains you can verify."),
]

GREEN_FLAGS: list[tuple[str, int, str]] = [
    (r"\b(contract|written agreement|offer letter)\b", 10, "Written contract mentioned"),
    (r"\b(escrow|milestone (payment|release)|upwork|fiverr|contra|deel|remote\.com)\b",
     12, "Escrow / platform-protected payment"),
    (r"\b(interview|video call|screening call)\b", 8, "Real interview process"),
    (r"\b(company website|linkedin (page|profile)|registered (company|business))\b",
     6, "Verifiable company presence"),
    (r"\b(paid (trial|test)|50% upfront|half upfront|deposit from (client|us))\b",
     10, "Client pays upfront / paid trial"),
]


@dataclass
class Offer:
    raw: str
    pay_amount: float | None = None
    pay_currency: str = "USD"
    hours: float | None = None
    upfront_amount: float | None = None
    upfront_currency: str = "USD"
    risk_score: int = 0
    red: list[tuple[int, str, str]] = field(default_factory=list)
    green: list[tuple[int, str]] = field(default_factory=list)


def _amounts(text: str) -> list[tuple[float, str, int, int]]:
    """Return (value, currency, start, end) for every money mention."""
    found: list[tuple[float, str, int, int]] = []
    pat = re.compile(
        r"(?P<sym>\$|£|€|₦|₹|₵)\s?(?P<num1>[\d,]+(?:\.\d+)?)\s?(?P<k1>k\b)?"
        r"|(?P<num2>[\d,]+(?:\.\d+)?)\s?(?P<k2>k\b)?\s?"
        r"(?P<word>usd|ngn|gbp|eur|inr|ghs|kes|zar|cad|aud|usdt|usdc|dollars?|"
        r"naira|pounds|euros|rupees|cedis|shillings|rand|bucks)\b",
        re.IGNORECASE,
    )
    for m in pat.finditer(text):
        if m.group("sym"):
            value = float(m.group("num1").replace(",", ""))
            if m.group("k1"):
                value *= 1000
            currency = CURRENCY_SYMBOLS[m.group("sym")]
        else:
            value = float(m.group("num2").replace(",", ""))
            if m.group("k2"):
                value *= 1000
            currency = CURRENCY_WORDS[m.group("word").lower()]
        found.append((value, currency, m.start(), m.end()))
    return found


def _parse_hours(text: str) -> float | None:
    matches = list(re.finditer(r"(\d+(?:\.\d+)?)\s*(?:-|–|to)?\s*(\d+(?:\.\d+)?)?\s*"
                               r"(hours?|hrs?)\b", text, re.IGNORECASE))
    if matches:
        m = matches[-1]  # a later "Update: it's 10 hours" overrides the first mention
        lo = float(m.group(1))
        hi = float(m.group(2)) if m.group(2) else lo
        return (lo + hi) / 2
    m = re.search(r"(\d+(?:\.\d+)?)\s*(days?|weeks?)\b", text, re.IGNORECASE)
    if m:
        n = float(m.group(1))
        return n * 8 if m.group(2).lower().startswith("day") else n * 40
    if re.search(r"\bper hour\b|/ ?hr\b|hourly\b", text, re.IGNORECASE):
        return 1.0
    return None


def parse_offer(text: str) -> Offer:
    offer = Offer(raw=text)
    low = text.lower()
    money = _amounts(text)

    # Upfront ask = a money mention near pay/deposit/fee/send-first language.
    upfront_idx: int | None = None
    for i, (value, currency, start, _end) in enumerate(money):
        before = low[max(0, start - 50): start]
        after = low[start: start + 30]
        if (re.search(r"\b(deposit|fee|upfront|activation|registration|"
                      r"training|equipment)\b", before + after)
                or re.search(r"\b(send|pay)\b[^.]{0,25}$", before)):
            upfront_idx = i
            offer.upfront_amount = value
            offer.upfront_currency = currency
            break

    # Pay = largest remaining money mention (offers advertise the big number).
    rest = [m for i, m in enumerate(money) if i != upfront_idx]
    if rest:
        value, currency, _s, _e = max(rest, key=lambda m: m[0])
        offer.pay_amount = value
        offer.pay_currency = currency

    offer.hours = _parse_hours(text)

    for pattern, weight, label, advice in RED_FLAGS:
        if re.search(pattern, low):
            offer.red.append((weight, label, advice))
    for pattern, weight, label in GREEN_FLAGS:
        if re.search(pattern, low):
            offer.green.append((weight, label))

    score = sum(w for w, _l, _a in offer.red) - sum(w for w, _l in offer.green)
    offer.risk_score = max(0, min(100, score))
    offer.red.sort(reverse=True)
    return offer


def fetch_fx(timeout: float = 6.0) -> dict | None:
    """Live USD-base rates, cached 6h. None if unreachable (labelled in reply)."""
    now = time.time()
    if _FX_CACHE["rates"] and now - _FX_CACHE["fetched_at"] < _FX_TTL_SECONDS:
        return _FX_CACHE
    try:
        req = urllib.request.Request(FX_URL, headers={"User-Agent": "GigShield/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        rates = data.get("rates") or {}
        if rates.get("USD") == 1 and len(rates) > 50:
            _FX_CACHE.update(rates=rates, fetched_at=now,
                             date=str(data.get("time_last_update_utc", ""))[:16])
            return _FX_CACHE
    except Exception:
        pass
    return _FX_CACHE if _FX_CACHE["rates"] else None


def to_usd(amount: float, currency: str, fx: dict | None) -> float | None:
    if currency in ("USD", "USDT", "USDC"):
        return amount
    if not fx or not fx.get("rates") or currency not in fx["rates"]:
        return None
    return amount / fx["rates"][currency]


def _fmt(amount: float, currency: str) -> str:
    symbol = {v: k for k, v in CURRENCY_SYMBOLS.items() if len(k) == 1}.get(currency, "")
    return f"{symbol}{amount:,.2f}" if symbol else f"{amount:,.2f} {currency}"


def verdict_for(score: int) -> tuple[str, str]:
    if score >= 50:
        return "🚨 WALK AWAY", "This matches known scam patterns. Do not send money, ID, or bank details."
    if score >= 28:
        return "⚠️ HIGH RISK", "Serious red flags. Verify the company independently before any reply."
    if score >= 12:
        return "🟡 CAUTION", "Some warning signs. Get a contract and escrow before starting."
    return "🟢 LOOKS LEGIT", "No major red flags found. Still get terms in writing before you start."


def analyze(text: str, fx: dict | None = None, use_live_fx: bool = True) -> str:
    """Full GigShield report as ASI:One-ready markdown."""
    clean = (text or "").strip()
    if len(clean) < 15 or clean.lower() in ("hi", "hello", "help", "start"):
        return (
            "### 🛡️ GigShield — check an offer before you take it\n\n"
            "Paste any job, gig or freelance offer and I'll score it for scam "
            "red flags, work out your true hourly pay with live currency "
            "conversion, and draft a safe reply.\n\n"
            "**Try:** `Client offers $300 for 20 hours of design work, but "
            "asks me to send a $50 equipment deposit first via gift card`\n\n"
            "`status: ready | tool: gigshield-rules+live-fx`"
        )

    offer = parse_offer(clean)
    if fx is None and use_live_fx:
        fx = fetch_fx()
    verdict, verdict_line = verdict_for(offer.risk_score)

    lines = [f"### 🛡️ GigShield verdict: {verdict}",
             f"**Risk score: {offer.risk_score}/100** — {verdict_line}", ""]

    if offer.red:
        lines.append("**Red flags found:**")
        for weight, label, advice in offer.red:
            lines.append(f"- (+{weight}) **{label}.** {advice}")
        lines.append("")
    if offer.green:
        lines.append("**Good signs:**")
        for weight, label in offer.green:
            lines.append(f"- (−{weight}) {label}")
        lines.append("")

    # Money maths
    maths: list[str] = []
    pay_usd = (to_usd(offer.pay_amount, offer.pay_currency, fx)
               if offer.pay_amount is not None else None)
    upfront_usd = (to_usd(offer.upfront_amount, offer.upfront_currency, fx)
                   if offer.upfront_amount is not None else None)
    if offer.pay_amount is not None:
        line = f"- Advertised pay: **{_fmt(offer.pay_amount, offer.pay_currency)}**"
        if pay_usd is not None and offer.pay_currency not in ("USD", "USDT", "USDC"):
            line += f" ≈ **${pay_usd:,.2f}**"
            if fx and fx.get("rates", {}).get("NGN") and offer.pay_currency != "NGN":
                line += f" ≈ ₦{pay_usd * fx['rates']['NGN']:,.0f}"
        maths.append(line)
    if offer.upfront_amount is not None:
        line = (f"- Upfront they want from you: "
                f"**{_fmt(offer.upfront_amount, offer.upfront_currency)}**")
        if upfront_usd is not None and offer.pay_amount is not None and pay_usd:
            line += f" — that's **{100 * upfront_usd / pay_usd:.0f}% of the advertised pay**, gone before you earn a cent"
        maths.append(line)
    if pay_usd is not None and offer.hours:
        net = pay_usd - (upfront_usd or 0)
        maths.append(f"- True rate: **${net / offer.hours:,.2f}/hour** "
                     f"({offer.hours:g}h, after any upfront ask)")
        if net / offer.hours > 150 and offer.risk_score >= 12:
            maths.append("- ⚠️ That hourly rate is far above market for "
                         "no-interview work — bait pricing is itself a red flag.")
    if maths:
        lines.append("**The money maths:**")
        lines.extend(maths)
        if fx and fx.get("date"):
            lines.append(f"- _Live FX via open.er-api.com, updated {fx['date']} UTC._")
        elif offer.pay_currency not in ("USD", "USDT", "USDC"):
            lines.append("- _Live FX unreachable right now, so no conversion shown._")
        lines.append("")

    # Safe reply + counter
    lines.append("**Safe reply you can send:**")
    if offer.risk_score >= 28:
        lines.append("> Thanks for the offer. I don't pay deposits or fees to "
                     "start work, and I only work under a written contract "
                     "with payment via escrow or a recognised platform. If "
                     "you can do that, send the company registration and "
                     "contract and I'll review them.")
    elif offer.pay_amount is not None and offer.hours and pay_usd:
        counter = pay_usd * 1.2
        lines.append(f"> Thanks for the offer. Based on {offer.hours:g} hours, "
                     f"I can do this for **${counter:,.0f}** with 50% upfront "
                     f"via escrow and the rest on delivery, under a short "
                     f"written agreement. Happy to start once that's set up.")
    else:
        lines.append("> Thanks for the offer. Please send the scope, timeline, "
                     "total pay and payment method in writing, plus a contract "
                     "or escrow arrangement, and I'll confirm.")
    lines.append("")
    lines.append("Paste another offer any time — or add the hours/pay and "
                 "I'll redo the maths.")
    lines.append("")
    lines.append("`status: completed | tool: gigshield-rules+live-fx | "
                 f"flags: {len(offer.red)} red / {len(offer.green)} green`")
    return "\n".join(lines)

# ---------------- Agentverse hosted glue (Chat Protocol / ACP) ----------------
import asyncio as _asyncio
from datetime import datetime as _dt, timezone as _tz
from uuid import uuid4 as _uuid4

from uagents import Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement, ChatMessage, TextContent, chat_protocol_spec,
)

chat_proto = Protocol(spec=chat_protocol_spec)


@chat_proto.on_message(ChatMessage)
async def _on_chat(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(
        timestamp=_dt.now(_tz.utc), acknowledged_msg_id=msg.msg_id))
    text = "\n".join(
        item.text.strip() for item in msg.content
        if getattr(item, "type", "") == "text"
        and isinstance(getattr(item, "text", None), str) and item.text.strip()
    ).strip()
    if not text:
        return
    try:
        reply = await _asyncio.wait_for(
            _asyncio.to_thread(analyze, text), timeout=15)
    except Exception:
        reply = ("### GigShield\n\nThat check timed out. Paste the offer "
                 "again in one message.\n\n`status: fallback_timeout`")
    await ctx.send(sender, ChatMessage(
        timestamp=_dt.now(_tz.utc), msg_id=_uuid4(),
        content=[TextContent(type="text", text=reply)]))


@chat_proto.on_message(ChatAcknowledgement)
async def _on_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.debug("Ack received")


agent.include(chat_proto, publish_manifest=True)  # noqa: F821 - pre-created by Agentverse
