# SANDBOX_AND_TEST_KEYS.md: Test Credential & API Provisioning Playbook

## 1. The Golden Rule of Credentials (Why You Must NEVER Borrow Keys)
> [!CAUTION]
> **Never borrow or buy API keys or OAuth tokens from friends, developers, or external marketplaces.**
> 1. **Liability & Compliance:** An API key grants programmatic access to billing accounts, private DMs, customer data, and identity records. Using a third-party token can trigger fraud detection, immediate account suspension, and legal exposure.
> 2. **Token Revocation:** Personal tokens are tied to an individual developer's session. When their password or session rotates, the entire automation fails silently.
> 3. **Security Invariant INV-5:** Your production workflows must be 100% self-owned, deterministic, and isolated.

---

## 2. Zero-Time Path: Mock & Offline Sandbox (No External Keys Required)
You do **not** need live social API keys on Day 1 to deploy Postiz and run the entire marketing automation engine.
Postiz OSS and OmniStu are designed with built-in mock and sandbox capabilities:
- **Local Database & Auth:** Runs completely offline on PostgreSQL + Redis.
- **Media Uploads:** Handled via local storage volume (`STORAGE_PROVIDER="local"` and `UPLOAD_DIRECTORY="/uploads"`), requiring **zero** Cloudflare R2 or AWS S3 credentials.
- **Workflow Simulation:** n8n and our automated test suites (`test_postiz_invariants.py`, `omnistu_intake_watcher.py`) mock external HTTP 200/401/429 status codes to verify retries, deduplication, and scheduling logic before any real account connects.

---

## 3. The 3-Minute Test Mode Setup Guide (When Ready for External Sandboxes)

### A. Stripe Test Mode (Payments & Billing)
1. Go to [dashboard.stripe.com](https://dashboard.stripe.com) and sign in.
2. Toggle the switch at the top-right to **Test Mode** (orange banner).
3. Navigate to **Developers** -> **API keys**.
4. Copy `Publishable key` (`pk_test_...`) and `Secret key` (`sk_test_...`).
5. Use official test card numbers (e.g., `4242 4242 4242 4242`, any future expiration, any 3-digit CVC).
*Cost: $0. Setup time: 45 seconds.*

### B. Meta / Instagram Graph API (9 Instagram Accounts)
1. Go to [developers.facebook.com](https://developers.facebook.com) and create a developer account.
2. Click **Create App** -> Select **Other** -> Choose **Business**.
3. Under Add Products, select **Instagram Graph API**.
4. Go to **Roles** -> **Test Users**: Click **Add** to create instant sandbox test users with pre-made Instagram accounts and test Facebook Pages.
5. In App Settings -> Basic, find your `App ID` (`FACEBOOK_APP_ID`) and `App Secret` (`FACEBOOK_APP_SECRET`).
*Cost: $0. Setup time: 3 minutes. No app review required for test users.*

### C. LinkedIn Pages API
1. Visit [linkedin.com/developers](https://www.linkedin.com/developers) and click **Create App**.
2. Associate the app with your OmniStu LinkedIn Company Page.
3. Under the **Products** tab, request access to:
   - **Share on LinkedIn** (Community Management API)
   - **Sign In with LinkedIn using OpenID Connect**
4. Under **Auth**, find `Client ID` (`LINKEDIN_CLIENT_ID`) and `Client Secret` (`LINKEDIN_CLIENT_SECRET`).
*Cost: $0. Setup time: 2 minutes.*

### D. YouTube Data API v3
1. In Google Cloud Console ([console.cloud.google.com](https://console.cloud.google.com)), select project `project-2c2dd43d-fcc8-482f-87c`.
2. Navigate to **APIs & Services** -> **Library** -> Search for **YouTube Data API v3** -> Click **Enable**.
3. Go to **Credentials** -> **Create Credentials** -> **OAuth client ID** (Web application).
4. Add authorized redirect URI: `http://localhost:4007/api/integrations/youtube/callback` or `https://auto.omnistu.com/api/integrations/youtube/callback`.
5. Copy `Client ID` (`YOUTUBE_CLIENT_ID`) and `Client Secret` (`YOUTUBE_CLIENT_SECRET`).
*Cost: $0 (Standard quota of 10,000 units/day is 100% free).*

---

## 4. Managing 9 Instagram Accounts Safely
- Each account should be connected through Postiz's OAuth flow one time.
- Once connected, Postiz stores long-lived page access tokens securely in PostgreSQL.
- To prevent spam detection across 9 accounts:
  1. Use the staggered intervals defined in `omnistu_channel_matrix.json` (30 to 75 minutes jitter).
  2. Let the AI variant engine generate customized hooks and captions for each niche.
  3. Never broadcast identical captions simultaneously.
