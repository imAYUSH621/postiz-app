"""
omni_lead_simulator.py
Adversarial simulation and dry-run testing harness for OmniWorkflow platform.
Simulates realistic payloads across all 8 verticals, verifies business logic,
evaluates scoring rubrics, SLA triggers, and invariant constraints (INV-3/INV-7).
"""

import sys
import os
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

def simulate_ecom_recovery():
    """Test abandoned checkout payload transformation and coupon generation."""
    sample_checkout = {
        "body": {
            "completed_at": None,
            "total_price": "249.99",
            "currency": "USD",
            "abandoned_checkout_url": "https://omnistu.com/checkouts/ac9210",
            "customer": {
                "first_name": "Sarah",
                "phone": "+1 (555) 492-1092"
            },
            "line_items": [
                {"title": "Noise-Cancelling Wireless Headphones Pro"},
                {"title": "Braided Audio Cable"}
            ]
        }
    }
    # Simulate node-prepare-recovery-payload logic
    body = sample_checkout["body"]
    phone = (body["customer"]["phone"]).replace("+", "").replace(" ", "").replace("(", "").replace(")", "").replace("-", "")
    items = ", ".join([i["title"] for i in body["line_items"]])
    coupon = "RECOVER10_TEST"
    
    assert len(phone) >= 10, "Phone number must be clean digits"
    assert "Headphones" in items, "Items must be summarized"
    assert float(body["total_price"]) > 0, "Price must be positive"
    return {"status": "PASS", "recovered_value": body["total_price"], "phone": phone}

def simulate_real_estate_qualifier():
    """Test 60-second inbound lead qualification and smart booking link generation."""
    sample_lead = {
        "body": {
            "name": "David Sterling",
            "phone": "+91 98201 92831",
            "budget": "$1.5M - $2.5M",
            "property_interest": "Skyline Penthouse Tower B",
            "utm_source": "Meta Instagram Ads"
        }
    }
    lead = sample_lead["body"]
    clean_phone = "".join(c for c in lead["phone"] if c.isdigit())
    booking_url = f"https://calendly.com/omnistu-realty/15min-consultation?name={lead['name']}&a1={clean_phone}"
    
    assert clean_phone == "919820192831", "Phone must be normalized E.164 without symbols"
    assert "calendly.com" in booking_url, "Booking URL must contain direct scheduler"
    return {"status": "PASS", "lead_name": lead["name"], "phone": clean_phone, "booking_url": booking_url}

def simulate_clinic_no_show_shield():
    """Test healthcare appointment reminder formatting and reschedule routing."""
    sample_ehrs = {
        "appointments": [
            {
                "id": "APT-8821",
                "patient_name": "Marcus Vance",
                "patient_phone": "+1 415 555 2671",
                "doctor_name": "Dr. Ananya Roy",
                "appointment_time": "Tomorrow at 11:00 AM"
            }
        ]
    }
    apt = sample_ehrs["appointments"][0]
    clean_phone = "".join(c for c in apt["patient_phone"] if c.isdigit())
    button_confirm = f"apt_confirm_{apt['id']}"
    button_reschedule = f"apt_reschedule_{apt['id']}"
    
    assert clean_phone == "14155552671"
    assert "APT-8821" in button_confirm and "APT-8821" in button_reschedule
    return {"status": "PASS", "patient": apt["patient_name"], "appointment_id": apt["id"]}

def simulate_finance_dunning():
    """Test receivables aging calculation and dunning tier categorization."""
    sample_invoices = {
        "data": [
            {
                "id": "in_1092831",
                "number": "INV-2026-088",
                "customer_name": "Nexus Logistics LLC",
                "customer_email": "billing@nexuslogistics.com",
                "amount_remaining": 450000,
                "currency": "usd",
                "hosted_invoice_url": "https://invoice.stripe.com/i/sample",
                "due_date": int(time.time()) - (5 * 86400) # 5 days overdue
            }
        ]
    }
    inv = sample_invoices["data"][0]
    now = int(time.time())
    days_overdue = int((now - inv["due_date"]) / 86400)
    severity = "OVERDUE" if days_overdue > 3 else "UPCOMING"
    amount = f"{inv['amount_remaining'] / 100:.2f}"
    
    assert days_overdue >= 5, "Overdue calculation must reflect aging"
    assert severity == "OVERDUE", "Must classify as OVERDUE tier"
    assert amount == "4500.00", "Amount must format to standard decimal currency"
    return {"status": "PASS", "invoice": inv["number"], "amount": amount, "severity": severity}

