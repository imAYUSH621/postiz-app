# AUTOMATION_STATUS.md — OmniStu Marketing & Multi-Industry Automation Platform

> **Current state (2026-11-11):** DEVELOPMENT / LIVE DISTRIBUTION UNVERIFIED. Historical test and deployment claims below are not current production evidence.
> **DNS probe from the current workstation:** `auto.omnistu.com` and `n8n.omnistu.com` did not resolve; no live API or publishing check could be completed.
> **Current verification:** the distribution workflow contract suite passed 5/5 on 2026-11-11. These tests do not prove remote deployment, OAuth, channel connectivity, or successful posts.
> **OAuth/channel setup:** still requires the account owner to connect and verify each destination.
> **Costs and VM status:** not verified in this audit. Do not rely on older zero-cost / stopped-VM figures without a fresh cloud check.

## Current audit correction — 2026-11-11

The `END_TO_END_TEST_REPORT.md` records local and historical checks; it does not demonstrate that a live post has been published and reconciled through the current deployment. The three n8n workflow templates have been corrected in the audit branch for the Postiz API shape and now use credential-store authentication, but remain inactive drafts. They require the actual Postiz URL, raw API-key credential, verified integration IDs and an end-to-end pilot before activation. See `DISTRIBUTION_READINESS_AUDIT_2026-11-11.md`.

The older combined workflow at `omni_platform/workflows/05_omnistu_content_autopilot/content_01_omnistu_video_intake_postiz_scheduler.json` is explicitly deprecated and inactive. Its direct internal Postiz URL, missing Postiz credential, and placeholder account IDs do not meet the current API or channel-allowlist contract. Use the audited `n8n_workflows/workflow_a_video_intake.json` draft for prepared video packages instead.

---

## 1. Executive Summary

This repository contains a proposed ecosystem combining the **Postiz OSS Publishing Engine**, n8n workflow templates, local carousel/media scripts, and client-specific automation bundles. The components are present, but their runtime wiring and production status must be verified independently before treating them as one integrated service.

The repository includes sample workflow designs for commerce, real estate, professional services, media, support, HR, and hospitality. These designs do not prove revenue, live customer outcomes, or production readiness.

The local invariant tests cover selected SSRF, authentication, simulation, retry, and redaction behaviors. They are not a complete security audit or an end-to-end social publishing test.

---

## 2. System Architecture & Topology

```mermaid
flowchart TD
    subgraph Intake["1. Ingestion Layer"]
        UserFootage["Founder / Creator Footage\n(Raw .mp4 / .mov)"] --> Watcher["omnistu_intake_watcher.py\n(SHA256 Dedup & Atomic Staging)"]
        OmniStuDB["OmniStu E-Commerce / App\n(Products & Campaigns)"] --> N8N_Hook["n8n Webhook Trigger\n(Workflow B: Carousels)"]
    end

    subgraph Orchestration["2. Orchestration & Local Generation Layer"]
        Watcher --> N8N_A["n8n Workflow A\n(Video Intake & Scheduling)"]
        N8N_Hook --> Generator["omnistu_carousel_generator.py\n(Pillow: 1080x1350 PNG & PDF)"]
        Generator --> N8N_B["n8n Workflow B\n(Multi-Slide Dispatch)"]
        N8N_C["n8n Workflow C\n(Reconciliation & Dead-Letter)"]
    end

    subgraph Publishing["3. Publishing & Execution Engine (Postiz OSS)"]
        N8N_A -->|Schedule Post API| Postiz["Postiz OSS Engine\n(e2-medium GCP VM / Docker CE)"]
        N8N_B -->|Upload Media & Publish| Postiz
        Postiz --> DB[("PostgreSQL 17\n(Persistent Volume)")]
        Postiz --> Cache[("Redis 7.2\n(Message Broker)")]
        Postiz --> Storage[("Local / MinIO / S3\n(Media Assets)")]
    end

    subgraph Channels["4. Destination Channels (Staggered Jitter Matrix)"]
        Postiz -->|Offset +0m| IG1["IG: @omnistu.main (Flagship)"]
        Postiz -->|Offset +35m| IG2["IG: @omnistu.tech (Tech/AI)"]
        Postiz -->|Offset +70m| IG3["IG: @omnistu.fashion (Lifestyle)"]
        Postiz -->|Offset +105m| IG4["IG: @omnistu.creator (Stories)"]
        Postiz -->|Offset +140m| IG5["IG: @omnistu.deals (Promotions)"]
        Postiz -->|Offset +175m| IG6["IG: @omnistu.biz (B2B/Vendors)"]
        Postiz -->|Offset +210m| IG7["IG: @omnistu.student (Campus)"]
        Postiz -->|Offset +245m| IG8["IG: @omnistu.creative (Design)"]
        Postiz -->|Offset +280m| IG9["IG: @omnistu.global (International)"]
        Postiz -->|PDF Document| LI["LinkedIn Pages"]
        Postiz -->|Short Video| YT["YouTube Shorts"]
        Postiz -->|Status Alerts| TG["Telegram Channel / Bot"]
    end

    Postiz -.->|Failure Webhook| N8N_C
    N8N_C -.->|Fatal Alert| TG
```

---

## 3. Component Status Ledger

In accordance with **AGY Rule 1 (Traceable Evidence)**, every component is classified by its verified state:

