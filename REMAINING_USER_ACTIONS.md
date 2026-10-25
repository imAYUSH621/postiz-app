# REMAINING_USER_ACTIONS.md — OmniStu Marketing Activation Checklist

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

## 3. How to Start Autonomous Publishing

Once the 5 steps above are complete, the system runs autonomously:
1. **For Videos:** Drop raw creator or founder videos into `./incoming_media/`. The intake watcher (`omnistu_intake_watcher.py`) automatically checksums, stages, triggers n8n Workflow A, tailors captions for each niche, and schedules posts across the 9 Instagram channels with 35-minute anti-spam spacing.
2. **For Product Carousels:** OmniStu product catalog events trigger n8n Workflow B, which renders crisp 1080x1350 PNG slides and LinkedIn PDFs locally via `omnistu_carousel_generator.py` and publishes them automatically without any external graphic generation fees.
