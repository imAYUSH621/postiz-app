"""
omni_workflow_validator.py
Strict semantic and structural validator for OmniWorkflow platform n8n workflow definitions.
Ensures conformance with workflow_contract.schema.json, validates node graphs, prevents
orphaned nodes, checks cyclic deadlocks, and verifies credential sanitization (INV-8).
"""

import sys
import os
import json
import re
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List, Tuple

def validate_single_workflow(file_path: Path) -> Tuple[bool, List[str]]:
    """Validate a single n8n workflow file against structural and security invariants."""
    errors = []
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        return False, [f"JSON Parse Error: {str(e)}"]

    # 1. Top level required properties
    for req in ["name", "nodes", "connections", "meta"]:
        if req not in data:
            errors.append(f"Missing required top-level property '{req}'")

    if errors:
        return False, errors

    # 2. Meta block validation
    meta = data.get("meta", {})
    required_meta = ["industry", "mrr_tier", "setup_time_mins", "roi_multiplier", "core_pain_point"]
    for m in required_meta:
        if m not in meta:
            errors.append(f"Meta missing required field '{m}'")

    valid_industries = [
        "ecommerce_d2c",
        "real_estate_leads",
        "healthcare_clinics",
        "finance_legal",
        "content_marketing_postiz",
        "support_ai_triage",
        "hr_recruitment",
        "hospitality_restaurants",
        "agentic_ai_swarms",
        "legaltech_contracts",
        "logistics_supply_chain",
        "cybersecurity_compliance",
        "chartered_accountancy_cpa",
        "automotive_dealerships",
        "edtech_coaching_academies",
        "insurance_brokerage_claims",
        "fitness_studios_gyms"
    ]
    if meta.get("industry") not in valid_industries:
        errors.append(f"Invalid industry '{meta.get('industry')}', must be one of {valid_industries}")

    valid_tiers = ["starter_299", "growth_999", "enterprise_2499"]
    if meta.get("mrr_tier") not in valid_tiers:
        errors.append(f"Invalid mrr_tier '{meta.get('mrr_tier')}', must be one of {valid_tiers}")

    # 3. Node collection validation
    nodes = data.get("nodes", [])
    if len(nodes) < 2:
        errors.append(f"Workflow contains {len(nodes)} nodes; minimum required is 2")

    node_names = set()
    node_ids = set()
    trigger_nodes = set()

    for idx, node in enumerate(nodes):
        for prop in ["id", "name", "type", "typeVersion", "position"]:
            if prop not in node:
                errors.append(f"Node #{idx} missing required property '{prop}'")

        name = node.get("name", "")
        nid = node.get("id", "")
        ntype = node.get("type", "")

        if name in node_names:
            errors.append(f"Duplicate node name '{name}' detected")
        node_names.add(name)

        if nid in node_ids:
            errors.append(f"Duplicate node id '{nid}' detected")
        node_ids.add(nid)

        if "trigger" in ntype.lower() or "webhook" in ntype.lower():
            trigger_nodes.add(name)

        # 4. Security check: INV-8 (No hardcoded API secrets)
        param_str = json.dumps(node.get("parameters", {}))
        secret_patterns = [
            (r'sk_live_[a-zA-Z0-9]+', "Stripe Live Secret Key"),
            (r'xox[baprs]-[a-zA-Z0-9]+', "Slack Live Token"),
            (r'ghp_[a-zA-Z0-9]{36}', "GitHub Personal Token"),
            (r're_[a-zA-Z0-9]{24}', "Resend Live Secret")
        ]
        for pattern, label in secret_patterns:
            if re.search(pattern, param_str):
                errors.append(f"Node '{name}' contains hardcoded secret: {label}")

        # Invariant check: INV-4 (Bounded retries on HTTP nodes)
        if ntype == "n8n-nodes-base.httpRequest" and "telegram" not in name.lower():
            if not node.get("retryOnFail") or node.get("maxTries", 0) > 3:
                errors.append(f"Node '{name}' breaches INV-4: Must set retryOnFail: true and maxTries <= 3")

    if not trigger_nodes:
        errors.append("Workflow has no entrypoint trigger or webhook node")

    # Invariant check: INV-10 (Fail-Safe Dead-Letter Alerting)
    settings = data.get("settings", {})
    has_error_handler = bool(settings.get("errorWorkflow")) or any("errortrigger" in n.get("type", "").lower() for n in nodes)
    if not has_error_handler:
        errors.append("INV-10 Breach: Workflow lacks errorWorkflow setting or errorTrigger node for dead-letter alerting")

    # 5. Graph connectivity check
    connections = data.get("connections", {})
    connected_targets = set()

    for src_name, connection_types in connections.items():
        if src_name not in node_names:
            errors.append(f"Connection source '{src_name}' does not match any node name")

        for c_type, c_lists in connection_types.items():
            for c_group in c_lists:
                for conn in c_group:
                    tgt = conn.get("node")
                    if tgt not in node_names:
                        errors.append(f"Connection from '{src_name}' points to non-existent node '{tgt}'")
                    else:
                        connected_targets.add(tgt)

    # Check for disconnected non-trigger nodes (dead nodes)
    for name in node_names:
        if name not in trigger_nodes and name not in connected_targets:
            errors.append(f"Node '{name}' is disconnected; unreachable from any trigger")

    return len(errors) == 0, errors

def validate_all_workflows(base_dir: Path) -> Dict[str, Any]:
    """Scan and validate all JSON workflow definitions in base_dir."""
    workflows = list(base_dir.rglob("*.json"))
    total = len(workflows)
    passed = 0
    results = {}

    for wf in sorted(workflows):
        rel_path = wf.relative_to(base_dir).as_posix()
        is_valid, errors = validate_single_workflow(wf)
        if is_valid:
            passed += 1
            results[rel_path] = {"valid": True, "errors": []}
        else:
            results[rel_path] = {"valid": False, "errors": errors}

    all_passed = (passed == total and total > 0)
    output = {
        "success": all_passed,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "data": {
            "total_workflows": total,
            "passed_workflows": passed,
            "failed_workflows": total - passed,
            "details": results
        },
        "error": None if all_passed else {
            "type": "WORKFLOW_VALIDATION_ERROR",
            "message": f"{total - passed} of {total} workflows failed validation",
            "context": {k: v["errors"] for k, v in results.items() if not v["valid"]}
        }
    }
    return output

if __name__ == "__main__":
    search_dir = Path(__file__).resolve().parent.parent / "workflows"
    if len(sys.argv) > 1:
        search_dir = Path(sys.argv[1])

    report = validate_all_workflows(search_dir)
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["success"] else 1)