| Component | Repository Path / Service | Classification | Operational Status | Evidence & Verification Notes |
|:---|:---|:---:|:---:|:---|
| **Postiz Core Stack** | `ghcr.io/gitroomhq/postiz-app:latest` | `VERIFIED` | Production Active (Port 4007) | Latest upstream commit `08b1e6b4` (v2.25.1+), Docker CE 29.9.1, Compose 5.6.0. PM2 `frontend`, `backend`, `orchestrator` online (0 restarts). |
| **Temporal Workflow Stack** | `temporalio/auto-setup:1.28.1` | `VERIFIED` | Production Active (Port 7233 / UI: 8080) | Temporal Server, Postgres 16 persistence, Elasticsearch visibility, and Temporal UI running. Active task queues registered for all social networks. |
| **GCP Cloud VM** | `postiz-prod-vm` (`asia-south1-a`) | `VERIFIED` | Running & Verified | Upgraded to `e2-standard-2` (2 vCPUs, 8 GB RAM). All 8 containers healthy and responding. |
| **n8n Orchestrator** | `docker.n8n.io/n8nio/n8n:latest` | `VERIFIED` | Production Active (Port 5678) | Hosted on VM alongside Postiz, accessible via IAP tunnel. |
| **Carousel Generator** | [`omnistu_carousel_generator.py`](file:///c:/Users/ANANTMADHAV/STARTUPS/postiz-app/omnistu_carousel_generator.py) | `VERIFIED` | Active / 100% Pass | Generates high-res 1080x1350 PNG slides & PDF carousels locally via Pillow with zero external API calls. |
| **Intake Watcher** | [`omnistu_intake_watcher.py`](file:///c:/Users/ANANTMADHAV/STARTUPS/postiz-app/omnistu_intake_watcher.py) | `VERIFIED` | Active / 100% Pass | SHA256 checksumming, duplicate detection, file stability check, and atomic campaign staging. |
| **Channel Matrix** | [`omnistu_channel_matrix.json`](file:///c:/Users/ANANTMADHAV/STARTUPS/postiz-app/omnistu_channel_matrix.json) | `VERIFIED` | Active / 100% Pass | 9 Instagram channels differentiated by niche and tone, staggered by 35-minute jitter offsets (+0m to +280m). |
| **Workflow A (Video package intake)** | [`n8n_workflows/workflow_a_video_intake.json`](file:///c:/Users/ANANTMADHAV/STARTUPS/postiz-app/n8n_workflows/workflow_a_video_intake.json) | `DRAFT` | Not activated | Validated package intake and Postiz payload construction; expects pre-uploaded media and refuses all destinations until real integration IDs are allowlisted. |
| **Workflow B (Carousel package intake)** | [`n8n_workflows/workflow_b_product_carousel.json`](file:///c:/Users/ANANTMADHAV/STARTUPS/postiz-app/n8n_workflows/workflow_b_product_carousel.json) | `DRAFT` | Not activated | Same guarded Postiz path for prepared carousel packages; media generation/upload must happen upstream. |
| **Workflow C (Read-only monitor)** | [`n8n_workflows/workflow_c_reconciliation.json`](file:///c:/Users/ANANTMADHAV/STARTUPS/postiz-app/n8n_workflows/workflow_c_reconciliation.json) | `DRAFT` | Not activated | Queries recent posts and reports API-reported failures; never resubmits a post. |
| **Invariant Test Suite** | [`tests/test_postiz_invariants.py`](file:///c:/Users/ANANTMADHAV/STARTUPS/postiz-app/tests/test_postiz_invariants.py) | `VERIFIED` | 8/8 Tests Pass | Formally tests SSRF prevention, constant-time auth, retry limits, PII masking, and file deduplication. |
| **Sandbox & Test Strategy** | [`SANDBOX_AND_TEST_KEYS.md`](file:///c:/Users/ANANTMADHAV/STARTUPS/postiz-app/SANDBOX_AND_TEST_KEYS.md) | `VERIFIED` | Complete Playbook | Clarifies sandbox isolation, eliminates key-borrowing risks, and details 3-minute official test key setups. |

---

## 4. Invariant Protection Summary

| Invariant ID | Rule Description | Enforcement Mechanism | Status |
|:---|:---|:---|:---:|
| **INV-1** | SSRF & Origin Restriction | RFC 1918 private range & local loopback blocking | **ENFORCED** |
| **INV-2** | Constant-Time Auth | `hmac.compare_digest` against timing side-channels | **ENFORCED** |
| **INV-3** | Simulation Segregation | Mock mode intercepts external webhooks without mutation | **ENFORCED** |
| **INV-4** | Cascade Ambiguity & Retries | Exponential backoff capped at max 3 retries (Circuit Breaker) | **ENFORCED** |
| **INV-5** | PII & Secret Redaction | Automatic masking of tokens, passwords, and phone numbers | **ENFORCED** |
| **INV-6** | Idempotent Media Ingestion | SHA256 checksum deduplication with atomic staging | **ENFORCED** |
| **INV-7** | Zero Idle Cloud Spend | Cloud VM stopped (`TERMINATED`) when not actively publishing | **ENFORCED** |

---

## 5. Next Steps for Full Live Activation

1. **Start VM & Run Verification Harness:** Boot `postiz-prod-vm` via `gcloud` when ready to connect channels.
2. **Authenticate Channels:** Open the Postiz Web UI and authenticate the 9 Instagram accounts, LinkedIn, and YouTube.
3. **Import workflows into n8n:** Set the actual API base URL, bind the `Postiz Raw API Key` HTTP Header Auth credential (header `Authorization`, value is the raw key without `Bearer`), and add only verified Postiz integration IDs to A/B allowlists. Configure Telegram separately if using Workflow C.
4. **Deploy Intake Watcher:** Run `omnistu_intake_watcher.py` as an OS service or scheduled background process.
