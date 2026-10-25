"""
omni_twenty_crm_adapter.py
Bidirectional entity and event mapping adapter for Twenty CRM (twentyhq/twenty).
Translates inbound leads, checkouts, tour bookings, and clinic appointments into Twenty CRM schemas
(Person, Company, Opportunity, Task, Note) and routes Twenty CRM webhook events into OmniPlatform triggers.
Features:
- Strict constant-time HMAC SHA256 signature verification (INV-2).
- Robust numeric and currency parsing ($1.5M, $1,500,000.00, etc.).
- Safe null handling for all attributes.
- GraphQL mutation payload generators.
"""

import sys
import os
import json
import re
import hmac
import hashlib
from typing import Dict, Any, List, Optional
from datetime import datetime

class TwentyCRMError(Exception):
    """Raised when Twenty CRM operations fail or data validation is breached."""
    pass

class TwentyCRMAdapter:
    """Entity and event mapping adapter for Twenty CRM."""

    def __init__(self, base_url: str = "http://localhost:3000", api_key: Optional[str] = None):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key or os.getenv("TWENTY_CRM_API_KEY", "twenty_mock_api_key_2026")
        self.graphql_url = f"{self.base_url}/graphql"
        self.rest_url = f"{self.base_url}/rest"

    def _get_headers(self) -> Dict[str, str]:
        return {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    # -------------------------------------------------------------------------
    # Core Entity Mappings
    # -------------------------------------------------------------------------

    def map_lead_to_twenty_person(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Maps an inbound lead into Twenty CRM's standard Person schema."""
        if not lead_data:
            raise TwentyCRMError("Cannot map empty lead payload to Person")

        name_parts = (lead_data.get("name") or lead_data.get("prospect_name") or "Valued Lead").split(maxsplit=1)
        first_name = name_parts[0]
        last_name = name_parts[1] if len(name_parts) > 1 else ""

        phone = lead_data.get("phone") or lead_data.get("prospect_phone") or ""
        clean_phone = "".join(c for c in phone if c.isdigit() or c == "+")

        return {
            "name": {
                "firstName": first_name,
                "lastName": last_name
            },
            "emails": {
                "primaryEmail": lead_data.get("email") or lead_data.get("prospect_email") or ""
            },
            "phones": {
                "primaryPhoneNumber": clean_phone
            },
            "city": lead_data.get("city") or "",
            "jobTitle": lead_data.get("job_title") or lead_data.get("role") or "Decision Maker",
            "intro": lead_data.get("notes") or lead_data.get("pain_point") or ""
        }

    def map_company_to_twenty_company(self, company_data: Dict[str, Any]) -> Dict[str, Any]:
        """Maps target account data into Twenty CRM's Company schema."""
        if not company_data:
            raise TwentyCRMError("Cannot map empty company payload")

        domain = company_data.get("domain", "") or ""
        if domain and not domain.startswith("http"):
            domain_url = f"https://{domain}"
        else:
            domain_url = domain

        emp_count = company_data.get("employee_count")
        emp_int = int(emp_count) if emp_count is not None else 25

        return {
            "name": company_data.get("company_name") or company_data.get("name") or "Target Account",
            "domainName": domain,
            "address": {
                "addressStreet1": company_data.get("address", "") or "",
                "addressCity": company_data.get("city", "") or "",
                "addressCountry": company_data.get("country", "US") or "US"
            },
            "employees": emp_int,
            "linkedinLink": {
                "primaryLinkUrl": company_data.get("linkedin_url", "") or ""
            },
            "xLink": {
                "primaryLinkUrl": domain_url
            }
        }

    def map_task(self, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """Maps a CRM follow-up task or reminder."""
        return {
            "title": task_data.get("title") or "Follow-up Task",
            "body": task_data.get("body") or "",
            "dueAt": task_data.get("due_at") or datetime.now().isoformat(),
            "status": task_data.get("status", "TODO"),
            "assigneeId": task_data.get("assignee_id")
        }

    def map_note(self, note_data: Dict[str, Any]) -> Dict[str, Any]:
        """Maps an operational or intelligence note."""
        return {
            "title": note_data.get("title") or "Call Summary & Audit",
            "body": note_data.get("body") or "",
            "targetPersonId": note_data.get("person_id"),
            "targetCompanyId": note_data.get("company_id")
        }

    # -------------------------------------------------------------------------
    # Domain-Specific Vertical Mappings (E-Com, Real Estate, Healthcare, CA)
    # -------------------------------------------------------------------------

    def map_ecom_cart_to_twenty_deal(self, cart_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Maps an E-Commerce abandoned checkout or high-value purchase into a Twenty CRM Opportunity.
        """
        checkout = cart_data.get("body", cart_data)
        raw_price = checkout.get("total_price", checkout.get("amount", 199.0))
        total_amount = float(raw_price) if raw_price is not None else 199.0
        customer = checkout.get("customer", {})
        customer_name = customer.get("first_name", "Shopper") if isinstance(customer, dict) else "Shopper"

        return {
            "name": f"D2C Recovery - {customer_name} (${total_amount:.2f})",
            "amount": {
                "amountMicros": int(total_amount * 1_000_000),
                "currencyCode": checkout.get("currency", "USD") or "USD"
            },
            "stage": "ABANDONED_CART_PENDING_WHATSAPP",
            "closeDate": datetime.now().isoformat(),
            "pointOfContactId": checkout.get("twenty_person_id"),
            "companyId": checkout.get("twenty_company_id")
        }

    @staticmethod
    def _parse_budget_string(budget_str: Optional[str]) -> float:
        """Accurately parses budget strings such as '$1.5M', '$500K', '$1,500,000.00'."""
        if not budget_str:
            return 1_500_000.0
        cleaned = budget_str.strip().upper().replace(",", "").replace("$", "")
        # Match multiplier patterns (e.g. 1.5M, 500K)
        m = re.match(r"^([\d\.]+)\s*([MK])?$", cleaned)
        if m:
            val = float(m.group(1))
            unit = m.group(2)
            if unit == "M":
                return val * 1_000_000.0
            elif unit == "K":
                return val * 1_000.0
            return val
        
        # Fallback to extracting first floating-point or integer token
        num_match = re.search(r"[\d\.]+", cleaned)
        if num_match:
            try:
                return float(num_match.group(0))
            except ValueError:
                pass
        return 1_500_000.0

    def map_real_estate_tour_to_twenty_deal(self, lead_data: Dict[str, Any]) -> Dict[str, Any]:
        """Maps a qualified real estate lead into a luxury property pipeline Opportunity."""
        body = lead_data.get("body", lead_data)
        property_interest = body.get("property_interest", "Luxury Residence") or "Luxury Residence"
        lead_name = body.get("name", "High-Net-Worth Buyer") or "High-Net-Worth Buyer"
        budget_str = body.get("budget", "$1,500,000")
        
        budget_val = self._parse_budget_string(budget_str)

        return {
            "name": f"Realty Tour - {lead_name} ({property_interest})",
            "amount": {
                "amountMicros": int(budget_val * 1_000_000),
                "currencyCode": "USD"
            },
            "stage": "60S_QUALIFIED_TOUR_SCHEDULED",
            "closeDate": datetime.now().isoformat(),
            "pointOfContactId": body.get("twenty_person_id")
        }

    def map_clinic_patient_to_twenty_record(self, apt_data: Dict[str, Any]) -> Dict[str, Any]:
        """Maps clinic appointment confirmation and no-show shields into Twenty CRM."""
        apt = apt_data.get("appointment", apt_data)
        return {
            "name": f"Clinic Visit - {apt.get('patient_name', 'Patient')} ({apt.get('id', 'APT-001')})",
            "amount": {
                "amountMicros": 350 * 1_000_000, # Clinician chair hour value
                "currencyCode": "USD"
            },
            "stage": "WHATSAPP_CONFIRMED_NO_SHOW_SHIELD",
            "closeDate": datetime.now().isoformat()
        }

    # -------------------------------------------------------------------------
    # Webhook Processing (Twenty CRM -> OmniPlatform / n8n)
    # -------------------------------------------------------------------------

    @staticmethod
    def verify_webhook_signature(payload_bytes: bytes, signature_header: str, secret: str) -> bool:
        """Verifies HMAC SHA256 signature from Twenty CRM webhooks (INV-2 constant-time)."""
        if not signature_header or not secret:
            return False
        expected_sig = hmac.new(secret.encode("utf-8"), payload_bytes, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected_sig, signature_header)

    def parse_twenty_event_to_omni_action(self, event_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parses Twenty CRM webhook events and routes them to appropriate n8n automation triggers.
        """
        event_name = event_data.get("eventName", "unknown")
        record = event_data.get("record", {})
        
        if event_name == "opportunity.stage_changed":
            new_stage = record.get("stage")
            if new_stage in ["CLOSED_WON", "DEPOSIT_PAID"]:
                return {
                    "action": "TRIGGER_CLIENT_ONBOARDING_AND_INVOICE",
                    "workflow": "fin_01_automated_invoice_dunning",
                    "client_id": record.get("id"),
                    "amount": record.get("amount", {}).get("amountMicros", 0) / 1_000_000,
                    "target_service": "twenty_crm_to_n8n"
                }
            elif new_stage in ["ABANDONED_CART_PENDING_WHATSAPP"]:
                return {
                    "action": "DISPATCH_WHATSAPP_CART_RECOVERY",
                    "workflow": "ecom_01_abandoned_checkout_whatsapp_recovery",
                    "cart_id": record.get("id"),
                    "target_service": "twenty_crm_to_n8n"
                }

        elif event_name == "person.created":
            return {
                "action": "TRIGGER_LEADFORGE_ENRICHMENT",
                "workflow": "agent_01_ai_sdr_deep_research_outreach",
                "person_id": record.get("id"),
                "email": record.get("emails", {}).get("primaryEmail"),
                "target_service": "twenty_crm_to_leadforge"
            }

        elif event_name == "task.completed":
            return {
                "action": "TRIGGER_POST_DISCOVERY_PROPOSAL",
                "workflow": "agent_06_autonomous_b2b_rfp_proposal_engine",
                "task_id": record.get("id"),
                "target_service": "twenty_crm_to_n8n"
            }

        return {
            "action": "NO_OP",
            "event_name": event_name,
            "record_id": record.get("id")
        }

    # -------------------------------------------------------------------------
    # GraphQL Query Builder
    # -------------------------------------------------------------------------

    def build_create_person_graphql(self, person: Dict[str, Any]) -> Dict[str, Any]:
        """Constructs GraphQL mutation payload for Twenty CRM."""
        mutation = """
        mutation CreatePerson($input: PersonCreateInput!) {
            createPerson(data: $input) {
                id
                name {
                    firstName
                    lastName
                }
                emails {
                    primaryEmail
                }
            }
        }
        """
        return {
            "query": mutation,
            "variables": {
                "input": person
            }
        }

    def build_create_opportunity_graphql(self, opp: Dict[str, Any]) -> Dict[str, Any]:
        """Constructs GraphQL mutation payload for creating Opportunities in Twenty CRM."""
        mutation = """
        mutation CreateOpportunity($input: OpportunityCreateInput!) {
            createOpportunity(data: $input) {
                id
                name
                amount {
                    amountMicros
                    currencyCode
                }
                stage
            }
        }
        """
        return {
            "query": mutation,
            "variables": {
                "input": opp
            }
        }
