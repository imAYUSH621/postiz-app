# Distribution readiness audit — 2026-11-11

## Decision

Use Postiz as the distribution scheduler and channel registry. Keep Flow / the content engine upstream as asset producers. The Postiz codebase has a Public API suited to a local agent or external worker; the current custom n8n workflow files are **drafts only** and must not be activated as-is.

## Evidence checked

- The Postiz repository is on branch `codex/postiz-distribution-readiness`; the pre-existing `main` branch was clean before this audit.
- `apps/backend/src/public-api/routes/v1/public.integrations.controller.ts` implements the Public API under `/public/v1`, including `/integrations`, `/upload`, and `/posts`.
- `GET /posts` accepts `startDate`, `endDate`, and optional `customer`; it does not expose a `status=FAILED` query in `GetPostsDto`.
- The Public API controller exposes status/settings endpoints, but no `/posts/:id/reschedule` endpoint was found.
- Local Postiz invariant suite passed 8/8. This is local-only evidence, not a live publishing test.
- Direct DNS/connectivity probes to `auto.omnistu.com` and `n8n.omnistu.com` failed with “No such host is known” from this workstation. This does not prove the domains are unavailable from every network.
- No OAuth was started, no tokens or CredHub values were read, and no post was submitted.

## Confirmed issues in the custom distribution layer

1. **API route mismatch (corrected in this branch):** the templates now use `/api/public/v1/posts` relative to the configured host. The exact production base URL remains unverified and must be confirmed from the live deployment.
2. **Authorization handling (corrected in this branch):** Postiz API authentication is held in n8n's generic HTTP Header Auth credential; the expected value is the raw key, without `Bearer`. Workflow exports contain no key. Create this credential in the n8n UI and bind it after importing.
3. **Create payload mismatch (corrected in this branch):** templates now construct `type: draft|schedule`, ISO `date`, and `posts[]` containing `integration: {id}`, `value[]`, and provider `settings.__type`.
4. **Wrong channel identifiers (fail-closed guard added):** values such as `ig_omnistu_main` are internal labels, not the Postiz integration IDs returned by `/integrations`. Video/carousel templates now refuse all destinations until actual integration IDs are explicitly allowlisted in the workflow code.
5. **Video workflow has missing data plumbing:** intake produces `staged_file`, but no Postiz media upload occurs; the downstream node expects `uploaded_media_url` and variant fields that its upstream nodes do not produce. The AI node only has a model and temperature configured, with no prompt/messages or structured output contract.
6. **Carousel workflow cannot run on the stated n8n Cloud setup:** it invokes a local Windows Python file using an Execute Command node and `/tmp` paths. It also interpolates `product_id` into a shell command. Carousel generation must run in the local creator worker or an explicitly provisioned worker, with only validated output passed to Postiz.
7. **Retry workflow was not valid against this API (resubmission removed):** `GET /posts?status=FAILED` does not match the local DTO; `/posts/:id/reschedule` is absent. Workflow C is now read-only: it lists recent posts by date and reports API-reported errors; it never auto-resubmits.
8. **Cloud-compatible credentials/config:** the templates no longer depend on custom `$env` values. n8n Cloud documents that custom environment variables cannot be set/accessed on Cloud plans ([n8n Cloud plan features](https://support.n8n.io/article/n-8-n-cloud-subscription-features-per-tier)). URL placeholders, channel allowlists, and the Telegram alert destination must still be configured explicitly.
9. **Intake webhook is not connected:** `process_intake(..., webhook_url=...)` accepts but never uses `webhook_url`. It stages files and updates a JSON ledger only; docs claiming it triggers n8n are inaccurate.
10. **Channel setup remains user work:** `REMAINING_USER_ACTIONS.md` still describes OAuth connection steps. Channel names in that document/matrix must be reconciled with actual accounts and returned integration IDs, not assumed connected.

## Upgrade sequence

1. The API shape, credential handling, inactive state, and no-retry monitor have been corrected in this branch; keep all workflows inactive until the actual deployment details and integration allowlists are entered.
2. Use a local creator worker to select one explicit persona, run Flow generation within its cost ceiling, verify the export, upload it to Postiz, and create a draft/scheduled post through the Public API.
3. At setup time, retrieve Postiz integrations and build a human-reviewed map from stable logical destination key -> integration ID, persona, platform, display name, and enabled state.
4. Use per-channel content/metadata and validation. Do not copy one caption and one payload blindly across formats.
5. Store the Postiz API key only in CredHub or an OS secret facility and inject it into the worker at runtime. Keep it out of environment dumps, workflow exports, JSON, and logs.
6. Begin in draft mode; test channel rendering manually. Switch to scheduled publishing only after integration mapping, OAuth, quotas, time zone, and channel policy are confirmed. Never retry a timed-out create request until its remote result has been reconciled.
7. After the first live post, prove the full chain with Postiz post ID, destination account, published URL/status, and media playback; only then broaden to other channels/personas.

## Acceptance evidence required for “ready”

- Postiz and n8n service reachability from the actual worker network, with TLS and correct base URLs.
- Live `GET /integrations` returns the expected, enabled integration IDs for each approved account.
- Each destination OAuth flow is complete and its provider accepts a private/draft pilot.
- A single generated asset passes identity/quality checks, uploads, schedules, publishes, and reconciles without duplicate submission.
- Recovery test proves auth errors stop, rate limits are bounded, and timeout after POST becomes `publish_unknown` until reconciled.
- Logs redact credentials; Git secret scan is clean; Postiz app and automation configuration have a recovery procedure.

## Branch verification

`python -m unittest tests.test_distribution_workflows tests.test_postiz_invariants -v` passed 12/12 offline tests on 2026-11-11. The structural tests prove workflow JSON shape and safety gates only; there has been no live n8n import, API request, OAuth, or publishing test.
