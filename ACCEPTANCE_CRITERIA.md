# ACCEPTANCE_CRITERIA.md: Automated Verification Contracts

## Numbered Verification Contracts

- **AC-1 (GCP Infrastructure Provisioning):**
  Given an active GCP billing-enabled project (`project-2c2dd43d-fcc8-482f-87c`),
  When the automated provisioner is executed,
  Then an `e2-medium` instance named `postiz-prod-vm` in `asia-south1-a` is provisioned with Docker and Docker Compose installed.

- **AC-2 (Postiz Stack Container Health):**
  Given `postiz-prod-vm`,
  When Docker Compose launches `ghcr.io/gitroomhq/postiz-app:latest`, PostgreSQL 17, and Redis 7.2,
  Then all containers report healthy status and port 4007 responds with HTTP 200.

- **AC-3 (Postiz API Endpoint Verification):**
  Given the running Postiz service,
  When querying the internal API root, Swagger docs, or public auth endpoints,
  Then the service returns valid responses with expected headers and schemas.

- **AC-4 (Local Ingestion & Deduplication Watcher):**
  Given an intake folder for video/image assets,
  When a new media asset is uploaded or dropped,
  Then `omnistu_intake_watcher.py` validates the MIME type, calculates the SHA256 checksum, avoids duplicate processing, and stages it for workflow consumption.

- **AC-5 (Zero-Cost Carousel & Motion Graphic Engine):**
  Given a structured product input (title, price, bullets, seller highlight),
  When `omnistu_carousel_generator.py` is invoked,
  Then it renders high-resolution 1080x1350 multi-slide PNG carousel images and vertical motion video clips with zero third-party API expense.

- **AC-6 (n8n Workflow Graph Integrity):**
  Given the exported n8n workflow blueprints (`workflow_a_video_intake.json`, `workflow_b_product_carousel.json`, `workflow_c_reconciliation.json`),
  When parsed and schema-validated,
  Then they contain all required nodes, triggers, error catchers, and Postiz API dispatch blocks.

- **AC-7 (Persona-Owned Channel Routing & Scheduling):**
  Given a verified persona-to-Postiz integration registry,
  When a campaign is scheduled,
  Then each destination must belong to the requested persona, use the matching platform, receive its approved content variant, and fit that channel's explicit cadence policy. Schedule offsets are deterministic planning values and must never be used to bypass rate limits or enforcement.

- **AC-8 (Adversarial Error Handling & Bounded Retry):**
  Given simulated 429 rate limit or 503 gateway errors from Postiz or social endpoints,
  When the retry mechanism executes,
  Then it applies exponential backoff, ceases retries after exactly 3 attempts, and logs an operator alert.

- **AC-9 (Deterministic Cost Containment & VM Stop):**
  Given completion of all automated validation tests,
  When the shutdown command is executed,
  Then `postiz-prod-vm` transitions to `TERMINATED` state and zero running compute charges are incurred.

- **AC-10 (n8n Cloud Engine Live Integration):**
  Given the GCP VM `postiz-prod-vm`,
  When Nginx and Docker are configured,
  Then `https://n8n.omnistu.com` serves the live n8n editor over HTTPS with `WEBHOOK_URL=https://n8n.omnistu.com/` and execution pruning enabled.

- **AC-11 (Multi-Industry Hardened Workflow Library):**
  Given 17 high-recurring-revenue industries (E-Commerce/D2C, Real Estate/Leads, Healthcare/Clinics, Finance/Invoicing, Content Autopilot, Support AI Triage, HR/Hiring, Restaurants/Hospitality, Agentic AI Swarms, LegalTech/Contracts, Logistics/Freight, Cybersecurity/SOC, Chartered Accountancy/CPA, Automotive Dealerships, EdTech/Academies, Insurance Brokerages/Claims, Fitness Studios/Gyms),
  When inspecting `omni_platform/workflows/`,
  Then each industry contains production-grade, 100% valid n8n workflow definitions (33 workflows total) with complete node connections, schema validation, and parameter pinning.

- **AC-12 (Contract Enforcement & JSON Schema Validation):**
  Given versioned JSON schemas (`workflow_contract.schema.json`, `client_config.schema.json`),
  When all workflows are evaluated by `omni_workflow_validator.py`,
  Then 100% of workflows pass contract validation with zero orphaned nodes, zero cyclic loops, and valid node types.

