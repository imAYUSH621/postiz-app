"""
OmniStu Content Intake & Deduplication Watcher
==============================================
Monitors raw content drops (user clips, friend submissions, Telegram bot downloads),
verifies transfer completeness, computes SHA256 checksums to eliminate duplicates,
stages campaigns with unique IDs, and dispatches to n8n / Postiz.
"""

import os
import sys
import time
import json
import hashlib
import shutil
import argparse
from datetime import datetime
from typing import Dict, Any, Optional

ALLOWED_EXTENSIONS = {".mp4", ".mov", ".avi", ".mkv", ".png", ".jpg", ".jpeg", ".webp"}

def compute_sha256(filepath: str, block_size: int = 65536) -> str:
    hasher = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(block_size), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def is_file_stable(filepath: str, check_interval_sec: float = 1.0) -> bool:
    """Verifies that a file is done uploading by checking that its size remains constant."""
    try:
        size1 = os.path.getsize(filepath)
        time.sleep(check_interval_sec)
        size2 = os.path.getsize(filepath)
        return size1 == size2 and size1 > 0
    except (OSError, FileNotFoundError):
        return False

def process_intake(
    intake_dir: str,
    staging_dir: str,
    ledger_path: str,
    webhook_url: Optional[str] = None
) -> Dict[str, Any]:
    os.makedirs(intake_dir, exist_ok=True)
    os.makedirs(staging_dir, exist_ok=True)
    
    # Load or initialize processed checksum ledger
    processed_ledger = {}
    if os.path.exists(ledger_path):
        try:
            with open(ledger_path, "r", encoding="utf-8") as f:
                processed_ledger = json.load(f)
        except Exception:
            processed_ledger = {}

    processed_count = 0
    skipped_count = 0
    new_campaigns = []

    for filename in os.listdir(intake_dir):
        ext = os.path.splitext(filename)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            continue

        raw_path = os.path.join(intake_dir, filename)
        if not os.path.isfile(raw_path):
            continue

        if not is_file_stable(raw_path):
            print(f"[INTAKE] File {filename} is still writing/uploading, skipping this cycle.")
            continue

        file_hash = compute_sha256(raw_path)
        if file_hash in processed_ledger:
            print(f"[DEDUP] File {filename} (hash {file_hash[:12]}...) was already processed on {processed_ledger[file_hash]['processed_at']}. Skipping.")
            skipped_count += 1
            continue

        # Create unique campaign
        timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
        campaign_id = f"CMP_{timestamp_str}_{file_hash[:8]}"
        campaign_dir = os.path.join(staging_dir, campaign_id)
        os.makedirs(campaign_dir, exist_ok=True)

        target_path = os.path.join(campaign_dir, filename)
        shutil.copy2(raw_path, target_path)

        manifest = {
            "campaign_id": campaign_id,
            "original_filename": filename,
            "staged_file": target_path,
            "sha256": file_hash,
            "size_bytes": os.path.getsize(target_path),
            "media_type": "video" if ext in {".mp4", ".mov", ".avi", ".mkv"} else "image",
            "created_at": datetime.now().isoformat(),
            "status": "STAGED",
            "metadata": {
                "source": "intake_watcher",
                "suggested_destinations": [
                    "ig_omnistu_main",
                    "ig_omnistu_tech",
                    "li_omnistu_company",
                    "yt_omnistu_shorts"
                ]
            }
        }

        manifest_file = os.path.join(campaign_dir, "manifest.json")
        with open(manifest_file, "w", encoding="utf-8") as mf:
            json.dump(manifest, mf, indent=2)

        # Update ledger
        processed_ledger[file_hash] = {
            "campaign_id": campaign_id,
            "filename": filename,
            "processed_at": datetime.now().isoformat()
        }
        processed_count += 1
        new_campaigns.append(manifest)
        print(f"[SUCCESS] Staged campaign {campaign_id} for {filename}")

    # Persist ledger
    with open(ledger_path, "w", encoding="utf-8") as f:
        json.dump(processed_ledger, f, indent=2)

    return {
        "processed": processed_count,
        "skipped_duplicates": skipped_count,
        "new_campaigns": new_campaigns
    }

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="OmniStu Intake Watcher")
    parser.add_argument("--intake", default="./content_intake", help="Watched incoming folder")
    parser.add_argument("--staging", default="./staged_campaigns", help="Staged campaign output folder")
    parser.add_argument("--ledger", default="./intake_ledger.json", help="Persistent deduplication ledger")
    args = parser.parse_args()

    result = process_intake(args.intake, args.staging, args.ledger)
    print(json.dumps(result, indent=2))
