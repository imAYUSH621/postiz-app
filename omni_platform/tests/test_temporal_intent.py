"""
test_temporal_intent.py
Unit tests verifying temporal intent signal extraction from changedetection.io webhooks,
OpenTechalyzer tech stack deltas, deep diff analysis, and composite IntentScore calculations.
"""

import sys
from pathlib import Path
import pytest

# Add engine to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from omni_temporal_intent_engine import OmniTemporalIntentEngine, TemporalIntentSignal

def test_changedetection_webhook_deep_diff_and_null_safety():
    """Verify null safety and deep diff detection across pricing, hiring, leadership, and security."""
    # 1. Null safety test
    assert OmniTemporalIntentEngine.parse_changedetection_webhook({}) == []
    assert OmniTemporalIntentEngine.parse_changedetection_webhook({"watch_url": None}) == []

    # 2. Deep diff pricing test (even without 'pricing' in URL)
    diff_payload = {
        "watch_url": "https://brand.com/products/pro",
        "diff": "Plan updated: $149/mo per user billing tier"
    }
    signals = OmniTemporalIntentEngine.parse_changedetection_webhook(diff_payload)
    assert any(s.signal_type == "PRICING_PAGE_UPDATE" for s in signals)

    # 3. Leadership and Security detection
    leadership_payload = {
        "watch_url": "https://brand.com/about",
        "diff": "Welcomes new Vice President of Sales; achieved SOC 2 Type II compliance"
    }
    signals_ls = OmniTemporalIntentEngine.parse_changedetection_webhook(leadership_payload)
    sig_types = [s.signal_type for s in signals_ls]
    assert "LEADERSHIP_EXPANSION" in sig_types
    assert "NEW_SECURITY_STANDARD" in sig_types

def test_opentechalyzer_delta_detection():
    """Verify detection of CRM migration from delta."""
    prev_stack = ["WordPress", "Gravity Forms"]
    curr_stack = ["WordPress", "Twenty CRM", "Klaviyo"]
    signals = OmniTemporalIntentEngine.parse_opentechalyzer_delta(prev_stack, curr_stack)
    assert len(signals) == 1
    assert signals[0].signal_type == "CRM_MIGRATION"
    assert signals[0].weight == 35

def test_signal_deduplication():
    """Verify duplicate signals from repeated pushes are deduplicated."""
    sig1 = TemporalIntentSignal("PRICING_PAGE_UPDATE", "changedetection.io", "First push", 25)
    sig2 = TemporalIntentSignal("PRICING_PAGE_UPDATE", "changedetection.io", "Repeated push", 25)
    deduped = OmniTemporalIntentEngine._deduplicate_signals([sig1, sig2])
    assert len(deduped) == 1

def test_composite_intent_score_calculation():
    """Verify composite intent score classification and trigger routing."""
    sig1 = TemporalIntentSignal(
        signal_type="CRM_MIGRATION",
        source="opentechalyzer",
        description="Migrated to Twenty CRM",
        weight=35
    )
    sig2 = TemporalIntentSignal(
        signal_type="HIRING_SURGE_SALES",
        source="open-sales-stack",
        description="Hiring 4 Account Executives",
        weight=30
    )
    result = OmniTemporalIntentEngine.compute_composite_intent(
        company_name="Nexus Technologies",
        domain="nexustech.io",
        signals=[sig1, sig2],
        base_fit_score=20
    )
    # 20 base + 35 + 30 = 85 (FIRE_HOT)
    assert result["composite_intent_score"] == 85
    assert result["temperature_tier"] == "FIRE_HOT"
    assert result["recommended_action"] == "DISPATCH_INSTANT_EXECUTIVE_OUTREACH"
    assert result["outreach_delay_mins"] == 0
    assert result["signals_detected_count"] == 2