- **AC-13 (Fast Configuration Engine & Client Compiler):**
  Given client specific configuration (e.g. brand name, CRM webhook, WhatsApp phone number, Postiz token, discount percentage),
  When `omni_config_engine.py` is invoked with `--template <workflow> --config <client_config>`,
  Then it compiles a production-ready, client-customized n8n workflow JSON in under 500 milliseconds.

- **AC-14 (Instant n8n REST API Deployment & Activation):**
  Given a running n8n instance (`https://n8n.omnistu.com`),
  When `omni_n8n_client.py` deploys a compiled workflow via REST API,
  Then the workflow is pushed, validated, and reports HTTP 200/201 without manual GUI drag-and-drop.

- **AC-15 (Adversarial Simulation & Dry-Run Test Harness):**
  Given simulated inputs (abandoned checkouts, inbound real-estate leads, patient appointments, overdue invoices, support tickets, resumes, contract risks, freight RFQs, phishing threats, war room debates, RFP proposals, churn indicators, CA tax intake, auto trade-in, edtech drop-off, insurance FNOL, fitness trial pass),
  When executed against `omni_lead_simulator.py`,
  Then all 19 transformation branches, SLA timers, jitter logic, and fallback alerts trigger deterministically in under 5ms.

- **AC-16 (Client Fast-Onboarding Playbook & SOP):**
  Given a new client with an un-automated legacy setup (Google Sheet, basic CRM, manual emails),
  When consulting `CLIENT_FAST_ONBOARDING_SOP.md`,
  Then clear 15-minute integration steps are provided enabling immediate delivery of business value.

- **AC-17 (Recurring Revenue Offer & Pricing Matrix):**
  Given the business model for indefinite monthly recurring revenue (MRR),
  When reviewing `RECURRING_REVENUE_OFFER_MATRIX.md`,
  Then explicit pricing tiers, SLA guarantees, ROI calculations ($ saved vs $ charged), and upsell paths are documented.

- **AC-18 (Rule 28 Independent Quality Audit):**
  Given all workflows, schemas, engines, and playbooks,
  When audited by an independent reviewer subagent,
  Then all quality, architectural, security, and invariant metrics achieve score >= 90/100.

- **AC-19 (Turnkey Vertical Operations & Dedicated Suite Dashboards):**
  Given the requirement to package automations as complete products rather than isolated scripts,
  When inspecting `omni_platform/dashboards/`,
  Then both the unified master suite (`turnkey_vertical_operations_dashboard.html`) and dedicated vertical applications (`ca_cpa_practice_os.html`, `healthcare_clinic_os.html`, `edtech_academy_os.html`, `insurance_brokerage_os.html`, `automotive_dealership_os.html`) provide responsive, zero-dependency white-labeled operations portals with domain-specific tabs, zero raw workflow leaks, real-time client simulators, and 100% full SaaS feature parity.

- **AC-20 (Complete Vertical OS Product Portfolio - Top 10 Enterprise Verticals):**
  Given the requirement for full product parity across all major enterprise sectors,
  When inspecting `omni_platform/dashboards/`,
  Then 10 dedicated standalone vertical operating systems exist (`ca_cpa_practice_os.html`, `healthcare_clinic_os.html`, `edtech_academy_os.html`, `insurance_brokerage_os.html`, `automotive_dealership_os.html`, `realty_brokerage_os.html`, `freight_logistics_os.html`, `legaltech_contract_os.html`, `fitness_gym_os.html`, `ecommerce_d2c_os.html`), each featuring 4-5 domain-specific product modules, active Kanban pipelines, real-time calculators, client touchpoint simulators, and 0 raw workflow terminology.

- **AC-21 (Role-Based Portal Separation: Staff Admin OS vs End-Consumer Client Portal):**
  Given the need to prevent end customers from seeing internal firm queues, margins, or dead-letter recovery,
  When running `omni_portal_generator.py`,
  Then every compiled client distribution automatically packages:
  1. `index.html`: Dedicated Staff Admin Operations Suite.
  2. `client_portal.html`: Dedicated End-Consumer Self-Service Vault (256-bit encrypted slip/document upload, visual 4-step progress tracker, 1-click contactless invoices/retainers, cryptographic download dockets).
  3. `launch_portal.bat` & `launch_client_portal.bat`: Independent 1-click launchers.
  4. `DEPLOYMENT_MANIFEST.json`: Explicit `role_based_portals` mapping.
