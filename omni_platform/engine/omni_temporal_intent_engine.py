"""
omni_temporal_intent_engine.py
Temporal buying signal and intent intelligence engine.
Combines:
1. Website change signals from changedetection.io (pricing changes, new leadership, product announcements).
2. Technology shift signals from OpenTechalyzer/Wappalyzer (e.g. CRM migration, new checkout tools).
3. Hiring intelligence from open-sales-stack (job board expansion).
Calculates an explainable composite IntentScore (0-100) and triggers automated outreach workflows.
Features:
- Safe null handling on all payload inputs.
- Deep diff inspection (price alterations, currency symbols, executive titles, compliance badges).
- Strict signal deduplication by (signal_type, source).
"""

import sys
import os
import json
import re
from typing import Dict, Any, List, Optional
from datetime import datetime

class TemporalIntentSignal:
    """Represents a single immutable temporal observation."""
    def __init__(self, signal_type: str, source: str, description: str, weight: int, detected_at: Optional[str] = None):
        self.signal_type = signal_type  # 'PRICING_PAGE_UPDATE', 'TECH_STACK_SHIFT', 'HIRING_SURGE_SALES', etc.
        self.source = source            # 'changedetection.io', 'opentechalyzer', 'open-sales-stack'
        self.description = description
        self.weight = weight            # Points added to IntentScore (0 - 40)
        self.detected_at = detected_at or datetime.now().isoformat()

    def to_dict(self) -> Dict[str, Any]:
        return {
            "signal_type": self.signal_type,
            "source": self.source,
            "description": self.description,
            "weight": self.weight,
            "detected_at": self.detected_at
        }