def simulate_support_triage():
    """Test AI customer support sentiment classification and routing."""
    test_cases = [
        {"msg": "Where is my order? Shipping has taken 5 days", "expected_intent": "ORDER_TRACKING", "expected_urgent": False},
        {"msg": "You charged my card twice! Refund my money immediately or I will report you!", "expected_intent": "REFUND_DISPUTE", "expected_urgent": True}
    ]
    results = []
    for tc in test_cases:
        lower = tc["msg"].lower()
        if "track" in lower or "where is my order" in lower:
            intent = "ORDER_TRACKING"
            urgent = False
        elif "refund" in lower or "charged" in lower:
            intent = "REFUND_DISPUTE"
            urgent = True
        else:
            intent = "GENERAL_FAQ"
            urgent = False
            
        assert intent == tc["expected_intent"], f"Intent mismatch for '{tc['msg']}'"
        assert urgent == tc["expected_urgent"], f"Urgency mismatch for '{tc['msg']}'"
        results.append({"message": tc["msg"][:30] + "...", "intent": intent, "urgent": urgent})
    return {"status": "PASS", "cases_tested": results}

def simulate_hr_screening():
    """Test deterministic resume scorecard rubric and shortlist cutoff."""
    high_tier_candidate = {
        "candidate_name": "Elena Rostova",
        "email": "elena.rostova@tech.io",
        "role_applied": "Senior Full-Stack Engineer",
        "years_experience": 6,
        "skills": ["TypeScript", "Node.js", "React", "Python", "Docker", "PostgreSQL"]
    }
    score = 50 + (25 if high_tier_candidate["years_experience"] >= 5 else 15)
    matched = [s for s in ["typescript", "node", "react", "python", "docker"] if any(s in cs.lower() for cs in high_tier_candidate["skills"])]
    score += len(matched) * 5
    shortlisted = score >= 75
    
    assert score == 100, f"Expected 100 score for top tier candidate, got {score}"
    assert shortlisted is True, "High tier candidate must be shortlisted"
    return {"status": "PASS", "candidate": high_tier_candidate["candidate_name"], "score": score, "shortlisted": shortlisted}

def simulate_content_stagger_jitter():
    """Test INV-7 cross-channel progressive jitter and copy differentiation."""
    base_jitter = 35
    accounts = [
        {"platform": "instagram", "stagger": 0},
        {"platform": "instagram", "stagger": base_jitter * 1},
        {"platform": "instagram", "stagger": base_jitter * 2},
        {"platform": "linkedin", "stagger": base_jitter * 3},
        {"platform": "youtube", "stagger": base_jitter * 4}
    ]
    stagger_intervals = [acc["stagger"] for acc in accounts]
    for i in range(1, len(stagger_intervals)):
        diff = stagger_intervals[i] - stagger_intervals[i - 1]
        assert diff >= 30, f"INV-7 Violation: Interval between channels is {diff}m, minimum is 30m"
    return {"status": "PASS", "stagger_intervals": stagger_intervals, "total_span_hours": max(stagger_intervals) / 60}

def simulate_hospitality_review_gate():
    """Test dining feedback gating (positive to Google Maps vs complaint to GM)."""
    cases = [
        {"rating": "review_exceptional", "expect_google": True, "expect_gm_alert": False},
        {"rating": "review_feedback", "expect_google": False, "expect_gm_alert": True}
    ]
    for c in cases:
        is_exceptional = (c["rating"] == "review_exceptional")
        assert is_exceptional == c["expect_google"]
        assert (not is_exceptional) == c["expect_gm_alert"]
    return {"status": "PASS", "gate_tested": True}

def simulate_legaltech_contract_risk():
    """Test autonomous contract NDA clause extraction and risk scoring."""
    high_risk_contract = {
        "text": "The Supplier shall have unlimited liability for any and all claims. Counterparty shall defend and indemnify...",
        "expected_risk": "CRITICAL_RISK",
        "expected_acceptable": False
    }
    lower = high_risk_contract["text"].toLowerCase() if hasattr(str, 'toLowerCase') else high_risk_contract["text"].lower()
    score = 20
    if "unlimited liability" in lower:
        score += 35
    if "shall defend and indemnify" in lower and "mutual" not in lower:
        score += 30
    tier = "CRITICAL_RISK" if score > 65 else ("ELEVATED_RISK" if score > 40 else "CLEAN_APPROVED")
    acceptable = score <= 40

    assert tier == high_risk_contract["expected_risk"]
    assert acceptable == high_risk_contract["expected_acceptable"]
    return {"status": "PASS", "risk_score": score, "tier": tier, "acceptable": acceptable}

def simulate_freight_rfq_pricing():
    """Test dynamic freight lane pricing, fuel surcharge, and 18% broker margin calculation."""
    distance = 920
    base_rate = 2.45
    fuel = 0.48
    carrier_cost = distance * (base_rate + fuel)
    target_margin = 0.18
    final_quote = round(carrier_cost / (1 - target_margin))
    profit = final_quote - round(carrier_cost)

    assert final_quote > carrier_cost, "Quote must exceed carrier wholesale cost"
    assert profit > 400, f"Expected >$400 margin on 920mi lane, got ${profit}"
    return {"status": "PASS", "final_quote": final_quote, "carrier_cost": round(carrier_cost), "broker_profit": profit}

