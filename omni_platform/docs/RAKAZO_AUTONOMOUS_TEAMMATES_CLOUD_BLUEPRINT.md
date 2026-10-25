# RAKAZO_AUTONOMOUS_TEAMMATES_CLOUD_BLUEPRINT.md
## Enterprise Autonomous AI Teammates & Computer-Use Sandboxes

> **Operating Policy:** Recorded for cloud deployment (GCP / AWS / Hetzner). Zero local installation footprint on local 8GB host machines.

---

## 1. Executive Summary: What is Rakazo?

**Rakazo** (`https://github.com/elie222/rakazo`, created by Elie Steinbock) is an open-source, self-hosted autonomous AI teammate platform. It acts as an open-source alternative to multi-agent operating systems (similar to xAI Grok Bot, OpenAI Operator, and Claude Computer Use).

### The Strategic Value to OmniPlatform
- **OmniPlatform's Existing Swarms (`workflows/09_agentic_ai_swarms`):** Masterful at **API-to-API** multi-agent orchestration (webhooks, CRM updates, LLM chains, email dispatch).
- **The Rakazo Expansion Capability:** Provides the **OS / Computer-Use Sandbox Layer (CUA)**. When an enterprise client demands an AI employee that can:
  1. Open a virtual browser, log in, navigate dynamic JS SPAs, and extract visual data.
  2. Execute shell commands, compile code, and run test suites in a secured sandbox.
  3. Control a graphical desktop environment with persistent state across multiple days.
  4. Hand off multi-step tasks between specialized sub-bots.

This represents an upgrade for **Enterprise Retainer Clients (\$2,500–\$5,000/month)** who want turnkey "Autonomous Digital Staff" rather than just backend workflows.

---

## 2. Architectural Blueprint & Technology Stack

```
+-------------------------------------------------------------------------------------------------+
|                               RAKAZO CLOUD ARCHITECTURE (GCP / AWS)                             |
+-------------------------------------------------------------------------------------------------+
|  [ PRESENTATION & CLIENT UI ]                                                                   |
|  - Web UI (Vite / React / TypeScript) on Port 5173                                              |
|  - Cross-platform desktop and mobile responsive shells                                          |
|  - Real-time voice interaction & WebSockets                                                     |
+-------------------------------------------------------------------------------------------------+
                                                 |
                                                 v
+-------------------------------------------------------------------------------------------------+
|  [ CORE ORCHESTRATION & AUTH ENGINE ]                                                           |
|  - Backend API: Hono + oRPC (TypeScript / Node.js 22+)                                          |
|  - Auth: Better-Auth (Session tokens, multi-tenant isolation)                                   |
|  - Database: PostgreSQL (Port 5433 / 5432) with Drizzle ORM                                      |
|  - Secrets Engine: AES-256 (ENCRYPTION_KEY, BETTER_AUTH_SECRET, SCREEN_PROXY_SECRET)            |
+-------------------------------------------------------------------------------------------------+
                                                 |
                                                 v
+-------------------------------------------------------------------------------------------------+
|  [ EXECUTION SANDBOX RUNTIMES (Bring Your Own Sandbox) ]                                        |
|  - Docker Container Sandboxes (Local/Host bridge)                                               |
|  - Remote Sandboxes: E2B (Code Interpreter) / Daytona / Modal                                   |
|  - Virtual Browser & Screen Proxy (Playwright / Chromium headless / VNC desktop)                |
+-------------------------------------------------------------------------------------------------+
                                                 |
                                                 v
+-------------------------------------------------------------------------------------------------+
|  [ LLM INFERENCE PROVIDERS (Bring Your Own Model) ]                                             |
|  - Google Gemini 2.0 Flash / Pro                                                                |
|  - Groq Cloud (Llama 3.3 70B Versatile)                                                         |
|  - Anthropic Claude 3.5 Sonnet (Native Computer Use API)                                        |
|  - OpenAI GPT-4o / Realtime                                                                     |
+-------------------------------------------------------------------------------------------------+
```

---

## 3. Cloud Deployment Recipe (1-Click VM Provisioning)

When an enterprise client signs an autonomous agent contract, deploy this on a **GCP e2-standard-4** (4 vCPU, 16 GB RAM) or **Hetzner CPX31** (€14/mo):