class OmniTemporalIntentEngine:
    """Ingests temporal changes and computes actionable GTM trigger scores."""

    SIGNAL_WEIGHTS = {
        "CRM_MIGRATION": 35,          # Switching CRM indicates active RevOps budget
        "ECOMMERCE_CHECKOUT_CHANGE": 30,# Changing checkout indicates high focus on cart recovery
        "PRICING_PAGE_UPDATE": 25,     # Repricing signals go-to-market pivot
        "HIRING_SURGE_SALES": 30,      # Hiring 3+ sales reps indicates pipeline pressure
        "LEADERSHIP_EXPANSION": 20,    # New VP / Director brings new budget
        "NEW_SECURITY_STANDARD": 15    # Adding SOC2 / HIPAA compliance badges
    }

    @classmethod
    def parse_changedetection_webhook(cls, webhook_payload: Dict[str, Any]) -> List[TemporalIntentSignal]:
        """
        Parses incoming changedetection.io webhooks.
        Performs deep textual diff analysis along with URL classification.
        """
        if not webhook_payload:
            return []

        signals = []
        raw_url = webhook_payload.get("watch_url")
        url = (raw_url or "").lower()
        diff = (webhook_payload.get("diff") or webhook_payload.get("message") or "").lower()

        # 1. Pricing Page & Plan Alteration
        has_pricing_context = "pricing" in url or "plans" in url or "tier" in url
        has_price_diff = bool(re.search(r"(\$|€|£|₹|\bmo\b|\byr\b|\bper user\b|\bplan\b|\btier\b|\bbilling\b)", diff))
        if has_pricing_context or has_price_diff:
            signals.append(TemporalIntentSignal(
                signal_type="PRICING_PAGE_UPDATE",
                source="changedetection.io",
                description="Detected pricing or tier structure modification on public pricing page",
                weight=cls.SIGNAL_WEIGHTS["PRICING_PAGE_UPDATE"]
            ))
        
        # 2. Hiring Surge in Sales & Revenue Roles
        has_careers_context = "careers" in url or "jobs" in url
        has_hiring_diff = any(k in diff for k in ["sales", "account executive", "bdr", "sdr", "revops", "engineer", "hiring"])
        if has_careers_context or has_hiring_diff:
            signals.append(TemporalIntentSignal(
                signal_type="HIRING_SURGE_SALES",
                source="changedetection.io",
                description="Detected expansion in open job requisitions or career postings",
                weight=cls.SIGNAL_WEIGHTS["HIRING_SURGE_SALES"]
            ))

        # 3. Leadership & Executive Expansion
        if any(k in diff for k in ["appointed", "welcomes", "promoted to vp", "chief", "director", "head of"]):
            signals.append(TemporalIntentSignal(
                signal_type="LEADERSHIP_EXPANSION",
                source="changedetection.io",
                description="Detected executive or senior leadership expansion announcement",
                weight=cls.SIGNAL_WEIGHTS["LEADERSHIP_EXPANSION"]
            ))

        # 4. Security & Compliance Upgrades
        if any(k in diff for k in ["soc 2", "soc2", "hipaa", "iso 27001", "gdpr compliant"]):
            signals.append(TemporalIntentSignal(
                signal_type="NEW_SECURITY_STANDARD",
                source="changedetection.io",
                description="Detected adoption of new security or regulatory compliance standards",
                weight=cls.SIGNAL_WEIGHTS["NEW_SECURITY_STANDARD"]
            ))

        return cls._deduplicate_signals(signals)

    @classmethod
    def parse_opentechalyzer_delta(cls, prev_tech: List[str], current_tech: List[str]) -> List[TemporalIntentSignal]:
        """
        Analyzes delta between historical and current OpenTechalyzer/Wappalyzer fingerprints.
        Identifies tech stack migrations (e.g. Added Shopify, Replaced HubSpot with Twenty).
        """
        signals = []
        added_tech = set(current_tech or []) - set(prev_tech or [])

        for tech in added_tech:
            tech_lower = tech.lower()
            if any(k in tech_lower for k in ["hubspot", "salesforce", "twenty", "pipedrive", "zoho"]):
                signals.append(TemporalIntentSignal(
                    signal_type="CRM_MIGRATION",
                    source="opentechalyzer",
                    description=f"Adopted new CRM technology: {tech}",
                    weight=cls.SIGNAL_WEIGHTS["CRM_MIGRATION"]
                ))
            elif any(k in tech_lower for k in ["shopify", "woocommerce", "magento", "bigcommerce"]):
                signals.append(TemporalIntentSignal(
                    signal_type="ECOMMERCE_CHECKOUT_CHANGE",
                    source="opentechalyzer",
                    description=f"Upgraded e-commerce store infrastructure to {tech}",
                    weight=cls.SIGNAL_WEIGHTS["ECOMMERCE_CHECKOUT_CHANGE"]
                ))

        return cls._deduplicate_signals(signals)

    @classmethod
    def _deduplicate_signals(cls, signals: List[TemporalIntentSignal]) -> List[TemporalIntentSignal]:
        """Deduplicates signals to prevent artificial inflation from repeated webhook pushes."""
        seen = set()
        deduped = []
        for s in signals:
            key = (s.signal_type, s.source)
            if key not in seen:
                seen.add(key)
                deduped.append(s)
        return deduped

    @classmethod
    def compute_composite_intent(cls, company_name: str, domain: str, signals: List[TemporalIntentSignal], base_fit_score: int = 20) -> Dict[str, Any]:
        """
        Computes composite IntentScore (0 - 100), tags hot leads, and defines recommended automated action.
        """
        deduped_signals = cls._deduplicate_signals(signals or [])
        total_signal_weight = sum(s.weight for s in deduped_signals)
        raw_score = base_fit_score + total_signal_weight
        final_score = min(max(raw_score, 0), 100)

        # Classify temperature
        if final_score >= 70:
            tier = "FIRE_HOT"
            recommended_action = "DISPATCH_INSTANT_EXECUTIVE_OUTREACH"
            outreach_delay_mins = 0
        elif final_score >= 45:
            tier = "WARM_OPPORTUNITY"
            recommended_action = "ENROLL_INTO_DRIP_NURTURE"
            outreach_delay_mins = 60
        else:
            tier = "COLD_MONITORING"
            recommended_action = "RETAIN_IN_WATCHLIST"
            outreach_delay_mins = 1440

        return {
            "company_name": company_name or "Target Account",
            "domain": domain or "",
            "composite_intent_score": final_score,
            "temperature_tier": tier,
            "recommended_action": recommended_action,
            "outreach_delay_mins": outreach_delay_mins,
            "signals_detected_count": len(deduped_signals),
            "evidence_ledger": [s.to_dict() for s in deduped_signals],
            "computed_at": datetime.now().isoformat()
        }