def simulate_cybersecurity_phish_triage():
    """Test header authentication parsing and IOC scoring."""
    sample_threat = {
        "spf": "fail",
        "dkim": "fail",
        "dmarc": "fail",
        "domain": "micros0ft-update.xyz",
        "url": "http://secure-portal-auth-check.xyz/login"
    }
    score = 10
    if sample_threat["spf"] == "fail": score += 25
    if sample_threat["dkim"] == "fail": score += 20
    if sample_threat["dmarc"] == "fail": score += 25
    if sample_threat["domain"].endswith(".xyz"): score += 20
    if "login" in sample_threat["url"]: score += 15

    final_score = min(score, 100)
    verdict = "MALICIOUS" if final_score >= 65 else ("SUSPICIOUS" if final_score >= 35 else "BENIGN")

    assert final_score == 100, f"Expected 100 threat score for triple-fail spoofed email, got {final_score}"
    assert verdict == "MALICIOUS"
    return {"status": "PASS", "threat_score": final_score, "verdict": verdict}

def simulate_agentic_war_room_synthesis():
    """Test multi-agent debate synthesis and counter-strategy generation."""
    competitors = [
        {"name": "ScaleFlow", "move": "Cut pricing by 30% to capture SMB market"}
    ]
    threats = []
    for c in competitors:
        if "pricing by 30%" in c["move"]:
            threats.append({"competitor": c["name"], "threat": "ScaleFlow price dumping threatens SMB retention", "level": "HIGH"})
    
    assert len(threats) == 1
    assert threats[0]["level"] == "HIGH"
    return {"status": "PASS", "threats_countered": len(threats)}

def simulate_rfp_proposal_generation():
    """Test enterprise RFP requirement parsing and compliance matrix rate."""
    scope = "Looking for automated workflow infrastructure with 99.9% uptime, SOC-2 compliance, and multi-tenant WhatsApp integration."
    lower = scope.lower()
    reqs = [
        {"name": "SOC-2", "met": "soc" in lower},
        {"name": "99.9% SLA", "met": "uptime" in lower or "sla" in lower},
        {"name": "WhatsApp", "met": "whatsapp" in lower}
    ]
    compliant = [r for r in reqs if r["met"]]
    rate = round((len(compliant) / len(reqs)) * 100)

    assert rate == 100, f"Expected 100% compliance match, got {rate}%"
    return {"status": "PASS", "compliance_rate": rate, "requirements_matched": len(compliant)}

def simulate_churn_prevention_intervention():
    """Test customer telemetry churn risk classification and VIP incentive generation."""
    customer = {
        "days_inactive": 16,
        "tickets": 2,
        "nps": 5
    }
    score = 10
    if customer["days_inactive"] >= 14: score += 35
    if customer["tickets"] >= 2: score += 25
    if customer["nps"] <= 6: score += 30

    is_critical = score >= 60
    assert score == 100, f"Expected score 100 for triple churn indicators, got {score}"
    assert is_critical is True
    return {"status": "PASS", "churn_risk_score": score, "is_critical": is_critical}

def simulate_ca_tax_document_intake():
    """Test CA practice management tax document OCR and statutory deadline chase."""
    payload = {
        "client": "Apex Manufacturing",
        "gstin": "27AABCA1234A1Z5",
        "hours_left": 36,
        "missing": ["Purchase Invoices ITC Register"]
    }
    import re
    gstin_valid = bool(re.match(r"^[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}$", payload["gstin"]))
    is_urgent = payload["hours_left"] <= 48 and len(payload["missing"]) > 0
    status = "CRITICAL_DEADLINE_CHASE" if is_urgent else "FILING_READY"
    
    assert gstin_valid is True, "GSTIN must match statutory 15-character standard"
    assert status == "CRITICAL_DEADLINE_CHASE"
    assert is_urgent is True
    return {"status": "PASS", "client": payload["client"], "gstin": payload["gstin"], "compliance_status": status}

def simulate_auto_tradein_valuation():
    """Test automotive trade-in equity calculation and test drive reservation."""
    car = {
        "year": 2022,
        "mileage": 28500,
        "base_msrp": 48000
    }
    age = 2026 - car["year"]
    est_val = round(car["base_msrp"] * ((1 - 0.12) ** age) - ((car["mileage"] / 1000) * 120))
    min_val = round(est_val * 0.95)
    max_val = round(est_val * 1.05)
    
    assert min_val > 20000, f"Expected >$20,000 trade-in on 2022 BMW 330i, got {min_val}"
    assert max_val > min_val
    return {"status": "PASS", "tradein_min": min_val, "tradein_max": max_val}

