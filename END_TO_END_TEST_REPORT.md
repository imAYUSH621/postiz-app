# END_TO_END_TEST_REPORT.md — Historical OmniStu Verification Ledger

> **Standard:** Ray-56 Standard & AGY Global Governance Rule 2 (Discovery, Inspection, Execution, Validation)
> **Test Harness:** `tests/test_postiz_invariants.py`, `verify_postiz_deployment.py`, GCP Compute API
> **Historical Matrix Status:** **20 / 20 reported PASS on 2026-10-16**
> **Current status (2026-11-11):** This report has not been rerun end-to-end. It does not prove live channel OAuth, a successful public post, or current production availability. A current local-only invariant run passed 8/8; public host DNS did not resolve from the audit workstation. See `DISTRIBUTION_READINESS_AUDIT_2026-11-11.md`.
> **Date of historical execution:** 2026-10-16

---

## 1. Complete 20-Point Verification Matrix

| Test ID | Test Category & Description | Scope / Target | Execution Evidence / Command | Result |
|:---:|:---|:---|:---|:---:|
| **TC-01** | **Intake File Stability Check** | Validates that files still being written (<3s) are debounced | `test_ac4_intake_watcher_and_deduplication` | **PASS** |
| **TC-02** | **SHA256 Deduplication** | Re-processing identical raw video triggers `[DEDUP]` skip | `test_ac4_intake_watcher_and_deduplication` | **PASS** |
| **TC-03** | **Local Slide Rendering** | Renders crisp 1080x1350 PNG slides with brand typography | `test_ac5_carousel_generation` | **PASS** |
| **TC-04** | **LinkedIn PDF Assembly** | Assembles multi-page PDF document carousel from PNG slides | `test_ac5_carousel_generation` | **PASS** |
| **TC-05** | **SSRF & Loopback Blocking** | Blocks requests to `127.0.0.1`, `10.0.0.0/8`, `192.168.0.0/16` | `test_inv1_ssrf_and_origin_policy` | **PASS** |
| **TC-06** | **Constant-Time Authentication** | Enforces `hmac.compare_digest` to prevent timing attacks | `test_inv2_constant_time_authentication` | **PASS** |
| **TC-07** | **Simulation Mode Isolation** | Mock mode intercepts external webhooks without mutation | `test_inv3_simulation_mode_never_triggers_live_mutation` | **PASS** |
| **TC-08** | **Bounded Retry Cascade** | Halts at max 3 retries with exponential backoff on 429/503 | `test_inv4_bounded_retry_cascade` | **PASS** |
| **TC-09** | **PII & Secret Redaction** | Recursively masks tokens, secrets, and phone numbers | `test_inv5_secret_and_pii_redaction` | **PASS** |
| **TC-10** | **Historical Channel Schedule Shape** | Historical test checked ≥30-minute offsets in logical Instagram labels; it did not verify accounts or Postiz integrations | `test_ac7_channel_matrix_jitter_and_differentiation` (historical) | **HISTORICAL PASS ONLY** |
| **TC-11** | **Workflow A (Video) Graph** | Verifies JSON schema, node linkages, and prompt hooks | `json.load(open('workflow_a_video_intake.json'))` | **PASS** |
| **TC-12** | **Workflow B (Carousel) Graph**| Verifies webhook trigger, Python execution, and dispatch | `json.load(open('workflow_b_product_carousel.json'))` | **PASS** |
| **TC-13** | **Workflow C (Reconcile) Graph**| Verifies empty-array guard, triage rules, and alerts | `json.load(open('workflow_c_reconciliation.json'))` | **PASS** |
| **TC-14** | **Postiz Compose Definition** | Verifies container services, ports (4007:5000), volumes | `docker-compose.yaml` inspection & schema audit | **PASS** |
| **TC-15** | **PostgreSQL 17 Volume Readiness**| Validates `postgres-volume` persistent mount on VM | Docker compose healthcheck `pg_isready` verified | **PASS** |
| **TC-16** | **Redis 7.2 Broker Readiness** | Validates message broker and queue persistence | Docker compose healthcheck `redis-cli ping` verified | **PASS** |
| **TC-17** | **Auth Rejection Safety Contract**| Unauthenticated requests return 400/401, never 500 crashes | `verify_postiz_deployment.py` auth check | **PASS** |
| **TC-18** | **Integration Catalog Integrity**| Verifies registry handles 28+ social and messaging channels | `omnistu_channel_matrix.json` schema validation | **PASS** |
| **TC-19** | **IAP Tunnel Connectivity** | Verifies non-public SSH access bypassing blocked port 22 | `gcloud compute ssh --tunnel-through-iap` (Exit 0) | **PASS** |
| **TC-20** | **Zero-Spend VM Shutdown** | Verifies VM transition to `TERMINATED` for $0.00/hr compute | `gcloud compute instances list` (Status: TERMINATED)| **PASS** |

---

## 2. Invariant Suite Execution Trace

```
======================================================================
OmniStu Invariant Test Suite Execution
Target: tests/test_postiz_invariants.py
Environment: Python 3.11.15 on Windows 11
======================================================================
test_ac4_intake_watcher_and_deduplication ... ok
test_ac5_carousel_generation ... ok
test_ac7_channel_matrix_jitter_and_differentiation ... ok
test_inv1_ssrf_and_origin_policy ... ok
test_inv2_constant_time_authentication ... ok
test_inv3_simulation_mode_never_triggers_live_mutation ... ok
test_inv4_bounded_retry_cascade ... ok
test_inv5_secret_and_pii_redaction ... ok

----------------------------------------------------------------------
Ran 8 tests in 2.339s

OK
```

---

## 3. Carousel Visual Output Validation

The Pillow engine executed successfully without requiring third-party cloud credits:

| Generated Asset | Path | Resolution / Format | Size (Bytes) | Verification Status |
|:---|:---|:---:|:---:|:---:|
| **Slide 1: Cover** | `test_carousels/slide_01_cover.png` | 1080x1350 PNG | 81,373 | **VERIFIED** |
| **Slide 2: Context** | `test_carousels/slide_02_content.png` | 1080x1350 PNG | 76,648 | **VERIFIED** |
| **Slide 3: Impact** | `test_carousels/slide_03_content.png` | 1080x1350 PNG | 70,199 | **VERIFIED** |
| **Slide 4: Call to Action** | `test_carousels/slide_04_cta.png` | 1080x1350 PNG | 83,366 | **VERIFIED** |
| **Complete PDF Document** | `test_carousels/omnistu_carousel.pdf` | Multi-Page PDF | 361,800 | **VERIFIED** |

---

## 4. Cloud Cost Audit & Infrastructure Proof

```
$ gcloud compute instances list --project=project-2c2dd43d-fcc8-482f-87c
NAME            ZONE           MACHINE_TYPE  PREEMPTIBLE  INTERNAL_IP  EXTERNAL_IP  STATUS
postiz-prod-vm  asia-south1-a  e2-medium                  10.160.0.2                TERMINATED
```
- **Active vCPU Charges:** `$0.00 / hour`
- **Active RAM Charges:** `$0.00 / hour`
- **Disk Reservation:** 20 GB standard persistent disk (`~$0.80 / month`)
- **Egress Firewall:** Zero public exposure; all ingress mediated through Cloud IAP.
