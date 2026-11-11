# REMAINING_USER_ACTIONS.md — OmniStu Marketing Activation Checklist

> **Readiness correction (2026-11-11):** These are historical setup notes, not proof the deployment is live. The hostnames did not resolve from the audit workstation, channel OAuth is not verified, and the bundled n8n templates are not ready to activate. Do not follow an old callback URL until the actual Postiz base URL and current OAuth settings are confirmed. See `DISTRIBUTION_READINESS_AUDIT_2026-11-11.md`.

> **Mission Objective:** Minimal manual work for the user. 95% of infrastructure, local generation, validation, and workflow orchestration is automated.
> **Remaining Scope:** Social platform OAuth authorization (Meta, LinkedIn, YouTube, Telegram) which legally requires interactive user consent.
> **Time Required:** ~10 minutes total.

---

## 1. Action Checklist Overview

| Step # | Action Item | Target Platform | Complexity | Estimated Time |
|:---:|:---|:---|:---:|:---:|
| **1** | Add Redirect URI in Google Console | Google Cloud Console | 2 Clicks | 1 minute |
| **2** | Sign in at `https://auto.omnistu.com` | Live Production Portal | 1 Click | 30 seconds |
| **3** | Connect 9 Instagram Channels | Meta Business Suite | Browser Clicks | 4 minutes |
| **4** | Connect LinkedIn Company Page | LinkedIn OAuth | Browser Clicks | 2 minutes |
| **5** | Connect YouTube Channel | Google OAuth | Browser Clicks | 2 minutes |
| **6** | Set Telegram Alert Bot Token | Telegram `@BotFather` | Paste Token | 1 minute |

---

## 2. Step-by-Step Instructions

### Step 1: Add Redirect URI in Google Cloud Console
Your Google OAuth client credentials (`206858383982-81tjlp4vhr6v1qhivu6rfu441u32vjlm.apps.googleusercontent.com`) are already active in the Postiz production container. To allow Google Sign-in to authorize:
1. Open [Google Cloud Console Credentials](https://console.cloud.google.com/apis/credentials).
2. Click your OAuth 2.0 Client ID: `206858383982-81tjlp4vhr6v1qhivu6rfu441u32vjlm.apps.googleusercontent.com`.
3. Under **Authorized JavaScript origins**, click **+ ADD URI** and add:
   - `https://auto.omnistu.com`
4. Under **Authorized redirect URIs**, click **+ ADD URI** and add:
   - `https://auto.omnistu.com/integrations/social/youtube`
5. Click **SAVE**.

---

### Step 2: Open the Live Postiz Production Dashboard
No local port forwarding or SSH tunnel is required. Simply navigate to:
**[https://auto.omnistu.com](https://auto.omnistu.com)**

- Click **Google** to sign in with one click, or enter your email and password to create the initial admin account.

---

### Step 3: Authorize the 9 Instagram Accounts
Because Meta's security policies require account owners to authenticate via interactive browser OAuth:
1. Log into your Meta account that owns or manages the 9 Instagram business accounts and their linked Facebook Pages.
2. In the Postiz Dashboard, go to **Settings / Integrations** -> **Instagram**.
3. Click **Connect Account**. Meta will open a consent dialog.
4. Select all 9 Instagram business accounts:
   - `@omnistu.main` (Flagship)
   - `@omnistu.tech` (Tech & AI)
   - `@omnistu.fashion` (Fashion & Lifestyle)
   - `@omnistu.creator` (UGC & Stories)
   - `@omnistu.deals` (Offers & Flash Sales)
   - `@omnistu.biz` (Vendors & B2B)
   - `@omnistu.student` (Campus & Youth)
   - `@omnistu.creative` (Design & MediaOS)
   - `@omnistu.global` (Cross-Border Trends)
5. Grant the permissions requested (`instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`).
6. Click **Confirm**. Postiz will now list all 9 accounts with green active indicators.

---

### Step 4: Authorize LinkedIn Company Page
1. In Postiz Dashboard, go to **Integrations** -> **LinkedIn**.
2. Click **Connect LinkedIn**.
3. Select your OmniStu Company Page (requires Page Admin role).
4. Confirm permissions to allow automated publishing of PDF document carousels.

---

### Step 5: Authorize YouTube Shorts Channel
1. In Postiz Dashboard, go to **Integrations** -> **YouTube**.
2. Sign in with the Google Account that manages the OmniStu YouTube channel.
3. Grant access to upload videos (`youtube.upload`).

---

### Step 6: Configure Telegram Alert Notifications
To receive real-time publishing receipts, intake previews, and failure alerts on your phone:
1. In Telegram, search for `@BotFather` and send `/newbot` (or use your existing bot).
2. Copy the HTTP API token provided by BotFather (format: `123456789:ABCdefGHIjk...`).
3. Create a private channel or group (e.g. `OmniStu Marketing Alerts`), add your bot as an Admin, and obtain the Chat ID.
4. In n8n, under **Credentials** -> **Telegram API**, paste the Bot Token and Chat ID.

---

## 3. Remaining work before autonomous publishing

Completing OAuth alone does not enable automation. The local intake watcher currently stages and deduplicates files but does not send its `webhook_url` argument. The n8n templates are guarded drafts: they expect prepared packages with Postiz-uploaded media, the actual Postiz base URL, a credential-store API key, and real integration IDs. No live end-to-end publishing has been verified.

Before unattended publishing can be enabled:

1. Verify the current Postiz and n8n base URLs from the deployment network.
2. Connect each actual account through Postiz OAuth and confirm it appears as an enabled integration.
3. Map approved persona/platform destinations to the returned Postiz integration IDs. Logical labels in `omnistu_channel_matrix.json` are not integration IDs.
4. Import the corrected templates on a reachable n8n instance; set the URL, credential, and allowlist as described in `AUTOMATION_STATUS.md`. Keep publishing in draft mode until one complete media upload, scheduled post, and remote reconciliation succeeds.
5. Configure alerting and a no-duplicate recovery policy before enabling any unattended channel.
