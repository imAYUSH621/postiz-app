"""
test_outreach_engine.py
Verifies deterministic client outreach engine across all 6 core test verticals.
Tests algorithmic friction audits, tri-factor copy synthesis, and objection handlers.
"""

import sys
from pathlib import Path
import pytest

# Add engine to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from omni_outreach_engine import OmniOutreachEngine

def test_friction_audit_generation():
    """Verify friction audit generates correct leak math and ROI."""
    audit = OmniOutreachEngine.run_friction_audit(
        vertical_key="healthcare_clinics",
        company_name="Apex Dental Care",
        domain="apexdental.com",
        response_lag_minutes=95
    )
    assert audit["target_company"] == "Apex Dental Care"
    assert audit["detected_response_lag_minutes"] == 95
    assert audit["estimated_monthly_leak_usd"] == 6500
    assert audit["estimated_annual_leak_usd"] == 78000
    assert audit["expected_roi_multiplier"] >= 6.0

def test_tri_factor_outreach_synthesis():
    """Verify synthesis across Email, WhatsApp, and LinkedIn."""
    outreach = OmniOutreachEngine.synthesize_tri_factor_outreach(
        prospect_name="Elena Rostova",
        prospect_email="elena@meridianrealty.com",
        prospect_phone="+1 312 555 9812",
        company_name="Meridian Realty Group",
        domain="meridianrealty.com",
        vertical_key="real_estate",
        response_lag_minutes=45
    )
    # Assert email payload
    assert "Elena" in outreach["cold_email"]["body"]
    assert "meridianrealty.com" in outreach["cold_email"]["body"]
    assert "45 minutes" in outreach["cold_email"]["body"]
    
    # Assert WhatsApp payload
    assert outreach["whatsapp"]["recipient"] == "13125559812"
    assert "OmniWorkflow" in outreach["whatsapp"]["message"]
    
    # Assert LinkedIn note
    assert "Elena" in outreach["linkedin"]["connection_note"]

def test_objection_handling_pricing():
    """Verify pricing objection rebuttal delivers ROI proof."""
    res = OmniOutreachEngine.handle_prospect_objection("This is too expensive for our budget", "ecommerce_d2c")
    assert res["intent"] == "PRICING_OBJECTION"
    assert "$999/mo" in res["rebuttal"]
    assert "30 days" in res["rebuttal"]
    assert "calendly.com" in res["rebuttal"]

def test_objection_handling_zapier():
    """Verify DIY / Zapier competitor rebuttal."""
    res = OmniOutreachEngine.handle_prospect_objection("We can just build this on Zapier or hire an intern", "ca_cpa_practice")
    assert res["intent"] == "COMPETITOR_OR_DIY_OBJECTION"
    assert "Zapier" in res["rebuttal"]
    assert "WhatsApp" in res["rebuttal"]

def test_funnel_economics_calculation():
    """Verify mathematical consistency of the 30-day conversion funnel."""
    funnel = OmniOutreachEngine.project_funnel_economics(2000)
    assert funnel["total_harvested_prospects"] == 2000
    assert funnel["delivered_touches"] == 1960
    assert funnel["engaged_replies"] > 0
    assert funnel["booked_discovery_calls"] > 0
    assert funnel["closed_retainer_clients"] >= 5
    assert funnel["new_monthly_recurring_revenue_usd"] > 0
    assert funnel["projected_annual_runrate_usd"] == funnel["new_monthly_recurring_revenue_usd"] * 12
