# CHANNEL_CONNECTION_MATRIX.md — OmniStu Multi-Channel Distribution Architecture

> **Status (2026-11-11):** Proposed logical routing matrix only. Account ownership, OAuth, Postiz integration IDs, posting capabilities, and schedule windows have not been verified. Values such as `ig_omnistu_main` are labels and must be mapped to real Postiz integration IDs before use.

> **Anti-Spam Directive:** Invariant AC-7 (Minimum 30-minute staggered jitter between channel dispatches)
> **Total Active Destinations:** 12 Channels (9 Instagram Niches + LinkedIn + YouTube + Telegram)
> **Last Verified:** 2026-10-16

---

## 1. Multi-Channel Distribution Strategy

OmniStu's audience spans vendors, university students, high-tech enthusiasts, fashion shoppers, and creators. Rather than broadcasting generic duplicate messages across all accounts—which triggers social platform shadowbans and engagement collapse—OmniStu employs **Niche Persona Differentiation** and **Algorithmic Staggering**:

1. **Persona Differentiation:** Each channel features a distinct brand identity, tailored hook, vocabulary, and call-to-action (CTA).
2. **Algorithmic Staggering:** Dispatches are separated by **35-minute offsets** spanning 4.6 hours across the 9 Instagram accounts.
3. **Format Optimization:** Carousels render as 1080x1350 PNG for Instagram and multi-page PDF for LinkedIn; video renders as 1080x1920 9:16 for Reels and YouTube Shorts.

---

## 2. Instagram 9-Channel Niche Matrix

| Channel Key | Instagram Handle | Niche Focus | Tone & Persona | Post Format | Staggered Offset | Content Rules |
|:---|:---|:---|:---|:---:|:---:|:---|
| `ig_main` | `@omnistu.main` | Flagship & Brand | Authoritative, Visionary | Carousel / Reel | **+0 min** | High-level company milestones, ecosystem announcements, hero product launches. |
| `ig_tech` | `@omnistu.tech` | Tech, AI & Code | Analytical, Educational | Carousel / Code | **+35 min** | Architecture breakdowns, automation tutorials, dev updates, AI workflow tips. |
| `ig_fashion` | `@omnistu.fashion` | Fashion & Lifestyle | Aesthetic, Trendy, Vibrant | Visual Carousel | **+70 min** | Apparel showcases, style guides, influencer wear, aesthetics. |
| `ig_creator` | `@omnistu.creator` | UGC & Creator Economy | Relatable, Inspiring | Short Video Reel | **+105 min** | Founder stories, creator earnings, behind-the-scenes, community spotlights. |
| `ig_deals` | `@omnistu.deals` | Offers & Flash Sales | High-Energy, Direct | Promo Graphic | **+140 min** | Limited-time vendor coupons, marketplace drops, pricing discounts. |
| `ig_biz` | `@omnistu.biz` | B2B & Seller Portal | Professional, ROI-Focused | Infographic | **+175 min** | Seller onboarding, merchant analytics, logistics growth, B2B SaaS features. |
| `ig_student` | `@omnistu.student` | Campus & Youth | Casual, Witty, Youthful | Meme / Carousel | **+210 min** | Student perks, campus ambassador initiatives, study hacks, peer commerce. |
| `ig_creative` | `@omnistu.creative` | Design & MediaOS | Artistic, Minimalist | Multi-Slide PDF/PNG | **+245 min** | UI/UX mockups, creative direction, typography, design assets. |
| `ig_global` | `@omnistu.global` | Cross-Border & Export | Cosmopolitan, Global | Industry Report | **+280 min** | International shipping, worldwide trends, global marketplace expansion. |

---

## 3. LinkedIn, YouTube & Telegram Integration Matrix

| Destination | Channel ID / Name | Purpose & Workflow | Supported Formats | Required API Permissions |
|:---|:---|:---|:---:|:---|
| **LinkedIn Page** | OmniStu Enterprise | B2B thought leadership, seller growth stories, technical whitepapers | Multi-page PDF Document (Carousel) & Long-form Text | `w_organization_social`, `r_organization_social`, Organization Admin |
| **YouTube** | OmniStu Official Channel | YouTube Shorts discovery, viral video reach, SEO indexing | 1080x1920 MP4 Video (<60s), custom title, pinned comment link | YouTube Data API v3 (`youtube.upload`, `youtube.readonly`) |
| **Telegram Alert** | `@omnistu_ops_bot` | Real-time publishing receipts, creator intake approvals, and error alerts | Markdown text + direct image/video preview | Telegram Bot Token from `@BotFather` |

---

## 4. Platform Prerequisites & Connection Procedures

### 4.1 Meta / Instagram Connection (9 Accounts)
To authenticate the 9 Instagram accounts inside Postiz:
1. Ensure each Instagram account is a **Professional / Business Account**.
2. Link each Instagram account to a corresponding **Facebook Page** within Meta Business Suite.
3. In Postiz Web UI (`http://localhost:4007`), navigate to **Integrations -> Instagram**.
4. Log into Meta and grant the following permissions:
   - `instagram_basic`
   - `instagram_content_publish`
   - `pages_show_list`
   - `pages_read_engagement`
5. Select each page to create the 9 discrete publishing channel targets in Postiz.

### 4.2 LinkedIn Page Connection
1. In Postiz Web UI, select **Integrations -> LinkedIn**.
2. Authorize via LinkedIn OAuth with your Page Admin account.
3. Postiz will register your Company Page as a direct PDF carousel destination.

### 4.3 YouTube Channel Connection
1. In Google Cloud Console, enable **YouTube Data API v3**.
2. Configure OAuth Consent Screen and create Web Application Credentials with redirect URI:
   `http://localhost:4007/api/integrations/social/youtube/callback`
3. In Postiz Web UI, click **Connect YouTube** and grant video upload permissions.
