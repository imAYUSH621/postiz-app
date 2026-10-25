"""
test_bundle_matrix.py
Verifies automated turnkey product bundling across all top verticals.
Checks role-based portal separation (index.html for staff, client_portal.html for consumers).
"""
import sys
import json
from pathlib import Path

# Add engine to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "engine"))
import omni_portal_generator

def test_all_vertical_bundles():
    base = Path(__file__).resolve().parent.parent
    tmpl = base / "dashboards" / "turnkey_vertical_operations_dashboard.html"
    wf_dir = base / "workflows"
    out_dir = base / "compiled_clients"

    configs = [
        base / "compiled_clients" / "sample_ca_partner.json",
        base / "compiled_clients" / "sample_realty_partner.json",
        base / "compiled_clients" / "sample_freight_partner.json",
        base / "compiled_clients" / "sample_legal_partner.json",
        base / "compiled_clients" / "sample_fitness_partner.json",
        base / "compiled_clients" / "sample_ecommerce_partner.json"
    ]

    print("============================================================")
    print("TESTING TURNKEY PRODUCT BUNDLE MATRIX (ROLE-BASED SEPARATION)")
    print("============================================================")

    all_passed = True
    for cfg in configs:
        res = omni_portal_generator.generate_client_product_bundle(cfg, tmpl, wf_dir, out_dir)
        d = res["data"]
        client_dir = Path(d["bundle_directory"])
        staff_file = client_dir / "index.html"
        client_file = client_dir / "client_portal.html"
        manifest_file = client_dir / "DEPLOYMENT_MANIFEST.json"
        staff_bat = client_dir / "launch_portal.bat"
        client_bat = client_dir / "launch_client_portal.bat"

        checks = [
            staff_file.exists() and staff_file.stat().st_size > 5000,
            client_file.exists() and client_file.stat().st_size > 3000,
            manifest_file.exists(),
            staff_bat.exists(),
            client_bat.exists(),
            d["compiled_workflows_count"] > 0
        ]

        if all(checks):
            print(f"  -> PASS: {d['business_name']} ({d['client_id']}) assembled in {d['generation_time_ms']} ms.")
            print(f"     Modules: {d['compiled_workflows_count']} | Staff OS: {staff_file.stat().st_size}B | Client Portal: {client_file.stat().st_size}B")
        else:
            print(f"  -> FAIL: {d['business_name']} failed asset checks.")
            all_passed = False

    print("============================================================")
    print("BUNDLE MATRIX RESULT:", "ALL PASS (100%)" if all_passed else "FAIL")
    print("============================================================")
    assert all_passed, "One or more vertical product bundles failed asset checks"

if __name__ == "__main__":
    try:
        test_all_vertical_bundles()
        sys.exit(0)
    except AssertionError:
        sys.exit(1)
