"""
test_twenty_crm_adapter.py
Comprehensive unit tests verifying Twenty CRM bidirectional mapping, webhook verification,
GraphQL mutation formatting, budget parsing, and multi-vertical Opportunity adapters.
"""

import sys
import hmac
import hashlib
from pathlib import Path
import pytest

# Add engine to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
from omni_twenty_crm_adapter import TwentyCRMAdapter, TwentyCRMError

def test_map_lead_to_twenty_person():
    """Verify person schema mapping with phone normalization and name splitting."""
    adapter = TwentyCRMAdapter()
    lead = {
        "prospect_name": "Sarah Connor",
        "prospect_email": "sconnor@cyberdyne.com",
        "prospect_phone": "+1 (555) 019-2831",
        "job_title": "CTO",
        "city": "Los Angeles"
    }
    person = adapter.map_lead_to_twenty_person(lead)
    assert person["name"]["firstName"] == "Sarah"
    assert person["name"]["lastName"] == "Connor"
    assert person["emails"]["primaryEmail"] == "sconnor@cyberdyne.com"
    assert person["phones"]["primaryPhoneNumber"] == "+15550192831"
    assert person["jobTitle"] == "CTO"

def test_map_company_to_twenty_company():
    """Verify company mapping with null-safe employee count."""
    adapter = TwentyCRMAdapter()
    company = {
        "name": "Cyberdyne Systems",
        "domain": "cyberdyne.com",
        "employee_count": None,
        "city": "Sunnyvale"
    }
    comp = adapter.map_company_to_twenty_company(company)
    assert comp["name"] == "Cyberdyne Systems"
    assert comp["domainName"] == "cyberdyne.com"
    assert comp["employees"] == 25  # Default fallback
    assert comp["xLink"]["primaryLinkUrl"] == "https://cyberdyne.com"

def test_map_task_and_note():
    """Verify task and note mapping."""
    adapter = TwentyCRMAdapter()
    task = adapter.map_task({
        "title": "Follow up with CFO",
        "status": "TODO"
    })
    assert task["title"] == "Follow up with CFO"
    assert task["status"] == "TODO"

    note = adapter.map_note({
        "title": "Discovery Call Notes",
        "body": "Client needs 60-second real estate lead qualifier"
    })
    assert note["title"] == "Discovery Call Notes"
    assert "real estate" in note["body"]

def test_map_ecom_cart_to_twenty_deal():
    """Verify e-commerce cart abandonment is mapped to an Opportunity."""
    adapter = TwentyCRMAdapter()
    cart = {
        "total_price": "349.99",
        "currency": "USD",
        "customer": {"first_name": "Devon"},
        "twenty_person_id": "per_123"
    }
    deal = adapter.map_ecom_cart_to_twenty_deal(cart)
    assert "D2C Recovery - Devon" in deal["name"]
    assert deal["amount"]["amountMicros"] == 349990000
    assert deal["amount"]["currencyCode"] == "USD"
    assert deal["stage"] == "ABANDONED_CART_PENDING_WHATSAPP"

def test_map_real_estate_tour_budget_parsing():
    """Verify budget parsing handles $1.5M, $500K, and formatted dollar strings."""
    adapter = TwentyCRMAdapter()
    
    # 1. Test Millions notation
    deal_m = adapter.map_real_estate_tour_to_twenty_deal({
        "name": "David",
        "budget": "$2.5M"
    })
    assert deal_m["amount"]["amountMicros"] == 2500000000000

    # 2. Test Thousands notation
    deal_k = adapter.map_real_estate_tour_to_twenty_deal({
        "name": "Sarah",
        "budget": "$750K"
    })
    assert deal_k["amount"]["amountMicros"] == 750000000000

    # 3. Test Formatted decimal string
    deal_dec = adapter.map_real_estate_tour_to_twenty_deal({
        "name": "Marcus",
        "budget": "$1,500,000.00"
    })
    assert deal_dec["amount"]["amountMicros"] == 1500000000000

def test_map_clinic_patient_to_twenty_record():
    """Verify clinic chair appointment mapping."""
    adapter = TwentyCRMAdapter()
    record = adapter.map_clinic_patient_to_twenty_record({
        "appointment": {
            "id": "APT-9921",
            "patient_name": "Dr. Vance"
        }
    })
    assert "APT-9921" in record["name"]
    assert record["stage"] == "WHATSAPP_CONFIRMED_NO_SHOW_SHIELD"

def test_graphql_mutation_builders():
    """Verify GraphQL mutation structures."""
    adapter = TwentyCRMAdapter()
    person_gql = adapter.build_create_person_graphql({"name": {"firstName": "A", "lastName": "B"}})
    assert "mutation CreatePerson" in person_gql["query"]
    assert person_gql["variables"]["input"]["name"]["firstName"] == "A"

    opp_gql = adapter.build_create_opportunity_graphql({"name": "Test Deal"})
    assert "mutation CreateOpportunity" in opp_gql["query"]

def test_webhook_hmac_signature_verification():
    """Verify constant-time HMAC SHA256 signature verification."""
    secret = "test_webhook_secret_key"
    payload = b'{"eventName":"opportunity.stage_changed","record":{"id":"123"}}'
    valid_sig = hmac.new(secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()

    assert TwentyCRMAdapter.verify_webhook_signature(payload, valid_sig, secret) is True
    assert TwentyCRMAdapter.verify_webhook_signature(payload, "invalid_signature", secret) is False

def test_parse_twenty_event_to_omni_action():
    """Verify event routing for closed deals, cart abandonments, and completed tasks."""
    adapter = TwentyCRMAdapter()
    
    # 1. Closed won
    action1 = adapter.parse_twenty_event_to_omni_action({
        "eventName": "opportunity.stage_changed",
        "record": {"id": "opp_881", "stage": "CLOSED_WON", "amount": {"amountMicros": 1499000000}}
    })
    assert action1["action"] == "TRIGGER_CLIENT_ONBOARDING_AND_INVOICE"

    # 2. Task completed
    action2 = adapter.parse_twenty_event_to_omni_action({
        "eventName": "task.completed",
        "record": {"id": "task_102"}
    })
    assert action2["action"] == "TRIGGER_POST_DISCOVERY_PROPOSAL"
    assert action2["workflow"] == "agent_06_autonomous_b2b_rfp_proposal_engine"
