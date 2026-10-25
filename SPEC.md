# SPEC.md: OmniStu Autonomous Content Distribution Engine & Postiz Deployment

## 1. Problem Statement & Value Proposition
OmniStu requires a fully autonomous, cost-effective marketing and content publishing engine. The ecosystem spans 9 Instagram accounts, multiple LinkedIn pages, YouTube channels, and community channels. Commercial AI video generation APIs (Sora, Veo 3, Runway) are cost-prohibitive for high-frequency bulk publishing. The system solves this by:
1. Orchestrating content through self-hosted n8n workflows and self-hosted Postiz OSS on Google Cloud Platform.
2. Ingesting user/creator footage via watched folders or Telegram bot, and augmenting it with a 100% free local carousel-and-motion graphic generator.
3. Distributing platform-specific variants (hooks, captions, aspect ratios, CTAs) across all destination accounts with jittered scheduling to avoid spam penalties.
4. Keeping infrastructure expenses to zero/minimal by deploying on GCP, verifying thoroughly, and stopping the VM when idle.

## 2. Architectural Topology

```
+---------------------------------------------------------------------------------+
|                               OmniStu Source of Truth                            |
|       - Product Catalog / Seller Stories / Marketplace Campaigns                |
|       - Raw Assets (Creator Videos, Product Images, Pitch Hooks)                |
+---------------------------------------+-----------------------------------------+
                                        |
                                        v
+---------------------------------------------------------------------------------+
|                       Ingestion & Content Generation Layer                      |
|       - Intake Watcher: Watched Storage / Telegram Webhook                      |
|       - Automated Carousel & Motion Engine (HTML5/Canvas/FFmpeg - 100% Free)    |
|       - AI Copywriting Adapter: Tailored Hooks, Captions, Hashtags              |
+---------------------------------------+-----------------------------------------+
                                        |
                                        v
+---------------------------------------------------------------------------------+
|                      n8n Orchestration Engine (Self-Hosted)                     |
|       - Workflow A: Intake -> Variant Generation -> Postiz Publish               |
|       - Workflow B: Product Queue -> Auto Carousel -> Multi-Channel Scheduling  |
|       - Workflow C: Delivery Reconciliation, Idempotent Retries & Alerts        |
+---------------------------------------+-----------------------------------------+
                                        |
                                        v
+---------------------------------------------------------------------------------+
|                         Postiz OSS Publishing Engine                            |
|       - Hosted on GCP VM (Dockerized: Postiz + PostgreSQL + Redis)              |
|       - Internal REST API / MCP Relay / Scheduled Dispatcher                    |
|       - Multi-Channel Destination Registry:                                     |
|           * 9 Instagram Professional Accounts                                   |
|           * Multiple LinkedIn Organization Pages                                |
|           * YouTube Channel (Shorts & Standard)                                 |
|           * Telegram Channels & Communities                                     |
+---------------------------------------------------------------------------------+
```

## 3. Component Boundaries & Protocols
- **Ingestion**: File system watcher (`omnistu_intake_watcher.py`) with SHA256 deduplication and atomic staging.
- **Carousel & Motion Generator**: Local headless rendering engine generating 1080x1350 carousel PNGs and 1080x1920 MP4 vertical motion teasers.
- **Orchestration**: n8n Community edition JSON workflow definitions with versioned schemas.
- **Publishing**: Postiz API v1 (`http://<VM_IP>:4007/api`), authenticated via Bearer tokens.
- **Cloud Infrastructure**: GCP Compute Engine instance (`e2-medium`, Ubuntu 24.04 LTS) in `asia-south1-a`, started for deployment and stopped after verification.

## 4. Explicit Non-Goals (Out of Scope)
- No paid third-party generative video APIs without explicit budget confirmation.
- No public open proxy endpoints or hardcoded OAuth credentials in repository files.
- No continuous 24/7 VM billing when not actively executing batches; VM is managed deterministically.
- No multi-channel duplicate spam posting (each account receives scheduled, jittered, tailored variants).

## 5. OmniWorkflow Platform Architecture & Multi-Industry Engine
The system evolves into an enterprise-grade automation agency platform (`omni_platform`) designed to capture high Monthly Recurring Revenue (MRR) by solving high-friction operational pain points for clients across key industries:

