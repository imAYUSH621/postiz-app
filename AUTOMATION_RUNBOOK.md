# AUTOMATION_RUNBOOK.md — OmniStu Marketing Automation Operations Guide

> **Target Audience:** DevOps, Platform Engineers, and Marketing Automation Operators  
> **Infrastructure Target:** GCP VM (`postiz-prod-vm`, `asia-south1-a`) + Local OmniStu Ingestion Engine  
> **Last Verified:** 2026-10-16  

---

## 1. Quick Reference: Daily Operational Cheatsheet

| Task | Command | Expected Output / SLA |
|:---|:---|:---|
| **Start Publishing Engine** | `gcloud compute instances start postiz-prod-vm --zone=asia-south1-a` | State: `RUNNING` (~30s) |
| **Open Unified UI Tunnel** | `gcloud compute ssh postiz-prod-vm --zone=asia-south1-a --tunnel-through-iap --ssh-flag="-L 4007:localhost:4007 -L 8080:localhost:8080 -L 5678:localhost:5678 -N"` | Access Postiz (`:4007`), Temporal (`:8080`), n8n (`:5678`) |
| **Verify System Health** | `python verify_postiz_deployment.py http://localhost:4007` | 100% checks passed |
| **Run Intake Watcher** | `python omnistu_intake_watcher.py` | Watching `./incoming_media/` |
| **Generate Carousel** | `python omnistu_carousel_generator.py` | PNG slides + PDF in `./test_carousels/` |
| **Stop Engine (Zero-Spend)** | `gcloud compute instances stop postiz-prod-vm --zone=asia-south1-a` | State: `TERMINATED` (0.00 USD/hr compute) |

---

## 2. Infrastructure Lifecycle Management

### 2.1 Starting the Cloud Publishing Engine
Due to local ISP port 22 blocking, all administrative communication routes securely through Google Cloud Identity-Aware Proxy (IAP):

```powershell
# 1. Start the Compute Engine instance
gcloud compute instances start postiz-prod-vm --zone=asia-south1-a

# 2. Confirm RUNNING status
gcloud compute instances list --filter="name=postiz-prod-vm"
```

### 2.2 Accessing the Dashboards (Unified IAP Tunnel)
To securely access Postiz, Temporal UI, and n8n without opening any public HTTP firewall ports:

```powershell
# Forward local ports 4007, 8080, and 5678 to the VM
gcloud compute ssh postiz-prod-vm --zone=asia-south1-a --tunnel-through-iap --ssh-flag="-L 4007:localhost:4007 -L 8080:localhost:8080 -L 5678:localhost:5678 -N"
```
- **Postiz App Dashboard:** [http://localhost:4007](http://localhost:4007)
- **Temporal Workflow & Queue UI:** [http://localhost:8080](http://localhost:8080)
- **n8n Automation Engine:** [http://localhost:5678](http://localhost:5678)
```
*Access in browser:* [http://localhost:4007](http://localhost:4007)

### 2.3 Postiz Docker Service Commands (Inside VM)
To execute administrative tasks inside the VM:

```bash
# Connect to VM shell
gcloud compute ssh postiz-prod-vm --zone=asia-south1-a --tunnel-through-iap

# Check service status
cd /opt/postiz
sudo docker compose ps

# View live service logs
sudo docker compose logs -f postiz

# Restart stack
sudo docker compose down && sudo docker compose up -d
```

---

## 3. Local Media Ingestion & Staging Operations

### 3.1 Operating `omnistu_intake_watcher.py`
The intake watcher monitors `./incoming_media/` for new raw video or image assets provided by creators or founders.

```powershell
# Launch intake watcher
python omnistu_intake_watcher.py
```

**Operating Invariants:**
1. **Stability Window:** The watcher waits until file size is unchanged for ≥3 seconds before processing to prevent partial-upload ingestion.
2. **SHA256 Deduplication:** If the exact file content has already been staged, it skips with `[DEDUP]` notice.
3. **Atomic Staging:** Assets are moved to `./staged_campaigns/CMP_<timestamp>_<hash>/` with a structured `manifest.json`.

---

## 4. Local Graphic & Carousel Generation

### 4.1 Operating `omnistu_carousel_generator.py`
To generate social-ready carousels (1080x1350 PNG slides and multi-page LinkedIn PDF) without burning paid video or image generation API tokens:

```powershell
# Generate default showcase carousel
python omnistu_carousel_generator.py

# Programmatic invocation from Python / n8n:
from omnistu_carousel_generator import OmniStuCarouselEngine, CarouselSlideConfig

engine = OmniStuCarouselEngine()
slides = [
    CarouselSlideConfig(title="Headline", subtitle="Context", body_points=["Point 1", "Point 2"], slide_type="content")
]
engine.generate_carousel(slides, output_dir="./output_carousel")
```

---

## 5. n8n Workflow Management

All workflows reside in `./n8n_workflows/` and can be imported directly into any self-hosted n8n instance:

1. **Workflow A (`workflow_a_video_intake.json`):**
   - **Trigger:** Webhook or file watcher event from `./staged_campaigns/`.
   - **Action:** Generates 9 platform-specific captions/hooks using configured LLM (Groq/NVIDIA/Gemini), formats video metadata, schedules on Postiz via API, and posts confirmation to Telegram.
2. **Workflow B (`workflow_b_product_carousel.json`):**
   - **Trigger:** Webhook from OmniStu backend (product release / seller campaign).
   - **Action:** Executes local Pillow generator, bundles 1080x1350 PNGs, uploads to Postiz, dispatches to Instagram carousel and LinkedIn document.
3. **Workflow C (`workflow_c_reconciliation.json`):**
   - **Trigger:** Cron schedule (every 15 minutes).
   - **Action:** Polls Postiz status for pending/failed jobs. Enforces bounded exponential backoff (max 3 retries). If failures persist, fires critical alert to Telegram.

---

## 6. Backup, Persistence & Disaster Recovery

### 6.1 Database Persistence
PostgreSQL 17 and Redis data are bound to Docker named volumes:
- `postiz_postgres_data`
- `postiz_redis_data`
- `postiz_uploads`

Data persists across container stops, VM restarts, and system updates.

### 6.2 Manual Database Backup
To create a clean SQL dump of the Postiz database:
```bash
sudo docker exec -t postiz-postgres pg_dumpall -c -U postiz > /opt/postiz/backup_$(date +%Y%m%d_%H%M%S).sql
```

### 6.3 Restoring from Backup
```bash
cat backup_YYYYMMDD_HHMMSS.sql | sudo docker exec -i postiz-postgres psql -U postiz -d postiz
```

---

## 7. Cloud Cost Containment & Zero-Spend Protocol

To ensure cloud bills remain at $0.00/hr compute charges:

```powershell
# Stop instance immediately after scheduling batches
gcloud compute instances stop postiz-prod-vm --zone=asia-south1-a

# Verify state is TERMINATED
gcloud compute instances describe postiz-prod-vm --zone=asia-south1-a --format="get(status)"
# Expected output: TERMINATED
```

> **Financial Transparency:** While compute is paused, the 20GB Standard Persistent Disk incurs ~$0.80/month to preserve OS and database state. To eliminate all storage charges completely, create a disk snapshot and delete the VM disk when paused for long periods.