### Step 1: Cloud VM Initialization
```bash
# Update and install Docker + Compose
sudo apt-get update && sudo apt-get install -y git curl docker.io docker-compose-plugin
sudo systemctl enable --now docker

# Install Node.js 22 LTS & pnpm
curl -fsSL https://deb.nodesource.com/setup_22.x | sudo -E bash -
sudo apt-get install -y nodejs
sudo npm install -g pnpm
```

### Step 2: Automated Fast Clone & Secret Injection
```bash
git clone https://github.com/elie222/rakazo.git /opt/rakazo
cd /opt/rakazo
cp .env.example .env

# Generate high-entropy cryptographic secrets
POSTGRES_PW=$(openssl rand -hex 16)
AUTH_SEC=$(openssl rand -hex 32)
ENC_KEY=$(openssl rand -hex 32)
PROXY_SEC=$(openssl rand -hex 32)
SUP_TOK=$(openssl rand -hex 32)

# Inject secrets into .env
sed -i "s/POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$POSTGRES_PW/" .env
sed -i "s|DATABASE_URL=.*|DATABASE_URL=postgresql://postgres:$POSTGRES_PW@localhost:5433/rakazo|" .env
sed -i "s/BETTER_AUTH_SECRET=.*/BETTER_AUTH_SECRET=$AUTH_SEC/" .env
sed -i "s/ENCRYPTION_KEY=.*/ENCRYPTION_KEY=$ENC_KEY/" .env
sed -i "s/SCREEN_PROXY_SECRET=.*/SCREEN_PROXY_SECRET=$PROXY_SEC/" .env
sed -i "s/SANDBOX_SUPERVISOR_TOKEN=.*/SANDBOX_SUPERVISOR_TOKEN=$SUP_TOK/" .env
```

### Step 3: Launch Isolated Postgres & Engine
```bash
# Start background database
docker compose --env-file .env \
  -f infra/compose/docker-compose.yml \
  -f infra/compose/docker-compose.postgres-host.yml \
  up postgres -d

# Build sandboxes and run production services
pnpm install
pnpm db:generate
pnpm db:migrate
pnpm sandbox:build
pnpm build
pnpm start
```

### Step 4: Reverse Proxy with Caddy / Nginx
```caddy
ai-agent.clientdomain.com {
    reverse_proxy localhost:5173
}
```

---

## 4. Competitive Analysis: OmniPlatform vs. Rakazo

| Capability | OmniPlatform (n8n + Dashboards) | Rakazo (Autonomous Teammates) | Unified Power (When Combined) |
| :--- | :--- | :--- | :--- |
| **API & Webhook Automations** | **World-Class** (33 vertical workflows, instant execution, SLA timers) | Limited (focused on conversational agent loops) | OmniPlatform handles structured business logic; Rakazo handles open-ended unstructured tasks. |
| **Client Frontend** | **Domain-Specific OS Dashboards** (Kanban, client portals, e-sign vaults) | Generic Developer Chat & Agent Workspace | Use OmniPlatform dashboards as the client-facing UI; use Rakazo as the backend execution sandbox. |
| **Computer & Browser Use** | None (pure HTTP REST / Webhooks) | **Full Computer Access** (Virtual browser, terminal sandbox, desktop VNC) | OmniPlatform can trigger a Rakazo agent via webhook when a task requires GUI browser automation. |
| **Hardware Overhead** | **Ultra-Lightweight** (<50 MB RAM, in-process, $0 hosting options) | **Heavy** (Requires Docker, Postgres, Node sandboxes, 4GB+ RAM) | Keep local development 100% lean; deploy Rakazo strictly on dedicated cloud VMs. |
| **Cost to Deliver** | \$0.00 / month on free tiers | \$10–\$20 / month cloud VM | Delivers high ROI for $2,500+/mo enterprise client accounts. |

---

## 5. Decision & Retention Strategy

1. **Zero Local Overhead:** Obeyed Prime Directive & 8GB Safe Mode. Zero Docker containers or heavy pnpm builds launched on the user's local machine.
2. **Permanent Knowledge Asset:** The complete setup blueprint, cryptographic secret generator script, and cloud deployment SOP are permanently preserved in `omni_platform/docs/RAKAZO_AUTONOMOUS_TEAMMATES_CLOUD_BLUEPRINT.md`.
3. **Client Packaging Strategy:** Whenever an enterprise client asks for an *"AI employee that can browse the web, scrape protected competitor sites, or operate proprietary internal software without an API"*, we deploy this cloud blueprint on a dedicated GCP/Hetzner VM in under 5 minutes.
