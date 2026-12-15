"""GigShield tests — offline, deterministic (FX injected). Run: python3 -m pytest tests/ -q
or plain: python3 tests/test_gigshield.py"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from gigshield import analyze, parse_offer, verdict_for  # noqa: E402
import agent as agent_mod  # noqa: E402

FX = {"rates": {"USD": 1, "NGN": 1450.0, "GBP": 0.78, "EUR": 0.93},
      "fetched_at": 0, "date": "14 Dec 2026 00:02"}

SCAM = ("Client offers $300 for 20 hours of design work but asks me to send "
        "a $50 equipment deposit first via gift card, no interview needed, "
        "contact on Telegram only, act now limited spots")
LEGIT = ("Agency offers $600 for 15 hours, written contract, milestone "
         "payment via escrow on Upwork, video interview Thursday, "
         "company website and LinkedIn page provided")
NAIRA = "₦150,000 for 10 hours of tutoring, contract provided, interview first"


def test_scam_scores_walk_away():
    offer = parse_offer(SCAM)
    assert offer.pay_amount == 300 and offer.upfront_amount == 50
    assert offer.hours == 20
    assert offer.risk_score >= 50, offer.risk_score
    assert "WALK AWAY" in verdict_for(offer.risk_score)[0]


def test_legit_scores_low():
    offer = parse_offer(LEGIT)
    assert offer.risk_score <= 11, offer.risk_score
    assert offer.green, "expected green flags"


def test_money_maths_and_fx():
    out = analyze(SCAM, fx=FX)
    assert "$12.50/hour" in out  # (300-50)/20
    assert "17% of the advertised pay" in out
    out2 = analyze(NAIRA, fx=FX)
    assert "$103.45" in out2  # 150000/1450


def test_help_and_empty():
    assert "Try:" in analyze("hi", fx=FX)
    assert "Try:" in analyze("", fx=FX)


def test_no_fx_is_labelled_not_invented():
    out = analyze(NAIRA, fx=None, use_live_fx=False)
    assert "Live FX unreachable" in out
    assert "$103" not in out


def test_agent_handler_and_followup():
    reply = asyncio.run(agent_mod.handle_user_query(
        SCAM, sender="tester-1", track_usage=False))
    assert "WALK AWAY" in reply
    follow = asyncio.run(agent_mod.handle_user_query(
        "actually it's 10 hours", sender="tester-1", track_usage=False))
    assert "$25.00/hour" in follow  # (300-50)/10 after follow-up


def test_sla_guard_fallback():
    async def slow(_text):
        await asyncio.sleep(2)
        return "late"
    reply = asyncio.run(agent_mod.handle_user_query(
        SCAM, sender="tester-2", sla_seconds=0.1, worker=slow,
        track_usage=False))
    assert "fallback_timeout" in reply


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn()
            print(f"PASS {name}")
    print("ALL TESTS PASSED")
