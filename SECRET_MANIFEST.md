# SECRET_MANIFEST.md — OmniStu Marketing Automation Configuration Dictionary

> **Security Directives:** Invariants INV-2, INV-5 (Constant-Time Verification, Zero Secret Logging)  
> **Source Verification:** Scanned and cross-referenced against local secure environment stores (`MEDIAOS`, `SELENA`, `freellmapi`)  
> **Last Verified:** 2026-10-16  

---

## 1. Governance & Anti-Leakage Policy

Under Ray-56 standard and AGY Rule 6 (Credential & Security Policy):
1. **Never Hardcode Secrets:** No API keys, passwords, or OAuth bearer tokens are committed to source control or logged in console traces.
2. **Strict Ban on Borrowed Keys:** OmniStu prohibits borrowing production credentials from third parties or personal accounts.
3. **Sandbox-First:** All testing must utilize local offline mocks or official provider sandbox keys (e.g., Stripe `sk_test_...`, Meta Graph API Test Users).
4. **Redaction Guarantee:** Any automated log output must automatically mask tokens (e.g., `sk_live_...9f2a`).

---

## 2. Parameter Dictionary & Credential Scope

### 2.1 Postiz Core Stack Variables
These parameters configure the Postiz self-hosted service, database connection, and local/cloud storage.

| Variable Name | Required | Default / Example | Purpose / Scope | Verified In Source |
|:---|:---:|:---|:---|:---:|
| `MAIN_URL` | Yes | `http://localhost:4007` | Public-facing URL used by OAuth redirects and webhooks | System Default |
| `FRONTEND_URL` | Yes | `http://localhost:4007` | Next.js frontend root URL | System Default |
| `NEXT_PUBLIC_BACKEND_URL` | Yes | `http://localhost:4007/api` | Client-side API endpoint | System Default |
| `BACKEND_INTERNAL_URL` | Yes | `http://localhost:3000` | Internal SSR backend proxy | System Default |
| `JWT_SECRET` | Yes | `[64-char random hex]` | Signs session cookies and auth tokens | `MEDIAOS` (`len=64`) |
| `DATABASE_URL` | Yes | `postgresql://user:pass@host:5432/db` | PostgreSQL 17 relational database connection string | `MEDIAOS` (`len=62`) |
| `REDIS_URL` | Yes | `redis://postiz-redis:6379` | Redis 7.2 queue, rate limiting, and cache | `MEDIAOS` (`len=24`) |
| `STORAGE_PROVIDER` | Yes | `local` (or `s3` / `cloudflare`) | Where media attachments are stored | `MEDIAOS` (`local`) |
| `UPLOAD_DIRECTORY` | Yes | `/uploads` | Local disk mount path for media uploads | System Default |
| `DISABLE_REGISTRATION` | Yes | `false` (set `true` after setup) | Prevents unauthorized public sign-ups | Security Default |

---

### 2.2 Social Destination Channel Credentials
Configures direct channel publishing for OmniStu's multi-platform footprint.

| Variable Name | Destination | Format / Specification | Available In Host Store |
|:---|:---|:---|:---:|
| `INSTAGRAM_APP_ID` | Meta Developer Platform | 16-digit numeric string | `SELENA` (`len=16`) |
| `INSTAGRAM_APP_SECRET` | Meta Developer Platform | 32-char hex string | `SELENA` (`len=32`) |
| `INSTAGRAM_ACCOUNT_ID` | Instagram Graph API | 17-digit Page / IG User ID | `SELENA` (`len=17`) |
| `INSTAGRAM_TOKEN` | Long-lived User/Page Token | 183-char OAuth bearer token | `SELENA` (`len=183`) |
| `LINKEDIN_CLIENT_ID` | LinkedIn Developer Portal | 14-char alphanumeric | Sourced via User Action |
| `LINKEDIN_CLIENT_SECRET` | LinkedIn Developer Portal | 16-char alphanumeric | Sourced via User Action |
| `GOOGLE_CLIENT_ID` | Google Cloud Console (YouTube) | `*.apps.googleusercontent.com` | `MEDIAOS` (`len=72`) |
| `GOOGLE_CLIENT_SECRET` | Google Cloud Console (YouTube) | 35-char string | `MEDIAOS` (`len=35`) |
| `TELEGRAM_BOT_TOKEN` | Telegram BotFather | `123456789:ABCdefGHI...` | Sourced via User Action |
| `TELEGRAM_CHAT_ID` | Telegram Alert Channel/Group | `-100...` (numeric channel ID) | Sourced via User Action |

---

### 2.3 AI Content & Prompt Refinement Providers
Powers n8n Workflow A (Video Intake) and Workflow B (Carousels) for automated platform-specific hooks, hashtags, and captions.

| Provider | Variable Name | Purpose | Host Store Verification |
|:---|:---|:---|:---:|
| **NVIDIA NIM** | `NVIDIA_API_KEY` | Ultra-fast Llama-3.1-70B/405B inference for high-converting marketing copy | `MEDIAOS` (`len=70`) |
| **Groq Cloud** | `GROQ_API_KEY` | Near-zero latency Llama-3.3-70B caption generation | `MEDIAOS` (`len=56`) |
| **Google Gemini** | `GEMINI_API_KEY` | Multimodal analysis of video transcripts & visual hooks | `MEDIAOS` (`len=39`) |
| **Tavily Search** | `TAVILY_API_KEY` | Real-time trending hashtag & market competitor search | `MEDIAOS` (`len=58`) |
| **ElevenLabs** | `ELEVENLABS_API_KEY` | High-fidelity voiceover synthesis for video clips | `MEDIAOS` (`len=51`) |

---

### 2.4 E-Commerce & Merchant Sandboxes
For campaign link validation, seller payout simulation, and checkout flows.

| Provider | Variable Name | Test / Sandbox Mode Format | Safety Requirement |
|:---|:---|:---|:---|
| **Stripe** | `STRIPE_SECRET_KEY` | `sk_test_51...` | **Strict Sandbox:** Never use live keys for automated integration tests |
| **Stripe** | `STRIPE_PUBLISHABLE_KEY` | `pk_test_51...` | Test checkout UI simulation |
| **Razorpay** | `RAZORPAY_KEY_ID` | `rzp_test_...` | India merchant payment testing |
| **Shiprocket** | `SHIPROCKET_API_TOKEN` | Mocked in integration tests | Shipping tracking simulation |

---

## 3. Secret Injection into Services

1. **Postiz Engine:** Secrets are read by Docker Compose via `/opt/postiz/.env` or direct container environment definitions.
2. **n8n Orchestrator:** Stored in n8n's encrypted SQLite credential store (`~/.n8n/config`).
3. **Local Intake & Carousel Generator:** Sourced automatically via OS environment or local `.env` using `python-dotenv`.