1. **E-Commerce & D2C Brands**:
   - Abandoned checkout recovery over WhatsApp with dynamic incentive codes.
   - Post-purchase review harvesting & automated video testimonial staging.
   - Low-inventory automated reorder alerts & supplier Purchase Order generation.
2. **Real Estate & High-Ticket Lead Gen**:
   - 60-Second inbound lead enrichment, scoring, and instant WhatsApp booking.
   - Automated property dossier compilation and multi-platform listing syndication.
   - Long-cycle stale lead nurturing with personalized market intelligence drips.
3. **Healthcare, Dental & Wellness Clinics**:
   - Patient appointment reminders, 2-way confirmation, and no-show shields.
   - Pre-consultation digital intake, medical questionnaire sync, and consent tracking.
4. **Finance, Legal & Professional Services (MSMEs)**:
   - Automated milestone invoice generation, payment reconciliation, and friendly dunning.
   - Instant client onboarding vaults, mutual NDA dispatch, and secure cloud staging.
5. **OmniStu Content & Media Autopilot**:
   - Full Postiz-integrated autonomous multi-channel distribution across 9 Instagram accounts, LinkedIn, YouTube, and Telegram.
6. **Customer Support & Service Desk (Cross-Industry)**:
   - Omnichannel AI support triage, sentiment routing, and high-priority escalation bridges.
7. **HR, Talent Acquisition & Staffing**:
   - Resume parsing, criteria matching scorecard, and automated candidate interview links.
8. **Hospitality & Restaurants**:
   - VIP table reservations, post-visit Google review boosters, and negative feedback shields.
9. **Agentic AI Swarms (Cutting-Edge Multi-Agent Orchestration)**:
   - Autonomous SDR Deep Prospecting & Hyper-Personalized Outreach (`agent_01`).
   - Autonomous Support Copilot with Tool Calling (`agent_02`).
   - Autonomous SEO Content Factory with Postiz Sync (`agent_03`).
   - Crypto Whale Market Sentiment & Liquidity Risk Sentinel (`agent_04`).
   - Multi-Agent Competitive Intelligence War Room Swarm (`agent_05`).
   - Autonomous Enterprise B2B RFP & Tender Proposal Swarm (`agent_06`).
   - Autonomous Customer Churn Prevention & VIP Retention Swarm (`agent_07`).
   - Autonomous Multi-Platform Social Growth Engine with INV-7 Jitter (`agent_08`).
10. **LegalTech & Contract Compliance**:
   - Autonomous NDA & Contract Clause Risk Redline Analyzer (`legal_01`).
11. **Logistics, Freight & Supply Chain**:
   - Automated Freight Lane RFQ Pricing & Dispatcher (`logistics_01`).
12. **Cybersecurity & SOC Tier-1 Triage**:
   - Autonomous Phishing Incident Triage & Threat Intel Sentinel (`sec_01`).
13. **Chartered Accountancy & CPA Practice Management**:
   - Autonomous Tax Document Intake, AI OCR & Statutory Filing Sentinel (`ca_01`).

## 6. Fast-Configuration Setup & One-Click Integration Engine
To enable frictionless 15-minute client onboarding without manual canvas construction:
- **`omni_config_engine.py`**: Compiles customer business parameters (webhooks, brand voice, contact channels, discount policies) into production-ready n8n workflow blueprints in <500ms.
- **`omni_n8n_client.py`**: Deploys, updates, and activates workflows directly against the live n8n instance (`https://n8n.omnistu.com`) via authenticated REST APIs and Docker bridge.
- **`omni_workflow_validator.py`**: Enforces strict structural graph integrity, schema conformance, cyclic dependency prevention, and credential sanitization before deployment.
- **`omni_lead_simulator.py`**: Executes deterministic end-to-end dry-run tests with realistic client payloads across all 13 verticals and 15 simulation suites.

## 7. The Turnkey Vertical Operations Dashboard Template
To deliver complete **Turnkey Products rather than isolated tools**, the platform includes:
- **`omni_platform/dashboards/turnkey_vertical_operations_dashboard.html`**: A production-grade, white-labeled client portal and staff operations command dashboard. Provides real-time Kanban pipelines, zero-login mobile WhatsApp simulation, live n8n webhook event triggers, and branding customizers for all 13 verticals with zero per-seat licensing fees.
