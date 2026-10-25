# CLIENT_FAST_ONBOARDING_SOP.md: 15-Minute Client Integration Protocol

## Objective
To onboard any client entity (E-Commerce store, Real Estate brokerage, Dental clinic, Agency, Restaurant) from manual legacy operations to 100% automated execution in **under 15 minutes** with zero disruption to their existing tech stack.

---

## The 4-Phase Fast-Onboarding Sequence

```
+-----------------------------------------------------------------------------------+
| Phase 1: Intake Collection (3 Minutes)                                            |
|   - Collect Client Slug, Brand Name, Contact Email, Webhook Target                |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| Phase 2: Autonomous Compilation via omni_config_engine.py (10 Milliseconds)       |
|   - Inject client identifiers, domain, custom coupon codes, notification IDs     |
|   - Produce validated, schema-compliant n8n workflow artifacts                    |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| Phase 3: Instant Deployment to Live Engine via omni_n8n_client.py (30 Seconds)    |
|   - Transmit workflow to https://n8n.omnistu.com via gcloud scp & docker cp       |
|   - Activate workflow in production container                                     |
+-----------------------------------------+-----------------------------------------+
                                          |
                                          v
+-----------------------------------------------------------------------------------+
| Phase 4: Webhook Handshake & End-to-End Test (5 Minutes)                          |
|   - Register client's webhook URL in their Shopify / CRM / Stripe settings        |
|   - Execute test trigger and verify operator alert delivery                       |
+-----------------------------------------------------------------------------------+
```

---

## Detailed Step-by-Step Operator Checklist

### Step 1: Create Client Intake Profile (Duration: 3 Mins)
Create a minimal client descriptor file `clients/<client_id>.json`:

```json
{
  "client_id": "apex_realty",
  "business_name": "Apex Luxury Realty",
  "industry": "real_estate_leads",
  "domain": "apexrealty.com",
  "contact_email": "leads@apexrealty.com",
  "notification_channel": {
    "type": "telegram",
    "target": "-1002938475"
  },
  "custom_variables": {
    "booking_handle": "apex-private-viewings",
    "primary_broker_phone": "+14155552671"
  }
}
```

### Step 2: Compile Custom Workflows (Duration: 5 Seconds)
Execute the deterministic compiler CLI:
```powershell
python omni_platform\engine\omni_config_engine.py --config clients\apex_realty.json
```
**Verification:**
The engine will compile all matching templates into `omni_platform\compiled_clients\apex_realty\` in under 5 milliseconds with 0 syntax errors.

### Step 3: Deploy to Live Cloud Engine (Duration: 30 Seconds)
Deploy the compiled blueprint to the live cloud instance:
```powershell
python omni_platform\engine\omni_n8n_client.py --deploy omni_platform\compiled_clients\apex_realty\apex_realty_lead_01_instant_60s_lead_qualifier_booking.json
```
**Verification:**
Output displays: `Successfully imported 1 workflow.` The live webhook URL is instantly accessible at:
`https://n8n.omnistu.com/webhook/apex_realty-real-estate-lead-intake`

### Step 4: Register Client Webhook & Test End-to-End (Duration: 5 Mins)
1. In the client's platform (e.g. Shopify Admin -> Settings -> Notifications -> Webhooks, or Meta Ads Lead Form -> CRM Setup):
   - **Target URL:** `https://n8n.omnistu.com/webhook/<client_id>-<path>`
   - **Format:** JSON
2. Fire a test event using `curl.exe`:
```powershell
curl.exe -X POST https://n8n.omnistu.com/webhook/apex_realty-real-estate-lead-intake `
  -H "Content-Type: application/json" `
  -d '{"name":"Robert Langdon","phone":"+14155559876","budget":"$2.2M","property_interest":"Penthouse Suite"}'
```
3. Confirm instant delivery of the interactive WhatsApp payload and Telegram operator notification.

---

## 5. Security & SLA Invariants
- **INV-8 Strictness:** Client credentials must remain in environment variables or client-encrypted vault files.
- **Fail-Safe Alerting (INV-10):** If an external provider (Twilio, WhatsApp API) returns a 4xx/5xx code, the workflow must catch the error and ping the operator Telegram channel within 3 seconds.
- **Zero Uptime Maintenance:** Client requires no local servers or cloud hosting bills; all workloads execute securely on the managed `omnistu-n8n` cluster.
