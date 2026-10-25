"""
omni_config_engine.py
Ultra-fast client onboarding & configuration compiler for OmniWorkflow platform.
Takes client profile/credentials and compiles custom, production-hardened n8n workflow
definitions in <200ms. Enables 15-minute integration into any customer's legacy setup.
"""

import sys
import os
import json
import time
import argparse
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

def load_client_config(config_path: Path) -> Dict[str, Any]:
    with open(config_path, "r", encoding="utf-8") as f:
        return json.load(f)

def compile_workflow_for_client(
    template_path: Path,
    client: Dict[str, Any],
    output_dir: Path
) -> Dict[str, Any]:
    """Compiles a workflow template by injecting client parameters and custom tokens."""
    t0 = time.perf_counter()
    with open(template_path, "r", encoding="utf-8") as f:
        wf_data = json.load(f)

    client_id = client.get("client_id", "client_default")
    biz_name = client.get("business_name", "OmniStu Partner")
    domain = client.get("domain", f"{client_id}.com")
    notif = client.get("notification_channel", {})
    custom = client.get("custom_variables", {})

    # 1. Customize Workflow Name & Meta
    original_name = wf_data.get("name", "Automation Workflow")
    wf_data["name"] = f"[{biz_name}] {original_name}"
    if "meta" not in wf_data:
        wf_data["meta"] = {}
    wf_data["meta"]["compiled_for_client"] = client_id
    wf_data["meta"]["compiled_at"] = datetime.utcnow().isoformat() + "Z"

    # 2. Iterate nodes and parameterize
    for node in wf_data.get("nodes", []):
        params = node.get("parameters", {})
        
        # Webhook paths: make unique per client and inject token perimeter auth (INV-9)
        if node.get("type") == "n8n-nodes-base.webhook":
            curr_path = params.get("path", "webhook")
            params["path"] = f"{client_id}-{curr_path}"
            webhook_secret = custom.get("webhook_secret")
            if webhook_secret:
                params["authentication"] = "headerAuth"
                params["headerAuth"] = {
                    "name": "X-Omni-Signature",
                    "value": f"Bearer {webhook_secret}"
                }
        
        # Custom JS / Code nodes: inject client business name & domain
        if node.get("type") == "n8n-nodes-base.code":
            js_code = params.get("jsCode", "")
            js_code = js_code.replace("mystore.com", domain)
            js_code = js_code.replace("omnistu.com", domain)
            js_code = js_code.replace("OmniStu Partner", biz_name)
            params["jsCode"] = js_code

        # Telegram / Slack / Resend destinations
        if node.get("type") == "n8n-nodes-base.httpRequest":
            json_body = params.get("jsonBody", "")
            if isinstance(json_body, str):
                json_body = json_body.replace("{{$env.COMPANY_DOMAIN || 'omnistu.com'}}", domain)
                json_body = json_body.replace("{{$env.STORE_DOMAIN || 'omnistu.com'}}", domain)
                if notif.get("target"):
                    json_body = json_body.replace("{{$env.TELEGRAM_OPERATOR_CHAT_ID}}", str(notif["target"]))
                    json_body = json_body.replace("{{$env.TELEGRAM_BROKER_GROUP_ID}}", str(notif["target"]))
                    json_body = json_body.replace("{{$env.TELEGRAM_FINANCE_CHANNEL_ID}}", str(notif["target"]))
                params["jsonBody"] = json_body

    # 3. Output file
    output_dir.mkdir(parents=True, exist_ok=True)
    out_file = output_dir / f"{client_id}_{template_path.name}"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(wf_data, f, indent=2)

    elapsed_ms = (time.perf_counter() - t0) * 1000
    return {
        "client_id": client_id,
        "template": template_path.name,
        "output_path": str(out_file),
        "compile_time_ms": round(elapsed_ms, 2)
    }

def compile_all_industry_workflows(
    workflows_root: Path,
    client: Dict[str, Any],
    output_dir: Path
) -> Dict[str, Any]:
    """Finds all workflows matching client's industry and compiles them."""
    industry = client.get("industry")
    compiled = []

    # Map industry to directory
    industry_dirs = {
        "ecommerce_d2c": "01_ecommerce_d2c",
        "ecommerce": "01_ecommerce_d2c",
        "real_estate_leads": "02_real_estate_high_ticket_leads",
        "real_estate_high_ticket_leads": "02_real_estate_high_ticket_leads",
        "real_estate": "02_real_estate_high_ticket_leads",
        "healthcare_clinics": "03_healthcare_clinics",
        "clinics": "03_healthcare_clinics",
        "finance_legal": "04_finance_legal_invoicing",
        "content_marketing_postiz": "05_omnistu_content_autopilot",
        "support_ai_triage": "06_customer_support_ai_triage",
        "hr_recruitment": "07_hr_talent_recruitment",
        "hospitality_restaurants": "08_hospitality_restaurants",
        "agentic_ai_swarms": "09_agentic_ai_swarms",
        "legaltech_contracts": "10_legaltech_contracts",
        "logistics_supply_chain": "11_logistics_supply_chain",
        "cybersecurity_compliance": "12_cybersecurity_compliance",
        "chartered_accountancy_cpa": "13_chartered_accountancy_cpa",
        "automotive_dealerships": "14_automotive_dealerships",
        "edtech_coaching_academies": "15_edtech_coaching_academies",
        "insurance_brokerage_claims": "16_insurance_brokerage_claims",
        "fitness_studios_gyms": "17_fitness_studios_gyms"
    }

    target_subdirs = []
    if industry in industry_dirs:
        target_subdirs.append(workflows_root / industry_dirs[industry])
    elif industry == "all" or not industry:
        target_subdirs = [d for d in workflows_root.iterdir() if d.is_dir() and not d.name.startswith(".")]
    else:
        target_subdirs = [d for d in workflows_root.iterdir() if d.is_dir() and not d.name.startswith(".")]

    for sdir in target_subdirs:
        for wf_file in sdir.glob("*.json"):
            res = compile_workflow_for_client(wf_file, client, output_dir)
            compiled.append(res)

    return {
        "success": True,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "data": {
            "client_id": client.get("client_id"),
            "industry": industry,
            "compiled_workflows_count": len(compiled),
            "workflows": compiled
        },
        "error": None
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OmniWorkflow Client Configuration Compiler")
    parser.add_argument("--config", help="Path to client JSON config file")
    parser.add_argument("--client-id", default="apex_realty", help="Client ID slug")
    parser.add_argument("--business-name", default="Apex Luxury Realty", help="Client Business Name")
    parser.add_argument("--industry", default="real_estate_leads", help="Target Industry")
    parser.add_argument("--domain", default="apexrealty.com", help="Client domain")
    parser.add_argument("--out-dir", default=None, help="Output directory for compiled workflows")

    args = parser.parse_args()

    engine_dir = Path(__file__).resolve().parent
    workflows_root = engine_dir.parent / "workflows"
    out_dir = Path(args.out_dir) if args.out_dir else engine_dir.parent / "compiled_clients" / args.client_id

    if args.config:
        client_cfg = load_client_config(Path(args.config))
    else:
        client_cfg = {
            "client_id": args.client_id,
            "business_name": args.business_name,
            "industry": args.industry,
            "domain": args.domain,
            "contact_email": f"admin@{args.domain}",
            "notification_channel": {
                "type": "telegram",
                "target": "-1002938475"
            }
        }

    report = compile_all_industry_workflows(workflows_root, client_cfg, out_dir)
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["success"] else 1)
