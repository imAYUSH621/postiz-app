"""
omni_portal_generator.py
Turnkey Vertical Product & Client Portal Generator for OmniPlatform.
Packages complete white-labeled dashboards, client portals, and n8n workflows
into an exportable product bundle for any customer in <500ms.
"""

import sys
import os
import json
import time
import argparse
import shutil
from pathlib import Path
from datetime import datetime
from typing import Dict, Any

import omni_config_engine

def generate_client_product_bundle(
    client_config_path: Path,
    dashboard_template_path: Path,
    workflows_root: Path,
    output_root: Path
) -> Dict[str, Any]:
    """
    Assembles a turnkey product bundle:
    1. Compiles client-specific n8n workflow JSONs.
    2. Injects client brand, webhooks, and vertical profile into dashboard HTML.
    3. Emits deployment manifest and launch script.
    """
    t0 = time.perf_counter()
    with open(client_config_path, "r", encoding="utf-8") as f:
        client = json.load(f)

    client_id = client.get("client_id", f"client_{int(time.time())}")
    biz_name = client.get("business_name", "Enterprise Partner")
    industry = client.get("industry", "ca_cpa")
    domain = client.get("domain", f"{client_id}.com")
    webhook_secret = client.get("custom_variables", {}).get("webhook_secret", f"sec_{client_id[:8]}")

    client_bundle_dir = output_root / client_id
    workflows_out_dir = client_bundle_dir / "workflows"
    client_bundle_dir.mkdir(parents=True, exist_ok=True)
    workflows_out_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: Compile all industry workflows
    comp_res = omni_config_engine.compile_all_industry_workflows(
        workflows_root, client, workflows_out_dir
    )

    # Step 2: Select Specialized Vertical Dashboard Template
    dashboards_dir = workflows_root.parent / "dashboards"
    vertical_templates = {
        "chartered_accountancy_cpa": dashboards_dir / "ca_cpa_practice_os.html",
        "healthcare_clinics": dashboards_dir / "healthcare_clinic_os.html",
        "edtech_coaching_academies": dashboards_dir / "edtech_academy_os.html",
        "insurance_brokerage_claims": dashboards_dir / "insurance_brokerage_os.html",
        "automotive_dealerships": dashboards_dir / "automotive_dealership_os.html",
        "real_estate_high_ticket_leads": dashboards_dir / "realty_brokerage_os.html",
        "logistics_supply_chain": dashboards_dir / "freight_logistics_os.html",
        "legaltech_contracts": dashboards_dir / "legaltech_contract_os.html",
        "fitness_studios_gyms": dashboards_dir / "fitness_gym_os.html",
        "ecommerce_d2c": dashboards_dir / "ecommerce_d2c_os.html"
    }

    selected_template = dashboard_template_path
    if (not dashboard_template_path or dashboard_template_path.name == "turnkey_vertical_operations_dashboard.html") and industry in vertical_templates:
        cand = vertical_templates[industry]
        if cand.exists():
            selected_template = cand

    with open(selected_template, "r", encoding="utf-8") as f:
        html = f.read()

    # Invert and inject client brand (zero workflow leaks)
    html = html.replace("Apex CA & Advisory Practice OS", f"{biz_name} Practice OS")
    html = html.replace("Aura Clinical Practice OS", f"{biz_name} Clinical Practice OS")
    html = html.replace("Mastery Academy OS", f"{biz_name} Academy OS")
    html = html.replace("BrokerShield Agency OS", f"{biz_name} Agency OS")
    html = html.replace("Apex Auto Concierge OS", f"{biz_name} Concierge OS")
    html = html.replace("Apex Realty Brokerage OS", f"{biz_name} Brokerage OS")
    html = html.replace("Apex Freight Dispatch OS", f"{biz_name} Freight OS")
    html = html.replace("Apex Legal Practice OS", f"{biz_name} Practice OS")
    html = html.replace("Apex Fitness Studio OS", f"{biz_name} Studio OS")
    html = html.replace("Apex Commerce OS", f"{biz_name} Commerce OS")
    html = html.replace("Apex Chartered Accountants LLP", biz_name)
    html = html.replace("Apex Tax Concierge", f"{biz_name} Concierge")
    html = html.replace("Aura Dental Concierge", f"{biz_name} Concierge")
    html = html.replace("Academy Success Coach", f"{biz_name} Coach")
    html = html.replace("BrokerShield Claims Line", f"{biz_name} Claims Desk")
    html = html.replace("Apex VIP Concierge", f"{biz_name} VIP Concierge")
    html = html.replace("Apex VIP Showing Concierge", f"{biz_name} Showing Desk")
    html = html.replace("OmniPlatform", biz_name)
    html = html.replace("Enterprise Tax & Statutory Audit Hub", f"{biz_name} Autonomous Operations Hub")
    html = html.replace("omnistu.com", domain)
    html = html.replace("ca-tax-intake", f"{client_id}-intake")

    # Save customized index.html (Staff Admin OS)
    dashboard_out = client_bundle_dir / "index.html"
    with open(dashboard_out, "w", encoding="utf-8") as f:
        f.write(html)

    # Step 2b: Generate End-Consumer Client Portal (Role-based Separation)
    client_portal_template = dashboards_dir / "client_portal.html"
    client_portal_out = client_bundle_dir / "client_portal.html"
    if client_portal_template.exists():
        with open(client_portal_template, "r", encoding="utf-8") as f:
            cp_html = f.read()
        cp_html = cp_html.replace("Apex Client Secure Vault", f"{biz_name} Client Secure Vault")
        cp_html = cp_html.replace("Apex", biz_name)
        with open(client_portal_out, "w", encoding="utf-8") as f:
            f.write(cp_html)

    # Step 3: Write Deployment Manifest
    manifest = {
        "client_id": client_id,
        "business_name": biz_name,
        "industry": industry,
        "domain": domain,
        "generated_at": datetime.utcnow().isoformat() + "Z",
        "mrr_tier": "growth_999" if "starter" not in client_id else "starter_299",
        "compiled_workflows_count": comp_res["data"]["compiled_workflows_count"],
        "workflows": [w["template"] for w in comp_res["data"]["workflows"]],
        "endpoints": {
            "staff_admin_os_path": str(dashboard_out),
            "client_portal_path": str(client_portal_out),
            "primary_webhook_url": f"https://n8n.omnistu.com/webhook/{client_id}-intake",
            "webhook_signature_secret": webhook_secret
        },
        "role_based_portals": {
            "staff_admin": "index.html",
            "client_customer": "client_portal.html"
        },
        "sla_tier": "4-Hour Response SLA with 24/7 Automated Dead-Letter Queue"
    }

    manifest_file = client_bundle_dir / "DEPLOYMENT_MANIFEST.json"
    with open(manifest_file, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    # Step 4: Write One-Click Local Launchers
    launcher_file = client_bundle_dir / "launch_portal.bat"
    with open(launcher_file, "w", encoding="utf-8") as f:
        f.write(f"@echo off\necho Launching {biz_name} Staff Operations Suite...\nstart index.html\n")

    client_launcher_file = client_bundle_dir / "launch_client_portal.bat"
    with open(client_launcher_file, "w", encoding="utf-8") as f:
        f.write(f"@echo off\necho Launching {biz_name} End-Client Portal...\nstart client_portal.html\n")

    elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

    return {
        "success": True,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "data": {
            "client_id": client_id,
            "business_name": biz_name,
            "bundle_directory": str(client_bundle_dir),
            "dashboard_file": str(dashboard_out),
            "client_portal_file": str(client_portal_out),
            "manifest_file": str(manifest_file),
            "compiled_workflows_count": comp_res["data"]["compiled_workflows_count"],
            "generation_time_ms": elapsed_ms
        },
        "error": None
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OmniPlatform Turnkey Portal Generator")
    parser.add_argument("--client-config", required=True, help="Path to client config JSON")
    parser.add_argument("--template", default=None, help="Optional dashboard template path")
    parser.add_argument("--out", default=None, help="Optional output root directory")

    args = parser.parse_args()
    base_dir = Path(__file__).resolve().parent.parent
    tmpl = Path(args.template) if args.template else base_dir / "dashboards" / "turnkey_vertical_operations_dashboard.html"
    wf_dir = base_dir / "workflows"
    out_dir = Path(args.out) if args.out else base_dir / "compiled_clients"

    res = generate_client_product_bundle(Path(args.client_config), tmpl, wf_dir, out_dir)
    print(json.dumps(res, indent=2))
    sys.exit(0 if res.get("success") else 1)
