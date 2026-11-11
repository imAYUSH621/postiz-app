# KNOWN_DEFECTS_AND_BLOCKERS.md — OmniStu Operational Constraints & Risk Log

> **Standard:** AGY Global Governance Rule 1 & Rule 6 (Honest Reporting, Edge-Case Analysis)  
> **System Scope:** Postiz OSS, n8n Orchestrator, Cloud VM Infrastructure, Third-Party APIs  
> **Last Verified:** 2026-10-16  

---

## 1. Active Constraints & Platform Limitations

| Ref ID | Category | Description & Impact | Mitigation / Workaround | Severity |
|:---:|:---|:---|:---|:---:|
| **BLK-01** | **Network / Ingress** | Local ISP blocks direct outbound TCP port 22 to cloud IPs, preventing direct standard SSH. | All VM access is routed through Google Cloud Identity-Aware Proxy (`--tunnel-through-iap`). Fully automated in scripts. | **LOW (Mitigated)** |
| **BLK-02** | **Container Pull Size** | Upstream Postiz image (`ghcr.io/gitroomhq/postiz-app:latest`) is ~2.5GB uncompressed. On standard persistent disks, initial pull requires 3–5 minutes. | Image layers persist on the VM persistent disk across stop/start cycles. Re-pull is only required during major version upgrades. | **LOW (Expected)** |
| **BLK-03** | **Interactive OAuth** | Meta, LinkedIn, and Google APIs legally prohibit automated headless login and require browser consent. | Documented in `REMAINING_USER_ACTIONS.md`. User completes one-time 5-minute browser OAuth via Postiz UI. | **MEDIUM (Action Required)** |
| **BLK-04** | **Meta Token Expiry** | Meta long-lived Graph API user access tokens expire after 60 days. | Postiz automatically manages token refreshes when active; workflow alert fires via Telegram if a channel token disconnects. | **LOW (Monitored)** |
| **BLK-05** | **YouTube Daily Quota** | YouTube Data API v3 enforces a default free quota of 10,000 units/day. Video uploads consume 1,600 units each (~6 uploads/day max). | Use YouTube for hero video drops; distribute secondary video cuts across Instagram Reels and TikTok where quotas are higher. | **MEDIUM (Policy Bound)** |
| **BLK-06** | **Cloud Storage Billing** | While compute charges are $0.00/hr when `postiz-prod-vm` is stopped, the 20GB persistent disk incurs ~$0.80/month. | Transparently documented in `EVIDENCE.md` and `AUTOMATION_RUNBOOK.md`. If idle for months, take a snapshot and delete disk. | **LOW (Informed)** |

---

## 2. Invariant Risk & Circuit Breaker Analysis

1. **Unverified Persona-to-Channel Ownership:**
   - *Risk:* A campaign can be routed to the wrong creator or company channel if logical labels are mistaken for live Postiz integration IDs.
   - *Defense:* The proposed channel matrix is disabled and contains no Postiz integration IDs. Keep destinations blocked until ownership, platform, persona, and integration identity are verified. Use deterministic editorial schedules only; they do not bypass platform limits.
2. **Exponential Backoff & Dead-Letter Routing:**
   - *Risk:* 429 Rate limits or transient 503 errors trigger infinite retry loops.
   - *Defense:* n8n Workflow C enforces bounded exponential backoff (`2^attempt * 30s`) capped at **max 3 retries**, after which jobs route to Telegram dead-letter triage.
3. **SSRF Guard:**
   - *Risk:* User-supplied webhook or campaign URLs targeting cloud internal metadata endpoints (`169.254.169.254`).
   - *Defense:* Enforced private IP range rejection at the API gateway layer before request dispatch.