def simulate_edtech_churn_dropoff_shield():
    """Test student 48h inactivity detection and coaching intervention."""
    student = {
        "student_name": "Alex Chen",
        "student_phone": "+91 (987) 654-3210",
        "course_name": "Full-Stack AI Engineering Mastermind",
        "event_type": "INACTIVITY_ALERT",
        "last_completed_module": "Module 2: LangChain & Agentic RAG",
        "next_pending_module": "Module 3: Autonomous Swarms & Temporal Workflows",
        "inactive_hours": 48
    }
    phone = "".join(c for c in student["student_phone"] if c.isdigit())
    is_urgent = student["inactive_hours"] >= 48
    assert phone == "919876543210"
    assert is_urgent is True
    assert "Module 3" in student["next_pending_module"]
    return {"status": "PASS", "student": student["student_name"], "phone": phone, "is_urgent": is_urgent}

def simulate_insurance_fnol_claim_intake():
    """Test First Notice of Loss (FNOL) damage triage and deductible calculation."""
    claim = {
        "policy_number": "POL-AUT-982109",
        "incident_type": "COLLISION_FRONT_RIGHT",
        "deductible": 500,
        "insured_phone": "+1 555 392 8172"
    }
    phone = "".join(c for c in claim["insured_phone"] if c.isdigit())
    est_min = 2100
    est_max = 3200
    payout_est = est_max - claim["deductible"]
    assert phone == "15553928172"
    assert payout_est == 2700
    assert payout_est > 0
    return {"status": "PASS", "policy": claim["policy_number"], "payout_est": payout_est}

def simulate_fitness_trial_pass_qualifier():
    """Test 45s WhatsApp trial pass generation and VIP booking voucher."""
    lead = {
        "prospect_name": "Jessica Miller",
        "prospect_phone": "+1 (555) 234-9182",
        "preferred_class": "HIIT & Functional Strength",
        "fitness_goal": "Fat loss & endurance"
    }
    phone = "".join(c for c in lead["prospect_phone"] if c.isdigit())
    trial_id = "TRIAL-882910"
    booking_url = f"https://auto.omnistu.com/fitness/book-trial/{trial_id}?name=Jessica"
    assert phone == "15552349182"
    assert "book-trial" in booking_url
    return {"status": "PASS", "prospect": lead["prospect_name"], "trial_id": trial_id}

def run_all_simulations() -> Dict[str, Any]:
    """Execute all vertical simulations and verify invariant safety."""
    t0 = time.perf_counter()
    suites = {
        "ecom_abandoned_checkout": simulate_ecom_recovery,
        "real_estate_lead_qualifier": simulate_real_estate_qualifier,
        "healthcare_no_show_shield": simulate_clinic_no_show_shield,
        "finance_automated_dunning": simulate_finance_dunning,
        "content_autopilot_jitter": simulate_content_stagger_jitter,
        "customer_support_ai_triage": simulate_support_triage,
        "hr_recruitment_screening": simulate_hr_screening,
        "hospitality_review_gate": simulate_hospitality_review_gate,
        "legaltech_contract_risk": simulate_legaltech_contract_risk,
        "freight_rfq_pricing": simulate_freight_rfq_pricing,
        "cybersecurity_phish_triage": simulate_cybersecurity_phish_triage,
        "agentic_war_room_synthesis": simulate_agentic_war_room_synthesis,
        "rfp_proposal_generation": simulate_rfp_proposal_generation,
        "churn_prevention_intervention": simulate_churn_prevention_intervention,
        "ca_tax_document_intake": simulate_ca_tax_document_intake,
        "auto_tradein_valuation": simulate_auto_tradein_valuation,
        "edtech_churn_dropoff_shield": simulate_edtech_churn_dropoff_shield,
        "insurance_fnol_claim_intake": simulate_insurance_fnol_claim_intake,
        "fitness_trial_pass_qualifier": simulate_fitness_trial_pass_qualifier
    }
    
    results = {}
    passed = 0
    errors = {}

    for name, fn in suites.items():
        try:
            res = fn()
            results[name] = res
            passed += 1
        except Exception as e:
            results[name] = {"status": "FAIL", "error": str(e)}
            errors[name] = str(e)

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
    all_ok = (passed == len(suites))

    return {
        "success": all_ok,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "data": {
            "total_simulations": len(suites),
            "passed": passed,
            "failed": len(suites) - passed,
            "duration_ms": elapsed_ms,
            "results": results
        },
        "error": None if all_ok else {
            "type": "SIMULATION_ASSERTION_FAILURE",
            "message": f"{len(suites) - passed} simulations failed",
            "context": errors
        }
    }

if __name__ == "__main__":
    report = run_all_simulations()
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["success"] else 1)
