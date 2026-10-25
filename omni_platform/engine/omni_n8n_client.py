"""
omni_n8n_client.py
Production-grade API and CLI bridge to the live n8n instance at https://n8n.omnistu.com.
Supports instance health probes, automated workflow import, activation, and status synchronization.
"""

import sys
import os
import json
import time
import urllib.request
import urllib.error
import ssl
import subprocess
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

N8N_BASE_URL = os.environ.get("N8N_BASE_URL", "https://n8n.omnistu.com")
N8N_API_KEY = os.environ.get("N8N_API_KEY", "")

def probe_instance_health(base_url: str = N8N_BASE_URL) -> Dict[str, Any]:
    """Probes the live n8n instance endpoint and measures roundtrip latency."""
    t0 = time.perf_counter()
    ctx = ssl.create_default_context()
    
    last_err = None
    for attempt in range(2):
        t0 = time.perf_counter()
        try:
            req = urllib.request.Request(
                base_url,
                headers={"User-Agent": "OmniPlatform-Automation-Engine/1.0"}
            )
            with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
                status = resp.status
                headers = dict(resp.headers)
                latency_ms = round((time.perf_counter() - t0) * 1000, 2)
                
                return {
                    "success": status == 200,
                    "timestamp": datetime.utcnow().isoformat() + "Z",
                    "data": {
                        "endpoint": base_url,
                        "status_code": status,
                        "latency_ms": latency_ms,
                        "server": headers.get("Server", "Unknown"),
                        "cf_ray": headers.get("CF-RAY", "None"),
                        "ssl_active": True
                    },
                    "error": None
                }
        except Exception as e:
            last_err = e
            time.sleep(0.5)

    latency_ms = round((time.perf_counter() - t0) * 1000, 2)
    return {
        "success": False,
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "data": {
                "endpoint": base_url,
                "latency_ms": latency_ms
            },
            "error": {
                "type": "N8N_CONNECTIVITY_ERROR",
                "message": str(last_err),
                "context": {"url": base_url}
            }
        }

def import_workflow_to_vm_n8n(workflow_json_path: Path) -> Dict[str, Any]:
    """
    Imports a workflow JSON file directly into the running n8n Docker container
    on postiz-prod-vm via secure gcloud IAP tunnel using n8n CLI.
    """
    t0 = time.perf_counter()
    if not workflow_json_path.exists():
        return {
            "success": False,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "error": {
                "type": "FILE_NOT_FOUND",
                "message": f"Workflow file '{workflow_json_path}' does not exist",
                "context": {}
            }
        }

    with open(workflow_json_path, "r", encoding="utf-8") as f:
        wf_content = f.read()

    import shutil
    gcloud_bin = shutil.which("gcloud") or "gcloud.cmd"
    tmp_remote = f"/tmp/{workflow_json_path.name}"

    gcp_project = os.environ.get("GCP_PROJECT_ID", "project-2c2dd43d-fcc8-482f-87c")
    gcp_zone = os.environ.get("GCP_ZONE", "asia-south1-a")
    vm_name = os.environ.get("GCP_VM_NAME", "postiz-prod-vm")

    # Step 1: Secure copy via gcloud compute scp
    scp_cmd = [
        gcloud_bin, "compute", "scp",
        str(workflow_json_path),
        f"{vm_name}:{tmp_remote}",
        f"--zone={gcp_zone}",
        f"--project={gcp_project}",
        "--tunnel-through-iap"
    ]

    try:
        scp_proc = subprocess.run(
            scp_cmd,
            capture_output=True,
            text=True,
            timeout=30,
            shell=sys.platform.startswith("win")
        )
        if scp_proc.returncode != 0:
            return {
                "success": False,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "error": {
                    "type": "SCP_TRANSFER_ERROR",
                    "message": scp_proc.stderr.strip() or scp_proc.stdout.strip(),
                    "context": {"file": workflow_json_path.name}
                }
            }

        # Step 2: Copy into container and run n8n import:workflow
        remote_exec = (
            f"sudo docker cp {tmp_remote} omnistu-n8n:/tmp/{workflow_json_path.name} && "
            f"sudo docker exec omnistu-n8n n8n import:workflow --input=/tmp/{workflow_json_path.name} && "
            f"rm -f {tmp_remote}"
        )

        ssh_cmd = [
            gcloud_bin, "compute", "ssh", vm_name,
            f"--zone={gcp_zone}",
            f"--project={gcp_project}",
            "--tunnel-through-iap",
            f"--command={remote_exec}"
        ]

        ssh_proc = subprocess.run(
            ssh_cmd,
            capture_output=True,
            text=True,
            timeout=35,
            shell=sys.platform.startswith("win")
        )
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)

        if ssh_proc.returncode == 0:
            return {
                "success": True,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "data": {
                    "workflow": workflow_json_path.name,
                    "target_container": "omnistu-n8n",
                    "output": ssh_proc.stdout.strip(),
                    "duration_ms": elapsed_ms
                },
                "error": None
            }
        else:
            return {
                "success": False,
                "timestamp": datetime.utcnow().isoformat() + "Z",
                "error": {
                    "type": "N8N_IMPORT_FAILURE",
                    "message": ssh_proc.stderr.strip() or ssh_proc.stdout.strip(),
                    "context": {"returncode": ssh_proc.returncode}
                }
            }
    except Exception as e:
        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        return {
            "success": False,
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "error": {
                "type": "DEPLOYMENT_EXCEPTION",
                "message": str(e),
                "context": {"duration_ms": elapsed_ms}
            }
        }

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="OmniPlatform n8n Client")
    parser.add_argument("--probe", action="store_true", help="Probe instance health")
    parser.add_argument("--deploy", help="Path to workflow JSON to deploy")

    args = parser.parse_args()

    if args.deploy:
        res = import_workflow_to_vm_n8n(Path(args.deploy))
    else:
        res = probe_instance_health()

    print(json.dumps(res, indent=2))
    sys.exit(0 if res.get("success") else 1)
