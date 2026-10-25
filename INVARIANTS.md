# INVARIANTS.md: System Invariants & Safety Constraints

## Non-Negotiable Invariants (Ray-56 Standard)

- **INV-1 (Origin & Network Security):**
  External social APIs must only communicate over TLS (`https://`). Postiz backend SSRF protection must remain active (`DISABLE_SSRF_PROTECTION=false`) to prevent server-side request forgery to internal VPCs.

- **INV-2 (Authentication Integrity):**
  All webhook signatures and internal API tokens must use constant-time comparisons (`crypto.timingSafeEqual` or `hmac.compare_digest`). Length-only validation is strictly forbidden.

- **INV-3 (Simulation & Test Segregation):**
  Mock, test, or dry-run workflows must NEVER trigger live platform mutations or publish public social posts without explicit live intent flags and human verification.

- **INV-4 (Cascade Ambiguity & Bounded Retries):**
  Transient errors (429 Rate Limit, 503 Service Unavailable, network timeouts) must halt automated retry cascades using bounded exponential backoff (max 3 retries, maximum delay 15 minutes). Permanent 4xx client errors must immediately halt and raise an alert without retrying.

- **INV-5 (Secret & PII Redaction):**
  API keys, Bearer tokens, private keys, client secrets, and customer PII must NEVER be committed to Git, printed to console logs, or stored in unencrypted workflow dumps.

- **INV-6 (Resource & Cost Containment):**
  Cloud compute instances used for validation must not be left running indefinitely in idle state. The deployment must execute end-to-end verification and then automatically stop the VM (`gcloud compute instances stop`), preventing unmonitored budget burn.

- **INV-7 (Anti-Spam & Cross-Channel Differentiation):**
  The automation must never push identical caption/asset payloads simultaneously to all 9 Instagram accounts. Every destination channel must receive account-tailored messaging with staggered scheduling (minimum 30-minute jitter).

- **INV-8 (No Hardcoded Client Credentials):**
  All workflows in the library must use parameterized placeholders (`{{$env.PARAM}}` or dynamic client config variables) rather than hardcoded API keys, passwords, or customer phone numbers.

- **INV-9 (Deterministic Webhook Security & Signature Verification):**
  All inbound public webhooks must enforce secret token verification, Bearer tokens, or HMAC header checks to prevent unauthorized workflow triggering.

- **INV-10 (Fail-Safe Client Alerting & Zero Data Loss):**
  Every workflow must include dead-letter handling or operator alerts (Telegram, Slack, or Email) upon unrecoverable failure so no high-value customer lead, order, or invoice exception is silently dropped.
