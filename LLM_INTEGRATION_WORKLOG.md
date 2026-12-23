# PANDA Irene FastAPI Integration Worklog

**Started:** 2026-11-01
**Last updated:** 2026-11-20
**Integration branch:** `integration/irene-fastapi`
**Application baseline:** `railway/pdf-reports-model-connection`
**Repository:** `winterblacksmith/PANDA`

## Rules

- Record every shell command before or immediately after it is run.
- Record GitHub and deployment actions even when they are not shell commands.
- Never record passwords, bearer tokens, API keys, or complete secret values.
- Do not run commands on Irene without first presenting the exact command to the project owner and receiving approval.
- Separate observed evidence from assumptions.

## Status at start

- The PERSEUS volume was not mounted on the Mac.
- GitHub was therefore used as the source of truth.
- `railway/pdf-reports-model-connection` was six commits ahead of `main`.
- `docs/panda-handoff-starter` contained the Docusaurus work but was one application commit behind the Railway branch.
- The Railway application branch connected directly to Ollama through `OLLAMA_HOST`.
- No `inference_gateway/`, `docker-compose.llm.yml`, `docker-compose.irene.yml`, or `scripts/local_llm.sh` files were present in the GitHub application branch.
- Previous Irene logs showed Ollama healthy and `qwen2.5:3b` downloaded successfully.
- Previous Irene logs showed the FastAPI gateway restarting because `/app/inference_gateway/__init__.py` was not readable by its non-root container user.

## Shell command log

### 2026-11-01, local discovery

Working directory: `/private/tmp`

```bash
pwd
ls -la '/Volumes'
find '/Volumes/PERSEUS 4TB/Visualization/tree_ai_demo' -maxdepth 2 -type d -name .git -print 2>/dev/null
```

Result:

- `pwd` returned `/private/tmp`.
- `/Volumes` contained only the `Macintosh HD` link.
- No PERSEUS Git worktree was available.

## GitHub/API action log

### 2026-11-01

1. Read repository metadata for `winterblacksmith/PANDA`.
2. Listed branches: `main`, `sql`, `railway/pdf-reports-model-connection`, and `docs/panda-handoff-starter`.
3. Compared `main`, Railway, and documentation branches.
4. Read the application model connector, Dockerfile, Railway configuration, requirements, and README from the Railway branch.
5. Checked for the FastAPI gateway, Irene Compose files, and local LLM helper script; these paths were absent from the GitHub Railway branch.
6. Created `integration/irene-fastapi` from `railway/pdf-reports-model-connection`.

## Planned phases

1. Recover or recreate the authenticated FastAPI gateway and Irene Docker files.
2. Add unit tests for authentication, health checks, model listing, and generation.
3. Change PANDA's model connector to support the gateway URL and token while retaining direct local Ollama compatibility.
4. Run local static and unit tests.
5. Present each Irene command for approval, one command at a time.
6. Validate the gateway inside Irene before exposing any network route.
7. Configure staging Railway variables without writing secret values to Git.
8. Test a real multi-turn model response through the deployed PANDA site.
9. Reconcile the integration and documentation branches after validation.

## Open questions and blockers

- The PERSEUS volume must be reconnected before its authoritative local worktree can be inspected.
- The current public HTTPS route from Railway to Irene has not yet been selected or verified.
- Irene gateway container permissions must be corrected and rebuilt.
### 2026-11-01, internal-copy search

Working directory: `/private/tmp`

```bash
find '/Users/shishirl/.codex/visualizations/2026/07/17/019f71a8-f409-7671-92fa-1835efa095c0' -path '*/inference_gateway/main.py' -print
find '/Users/shishirl/.codex/visualizations/2026/07/17/019f71a8-f409-7671-92fa-1835efa095c0' -name 'docker-compose.llm.yml' -print
find '/Users/shishirl/.codex/visualizations/2026/07/17/019f71a8-f409-7671-92fa-1835efa095c0' -path '*/scripts/local_llm.sh' -print
```

Result: no matching gateway, Compose, or helper-script files were found in the available internal Codex working copies. The implementation will be recreated on the integration branch from the previously established design and covered by tests.

### 2026-11-01, clean integration checkout

Working directory: `/Users/shishirl/.codex/visualizations/2026/07/17/019f71a8-f409-7671-92fa-1835efa095c0`

```bash
git clone --branch integration/irene-fastapi --single-branch https://github.com/winterblacksmith/PANDA.git PANDA-fastapi-integration
```

Result: the integration branch cloned successfully into an internal Mac workspace. This did not access Irene.

### 2026-11-01, repository instruction and call-site inspection

Working directory: `/Users/shishirl/.codex/visualizations/2026/07/17/019f71a8-f409-7671-92fa-1835efa095c0/PANDA-fastapi-integration`

```bash
find .. -name AGENTS.md -print
git status --short --branch
rg -n "def get_installed_ollama_models|def safe_ollama_chat|ollama\\.Client|ollama\\.list" app.py model_connection.py
```

Result:

- No `AGENTS.md` file was found.
- The checkout was clean on `integration/irene-fastapi`.
- Direct Ollama calls were found in `app.py` and `model_connection.py`; these are the client paths that must be routed through the shared gateway adapter.

## Additional GitHub/API audit actions

1. Read current model call sites in `app.py`, `fvs_streamlit.py`, `conversation_report.py`, and `model_connection.py`.
2. Confirmed that ordinary answers, FVS explanations, and PDF summaries all ultimately use `safe_ollama_chat`.
3. Confirmed that model discovery and the explicit connection test bypassed `safe_ollama_chat` and also require adapter changes.

## Implementation and validation log

All commands in this section ran in the local integration checkout at:

```text
/Users/shishirl/.codex/visualizations/2026/07/17/019f71a8-f409-7671-92fa-1835efa095c0/PANDA-fastapi-integration
```

No command in this section ran on Irene or modified Railway.

### Source inspection

```bash
sed -n '450,490p' app.py
sed -n '1560,1650p' app.py
sed -n '1,120p' model_connection.py
sed -n '1,180p' tests/test_app_smoke.py
sed -n '1,120p' requirements-dev.txt
sed -n '1,140p' .gitignore
```

Result: located the direct Ollama model-listing, chat, and connection-test paths
and confirmed the existing test/dependency layout.

```bash
chmod +x scripts/local_llm.sh
git diff --check
python3 -m compileall -q llm_client.py inference_gateway tests/test_llm_client.py tests/test_inference_gateway.py
docker compose --env-file .env.local-llm.example -f docker-compose.llm.yml -f docker-compose.irene.yml config
```

Result: helper script made executable; whitespace and Python compilation checks
passed; the initial Compose render passed.

### First test attempts

```bash
python3 -m pytest -q tests/test_llm_client.py tests/test_inference_gateway.py
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python3 -m pytest -q --tb=short tests/test_llm_client.py tests/test_inference_gateway.py
```

Result: both attempts stopped because the system Python did not have `pytest`.
This was an environment issue, not a failed test assertion.

```bash
git status --short --branch && ls -la && find . -maxdepth 2 -type f \( -name 'pyproject.toml' -o -name 'pytest.ini' -o -name 'requirements*.txt' -o -name 'uv.lock' -o -name 'poetry.lock' \) -print && git diff --stat && git diff --check
```

Result: confirmed the integration changes were isolated to the clean branch and
identified the repository requirements files.

```bash
sed -n '1,160p' requirements.txt && sed -n '1,120p' requirements-dev.txt && sed -n '1,260p' inference_gateway/main.py && sed -n '1,220p' llm_client.py && sed -n '1,240p' tests/test_inference_gateway.py && sed -n '1,220p' tests/test_llm_client.py
```

Result: reviewed all new gateway/client code and focused tests before installing
test dependencies.

### Isolated test environment

```bash
python3 -m venv .venv-test && .venv-test/bin/python -m pip install 'pytest>=8,<10' 'fastapi>=0.115,<1' 'httpx>=0.28,<1' 'ollama==0.6.2'
```

Result: the virtual environment was created, but package installation could not
resolve the package host under restricted local networking.

```bash
.venv-test/bin/python -m pip install 'pytest>=8,<10' 'fastapi>=0.115,<1' 'httpx>=0.28,<1' 'ollama==0.6.2'
```

Result: rerun with approved network access; the four focused-test dependencies
installed successfully.

```bash
.venv-test/bin/python -m pytest -q --tb=short tests/test_llm_client.py tests/test_inference_gateway.py
```

Result: 4 tests passed. One upstream Starlette deprecation warning was reported.

### Compatibility and documentation review

```bash
rg -n "connection_test\\(|get_installed_ollama_models|safe_ollama_chat|OLLAMA_HOST|PANDA_INFERENCE|Railway|Irene|Docker|FastAPI" README.md docs-site tests app.py model_connection.py .env.example railway.toml && git diff -- app.py model_connection.py llm_client.py inference_gateway/main.py docker-compose.llm.yml docker-compose.irene.yml scripts/local_llm.sh .env.example .gitignore requirements.txt requirements-dev.txt
```

Result: found an existing fake-client connection test and outdated instructions
for hosting Ollama directly on Railway. The fake-client seam was retained and the
documentation was changed to describe the authenticated Irene gateway.

```bash
sed -n '1,180p' README.md && sed -n '1,180p' docs-site/docs/getting-started/local-setup.md && sed -n '60,100p' tests/test_conversation_report.py && sed -n '1,240p' LLM_INTEGRATION_WORKLOG.md && sed -n '1,220p' scripts/local_llm.sh && sed -n '1,220p' docker-compose.llm.yml && cat docker-compose.irene.yml
find docs-site/docs -maxdepth 2 -type f -print | sort && sed -n '1,220p' docs-site/sidebars.js 2>/dev/null || sed -n '1,220p' docs-site/sidebars.ts
```

Result: reviewed current setup documentation, test compatibility, helper script,
Compose files, and Docusaurus navigation before editing.

### Full Python validation

```bash
.venv-test/bin/python -m pip install -r requirements-dev.txt
```

Result: all declared PANDA development and test dependencies installed in the
isolated local environment.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-test/bin/python -m pytest -q --tb=short tests
```

Result: 27 tests passed with three upstream deprecation warnings.

### Deployment artifact validation

```bash
git diff --check && python3 -m compileall -q llm_client.py inference_gateway tests/test_llm_client.py tests/test_inference_gateway.py && docker version --format 'Client {{.Client.Version}}; Server {{.Server.Version}}' && docker compose --env-file .env.local-llm.example -f docker-compose.llm.yml -f docker-compose.irene.yml config
```

Result: diff and compilation checks passed. Docker client `28.0.0` was present,
but Docker Desktop was not running, so the daemon check failed and the chained
Compose command did not run in this attempt. No image build was claimed.

```bash
docker compose --env-file .env.local-llm.example -f docker-compose.llm.yml -f docker-compose.irene.yml config
```

Result: Compose rendered successfully without the daemon. The rendered config
included the GPU request, private inference network, loopback-only gateway port,
model initializer, and persistent Ollama volume.

### Docusaurus validation and dependency audit

```bash
node --version && npm --version && test -d docs-site/node_modules && echo 'node_modules present' || echo 'node_modules absent'
```

Result: Node `v22.18.0`, npm `10.9.3`, and no existing `node_modules` directory.

The following commands ran from `docs-site/`:

```bash
npm install
npm run build
```

Result: 1,301 packages installed and the production Docusaurus build succeeded.
The initial install reported 44 dependency advisories.

```bash
npm audit --omit=dev --audit-level=high
```

Result: the first request failed because restricted networking could not resolve
the npm registry.

```bash
npm audit --omit=dev --audit-level=high
```

Result: rerun with approved network access; confirmed that the findings were not
all development-only.

```bash
npm audit fix
npm run build
```

Result: applied only npm's non-breaking lockfile fixes and rebuilt successfully.
The audit count fell from 44 to 29. Fifteen critical, one high, ten moderate, and
three low findings remain in the upstream Docusaurus toolchain; npm recommends a
forced breaking Docusaurus change for most remaining findings. No `--force`
operation was used.

### Final review and expanded security tests

```bash
git status --short --branch && git diff --stat && git diff --check && git diff -- docs-site/package.json docs-site/package-lock.json | sed -n '1,240p' && git diff --name-only
cat .gitignore && git check-ignore -v .venv-test/bin/python || true && cat inference_gateway/Dockerfile && cat inference_gateway/requirements.txt && cat .env.local-llm.example && cat .env.example
```

Result: reviewed all modified paths, confirmed the test environment is excluded
by its own virtual-environment ignore file, and verified no real token was placed
in either example environment file.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv-test/bin/python -m pytest -q --tb=short tests && git diff --check && python3 -m compileall -q llm_client.py inference_gateway tests/test_llm_client.py tests/test_inference_gateway.py
```

Result: after adding invalid-token, hidden-docs, and option-sanitization checks,
all 27 tests passed again; diff and compilation checks passed.

## Implemented files and behavior

- Added `llm_client.py` to select the authenticated FastAPI gateway when
  `PANDA_INFERENCE_URL` is set and retain direct local Ollama compatibility.
- Routed PANDA model discovery, answers, FVS explanations, and PDF report
  summaries through the shared adapter.
- Added bearer-token authentication, constant-time token comparison, model
  allowlisting, bounded inputs, safe option filtering, and generation caps.
- Added a non-root gateway image with readable application files, addressing the
  previously observed Irene container permission failure.
- Added Irene GPU Compose configuration, persistent model storage, automated model
  initialization, private Ollama networking, and loopback-only gateway binding.
- Added helper commands and tests for health, model listing, and a real chat call.
- Added Railway/Irene setup guidance to the README and Docusaurus documentation.

## Current verification boundary

- Local Python/unit/smoke validation: passed.
- Compose render: passed.
- Docusaurus production build: passed.
- Local gateway Docker image build: not run because Docker Desktop was stopped.
- Irene container rebuild/test: not run; every Irene command still requires
  explicit owner approval.
- Public HTTPS route and Railway end-to-end model response: not yet configured or
  tested.

### Secret scan and pre-commit review

```bash
rg -l --hidden --glob '!.git/**' --glob '!docs-site/node_modules/**' --glob '!docs-site/build/**' --glob '!.venv-test/**' '(cb1_[A-Za-z0-9_]+|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|Bearer[[:space:]]+[A-Za-z0-9._-]{20,}|PANDA_INFERENCE_TOKEN=[^<r][^[:space:]]{15,})' . || true
git status --short --branch
git diff --check
git diff --stat
```

Result: only `README.md` matched because its clearly labeled placeholder token
was intentionally long. No real CARTO, GitHub, model gateway, or bearer secret was
found. The branch contained only the expected implementation and documentation
changes, and the diff check passed.

```bash
rg -n 'PANDA_INFERENCE_TOKEN' README.md .env.example .env.local-llm.example docs-site/docs/architecture/irene-inference-gateway.md docker-compose.llm.yml model_connection.py && git diff -- README.md app.py model_connection.py llm_client.py inference_gateway/main.py inference_gateway/Dockerfile docker-compose.llm.yml docker-compose.irene.yml scripts/local_llm.sh tests/test_inference_gateway.py tests/test_llm_client.py docs-site/docs/architecture/irene-inference-gateway.md docs-site/docs/getting-started/local-setup.md docs-site/sidebars.ts .env.example .env.local-llm.example requirements.txt requirements-dev.txt .gitignore
```

Result: manually verified every token occurrence was a placeholder, variable
reference, or explanatory label and reviewed the final application, gateway,
Compose, test, and documentation diff.

### Recorded final Git commands

The following exact commands are the planned final branch publication commands.
They are recorded before execution so that the publication action itself is part
of this repository log:

```bash
git add .env.example .env.local-llm.example .gitignore LLM_INTEGRATION_WORKLOG.md README.md app.py docker-compose.irene.yml docker-compose.llm.yml docs-site/docs/architecture/irene-inference-gateway.md docs-site/docs/getting-started/local-setup.md docs-site/package-lock.json docs-site/sidebars.ts inference_gateway llm_client.py model_connection.py requirements-dev.txt requirements.txt scripts/local_llm.sh tests/test_inference_gateway.py tests/test_llm_client.py
git diff --cached --check
git status --short --branch
git commit -m "Add authenticated Irene FastAPI inference gateway"
git push origin integration/irene-fastapi
```

Publication result:

- The staging and cached-diff checks passed.
- Commit `182e396` was created with message
  `Add authenticated Irene FastAPI inference gateway`.
- The first `git push origin integration/irene-fastapi` attempt failed because
  restricted local networking could not resolve `github.com`.
- The same recorded push command was rerun with approved network access and
  successfully updated the remote branch from `29db258` to `182e396`.

The final log-only follow-up uses these recorded commands:

```bash
git add LLM_INTEGRATION_WORKLOG.md
git diff --cached --check
git commit -m "Record FastAPI integration validation results"
git push origin integration/irene-fastapi
git status --short --branch
git log -2 --oneline
```

## Claude Code handoff document, November 1, 2026

The publication follow-up above completed successfully as commit `cb20f4b` and
was pushed. The branch was clean before creating the handoff.

The user then asked whether a comprehensive context document existed and requested
a single handoff document for Claude Code. Read-only inspection commands used:

```bash
rg --files -g '*.md' -g 'CLAUDE*' -g 'AGENTS.md' -g '!node_modules' -g '!.venv*' -g '!build' -g '!.git' | head -n 100
sed -n '1,110p' docs-site/docs/implementation-walkthrough.md
sed -n '1,90p' docs-site/docs/architecture/sql-chat.md
sed -n '1,70p' docs-site/docs/overview.md
git status --short --branch
git log -3 --oneline
sed -n '1,220p' llm_client.py
sed -n '1,180p' scripts/local_llm.sh
sed -n '1,100p' railway.toml
sed -n '1,110p' Dockerfile
rg -n '^def |^class |sqlite|PANDA_STORAGE' fvs_integration.py conversation.py conversation_report.py app.py | head -n 100
```

Result: no single comprehensive current handoff existed. Confirmed clean branch
at `cb20f4b`, model adapter behavior, helper limitations, Railway build/start
configuration, and SQLite/storage call sites. Older docs still use Canopy and
describe local-only deployment, so those claims were flagged as historical.

File edits made with the patch editor:

- Created `PANDA_CLAUDE_HANDOFF.md` with project identity, user preferences,
  architecture, source map, branch and path history, SQL/FVS/raster semantics,
  configuration, security constraints, test evidence, unverified infrastructure,
  known implementation caveats, ordered continuation plan, and acceptance tests.
- Included the mandatory per-command Irene approval rule and the requirement to
  maintain this log. Included no secret values.
- Updated this worklog with the inspection commands and handoff creation record.

Final local validation commands (recorded before execution):

```bash
git diff --check
wc -l -w PANDA_CLAUDE_HANDOFF.md
git status --short --branch
```

The handoff and this log addition are local changes, not a new deployment or
publication. No Irene command or Railway mutation was performed.

## Railway to Irene verification preparation

Commands ran in the internal `PANDA-fastapi-integration` checkout:

```bash
git status --short --branch
git log -3 --oneline
ls /Volumes
sed -n '1,100p' scripts/local_llm.sh
command -v railway
bash -n scripts/local_llm.sh && git diff --check && .venv-test/bin/python -m pytest -q tests
```

The checkout was at `cb20f4b` with local handoff edits. PERSEUS was not
mounted and the Railway CLI was not found. Added a gateway smoke check that
fails on HTTP errors, missing authentication enforcement, a missing model,
or an empty/incomplete generation. Also fixed the optional logs argument.
Shell syntax and diff checks passed; all 28 local tests passed (13 warnings).
The new test used mocked Ollama, not live Irene inference. Changes are local.
No Irene command, Railway mutation, commit, or push was performed.

## 2026-11-06: Live Irene inference verified

User approved continuing the proposed short local inference test. Read-only
terminal snapshots showed the rebuilt gateway running and authenticated tags
working. User-run logs showed the earlier Ollama chat completed in 63 seconds,
after the caller's 60-second timeout.

Commands executed by this agent in this step:
- `ssh -o BatchMode=yes -o ConnectTimeout=10 shishir@128.192.48.10 'sed -n "1,200p" ~/PANDA/inference_gateway/main.py'`
  First restricted attempt was denied locally; approved elevated retry succeeded.
- `ssh -o BatchMode=yes -o ConnectTimeout=10 shishir@128.192.48.10 'cd ~/PANDA && python3 -'`
  Python supplied over stdin read `docker compose --env-file .env.local-llm -f
  docker-compose.llm.yml config --format json` in memory, then POSTed one
  authenticated request to `http://127.0.0.1:8000/api/chat`. Payload: model
  `qwen2.5:3b`, message `Reply with only the word READY.`, `stream:false`,
  `keep_alive:0`, `options.num_predict:8`, client timeout 120 seconds.

Result: HTTP 200, model qwen2.5:3b, reply READY, elapsed 4.57 seconds,
load_duration 4416860677 ns, prompt_eval_duration 72205000 ns,
eval_duration 15918000 ns, eval_count 2. No secrets printed or persisted.
No server files, containers, host settings, public ingress, or Railway settings
were changed by these commands. This verifies local inference, not Railway
connectivity. Shared compute was used for this single approved request.

## 2026-11-07: Consolidated session record and contract warning

Added IRENE_SESSION_RECORD.md covering user-run commands, agent-run SSH and
the complete successful inference script, outcomes, uncertainties, safety
boundaries and next steps. Token values are excluded. Local llm_client.py uses
/v1/models and /v1/chat, while the running Irene gateway inspected remotely
uses /api/tags and /api/chat. Align these before configuring Railway.
PERSEUS is not mounted; documents remain in the internal integration checkout.
No Irene or Railway changes, commit, or push during this documentation task.

## 2026-11-07: Documentation publication requested

User requested publishing the logs and detailed administrator/Railway steps.
Added RAILWAY_IRENE_DEPLOYMENT_PLAN.md: two alternative ingress routes, port
scope, reviewed gateway API migration, staging variables/tests and rollback.
This is a proposed runbook; its deployment commands have NOT been executed.
Read-only local inspection included `git status --short --branch`,
`git remote -v`, `git diff --stat -- LLM_INTEGRATION_WORKLOG.md`,
`git log -1 --format='%h %s'`, and sed of gateway/client/Compose files.
Consulted official Railway environment/variable and Cloudflare firewall docs.
Publication commands for this docs-only change:

```bash
git diff --check
git add -- LLM_INTEGRATION_WORKLOG.md IRENE_SESSION_RECORD.md RAILWAY_IRENE_DEPLOYMENT_PLAN.md
git diff --cached --stat
git commit -m "Document Irene inference verification and Railway rollout plan"
git push origin HEAD:integration/irene-fastapi
git status --short --branch
```

Commit/push results are reported in chat; do not infer success from this command
record alone. Existing unfinished code and handoff changes are excluded.

## 2026-11-19: Hosted-first provider chain (Groq -> Gemini -> local)

User asked to route PANDA to Groq and Gemini free-tier models first, with the
local route as fallback. Edits:

- `llm_client.py`: `chat()` now walks `provider_chain()`. Default order is
  groq, gemini, local; hosted providers are included only when `GROQ_API_KEY` /
  `GEMINI_API_KEY` is set. `PANDA_LLM_PROVIDERS` overrides order/membership.
  Hosted calls use the OpenAI-compatible chat-completions endpoints via httpx
  (no new dependency). Ollama options map `num_predict`->`max_tokens`,
  `temperature`, `top_p`; GPU/context options are dropped for hosted calls.
  Fallback on 401/403/404/408/409/413/422/429/5xx, network errors, malformed or
  empty answers. Per-provider cooldown (Retry-After or 60 s; 600 s for bad
  keys). Responses carry `provider`, `provider_label`, `fallback_errors`.
  Existing gateway/direct-Ollama code is unchanged as the `local` provider.
- `app.py`: runtime caption reports which provider answered; CPU retry only
  runs when direct Ollama is the only provider.
- `model_connection.py`: connection test exercises the full chain and names the
  provider that answered plus earlier failures; panel shows the chain order.
- `tests/test_llm_router.py`: 9 mocked tests (order, key gating, option mapping,
  429 fallthrough + cooldown, local fallback, empty answers, total failure,
  key not leaked into errors). Full suite: 36 passed, 3 upstream warnings.
- Defaults chosen after checking provider docs on 2026-11-19: Groq lists
  llama-3.3-70b/3.1-8b as Enterprise-only, so the default is
  `openai/gpt-oss-120b`; Gemini default is `gemini-2.5-flash` (free tier;
  Google may use free-tier content to improve products, noted in README).

Not done: no live Groq/Gemini request (no keys in this environment), no Railway
variable change, no Irene command, no push. The previously logged Irene
gateway route mismatch (`/api/*` vs `/v1/*`) still affects the local fallback.

## 2026-11-20: Fixes after first live Railway test of hosted providers

User's staging test reported: "Groq returned an empty answer; Google Gemini
returned HTTP 404; Direct Ollama chat failed: Failed to connect to Ollama."
Compared with the working KTPI backend (ktpuga/KTPI, backend/app/ai.py and
config.py), which sends reasoning_effort=low to gpt-oss/Gemini, sets no tiny
token cap, defaults Gemini to gemini-3.5-flash-lite, and falls back across
models within a provider on 404/429/5xx.

Causes and fixes in `llm_client.py`:
- Groq empty answer: gpt-oss-120b reasons before answering and the reasoning
  counts against max_tokens; the connection test sent max_tokens=24. Now sends
  reasoning_effort=low (PANDA_REASONING_EFFORT) and max_tokens >= 2048 for
  reasoning models.
- Gemini 404: gemini-2.5-flash not available to this key. Default is now
  gemini-3.5-flash-lite (KTPI's working default) with per-provider fallback
  models (PANDA_GROQ_FALLBACK_MODELS / PANDA_GEMINI_FALLBACK_MODELS).
  A 401 stops trying that provider's other models.
- Ollama failure: Railway has no local Ollama. Local is now excluded from the
  default chain on Railway when no Irene gateway URL or OLLAMA_HOST is set.
- `model_connection.py`: removed the variable-setup code blocks from the UI.
  They contained only literal placeholders (no real keys were displayed), but
  setup notes do not belong in the user-facing app; README covers them.
- `scripts/bench_providers.py`: per-provider timing script (no fallback).

Tests: 39 passed (12 router tests incl. 404 model fallback, reasoning payload,
Railway local skip). Not yet re-verified live on Railway.

## 2026-11-20: Token usage and limits panel; dated documentation

User asked for KTPI-style token usage plus total limits and remaining quota in
PANDA, and for every document to show when it was last updated.

- KTPI (ktpuga/KTPI) records input/output tokens per run from each response's
  `usage` field but does not show limits. PANDA now does both.
- `llm_usage.py` (new): stores per-day (Pacific) requests and prompt/completion
  tokens per provider and model in `<PANDA_STORAGE_DIR>/llm_usage.sqlite`;
  stores Groq's `x-ratelimit-*` headers (daily requests limit/remaining,
  per-minute tokens limit/remaining, reset times). Gemini sends no quota
  headers (confirmed on Google's developer forum), so its limits come from
  `PANDA_GEMINI_DAILY_REQUESTS` (default 500, KTPI's documented Flash-Lite
  allowance). Groq defaults 1,000 RPD / 200,000 TPD from Groq's Free plan table
  for gpt-oss models (checked 2026-11-20). Counts only; no text or keys stored.
- `llm_client.py`: every answer carries `usage`; successful requests are
  recorded; Ollama `prompt_eval_count`/`eval_count` used for local answers.
- `model_connection.py` + `app.py`: sidebar "Model usage today" panel with
  used / limit / left and progress bars, live Groq per-minute tokens, and the
  last answer's token count.
- Docs: new `docs-site/docs/architecture/model-providers.md`; every docs-site
  page now has `last_update` front matter (dates from git history) and
  `showLastUpdateTime` is enabled; README and this worklog carry a dated header.
- Tests: 44 passed (5 new usage tests incl. no text/keys in the usage DB).

## 2026-11-20: v1.1 — dataset library, dataset-aware chat, PDF fixes, UI refresh

From the user's staging test (two PDF reports and screenshots):

- Model could not "see" the dataset: general-chat prompts carried no dataset
  information, so the model asked the user to confirm columns (Acres, TCuFt,
  Age) that PANDA had just queried. `app.describe_dataset_for_model` now builds
  a cached profile (rows, columns, types, ranges, top values, FVS tool list; no
  raw rows) passed via `conversation.chat_messages(dataset_context=...)` with
  rules not to ask about listed columns. Routing (`is_data_request`) now sends
  "analyze that data", "age class breakdown", "volume per acre", "spatial"
  requests to the verified tools.
- PDF: narrow/no-break spaces (U+202F etc.) rendered as "[U+202F]"; now mapped
  to spaces. Markdown tables/bullets/headings/rules are rendered properly.
  "Summary model" now names the provider that wrote the summary (was the local
  model name). Messages labelled "You" / "PANDA".
- Storage: chats were in `PANDA_STORAGE_DIR/canopy.sqlite` but uploads went to
  the image's `data/` folder (lost on redeploy). New `dataset_library.py`
  stores uploads under `PANDA_STORAGE_DIR/library/`, groups companion files,
  supports FVS CSV + shapefile uploads, deletes uploaded items only, and
  detects whether storage is on a Railway volume (`RAILWAY_VOLUME_MOUNT_PATH`).
  Library dialog replaces the Import popover and dataset dropdown.
- UI: darker Forest theme (text contrast 17.8:1 on background, 16.6:1 on
  sidebar); wordmark top-centered; white New chat button; rounded floating
  prompt bar with centered text and high-contrast send button; user/assistant
  avatars restored, user turns as bubbles; usage ring (hover card) and report
  download circle top-right; themed popovers/dialogs; version "PANDA v1.1"
  bottom-right (`version.py`). Light theme checked for contrast.
- Dockerfile: `STREAMLIT_CLIENT_TOOLBAR_MODE=minimal`, theme primary colour.
- Docs: new `docs-site/docs/data/dataset-library.md`; model-providers page and
  README updated; all with last-updated dates.
- Verification: 52 tests passed; app rendered locally and screenshotted in
  Forest and Light themes (welcome, chat, report menu, library dialog). Not yet
  verified on Railway.

## 2026-11-20: Library redesign, answer flags, model-written data answers

- Library dialog redesigned (rows with type icons, pill Analyze, Analyzing
  badge, search + type filter, storage notice, visible close button). User's
  staging screenshot showed the "not on a persistent volume" warning: the
  Railway service has no volume at /app/storage yet.
- Sidebar collapse/expand arrows were hidden until hover, grey on dark, and
  covered by the wordmark; now always visible and clickable. Report download
  icon was 2.5 px off-centre (Streamlit's -5px chevron margin); fixed.
- `response_actions.py`: flag button on every answer (CSV, FVS, raster,
  history and live) saving to `response_flags` in canopy.sqlite; CSV export in
  Model connection; three-dots menu replaces "Response options".
- `grounded_answers.py`: data answers (CSV results incl. species lists and
  "map not possible", FVS results incl. no-match) are model-written from
  verified facts + dataset profile; numbers checked against facts with one
  correction retry; labelled template only when AI is off/unreachable. Removed
  the keyword blocklist that discarded valid model answers.
- Tests: 56 passed. Locally verified UI and the unreachable-model path; a live
  model answer was not tested here (no keys in this environment).

## 2026-11-20: Theme persists across refresh; usage read errors shown

- Theme reset to Forest on refresh because Streamlit starts a new session per
  page load. The theme is now mirrored in the URL (`?theme=Light`) and read
  back on load. Verified in Chrome: Light survives a reload.
- Usage ring dropping to 0: usage counts live in
  `PANDA_STORAGE_DIR/llm_usage.sqlite`; without a Railway volume each redeploy
  starts empty. Separately, a failed usage read was shown as 0%; it now shows
  "!" with "Usage could not be read". Groq's live request numbers return on the
  next Groq answer.
- Noted for design (not implemented): chats are shared across all visitors
  because chat rows are keyed only by dataset, not by user.

## 2026-11-20: Bamboo favicon

Browser tab icon now uses the PANDA bamboo mark (stalk + leaves from
`assets/panda-mark.svg`, without the orbit text, which is unreadable at 16 px)
on a forest-green rounded tile: `assets/panda-favicon.svg` (source) and
`assets/panda-favicon.png` (256 px, rendered with Chrome). Set via
`st.set_page_config(page_icon=...)`; verified served as image/png.

## 2026-12-04: Current overview and landowner drafting proposal

User requested correcting the outdated overview and planning Introduction /
Property Location drafting from three supervisor-provided management-plan PDFs.
Work based on main e558d6b, isolated from the dirty old integration checkout.

Changes:
- Overview now describes PANDA, shared hosted/local provider routing, query
  evidence, persistence requirements, heuristic grounding limitations and lack
  of per-user chat isolation. Removed false local-only data claims.
- Updated landing page flow, navbar/footer/sidebar branding and repository
  links. Kept existing hosting URL/baseUrl unchanged: current deployment
  configuration was not verified and no hosting migration was authorized.
- Added architecture/landowner-plan-drafting.md, clearly PROPOSED. Includes
  privacy gate, structured intake, page-aware PDF evidence, owner confirmation,
  typed acreage scopes, grounded drafts, forester review, optional GIS enrichment,
  exports and acceptance tests. No feature implementation is claimed.
- Read relevant PDF pages locally with pypdf and rendered/inspected them using
  pypdfium2. No source PDFs, owner contact details or copied plan paragraphs
  were added to Git or sent to a hosted model service.

Operational commands (inspection reads omitted here; no Irene operations):

```bash
git fetch origin main
git worktree add -b docs/current-overview-landowner-plan '/Users/shishirl/.codex/visualizations/2026/07/17/019f71a8-f409-7671-92fa-1835efa095c0/PANDA-docs-current' FETCH_HEAD
```

First fetch was locally blocked by network restrictions; approved retry succeeded.
In the new worktree's docs-site directory, reused existing same-version
Docusaurus 3.10.2 dependencies without installing packages:

```bash
ln -s '/Users/shishirl/.codex/visualizations/2026/07/17/019f71a8-f409-7671-92fa-1835efa095c0/PANDA-fastapi-integration/docs-site/node_modules' node_modules
npm run build
```

Production build passed; git diff --check passed. Node emitted a localStorage
experimental warning and Docusaurus could not update its local update-check
cache; neither prevented the build. No suggested sudo/chown command was run.
Runtime: Node v26.13.1. Rendered PDF review images are temporary under
/private/tmp/panda-plan-review, not repository artifacts. This was a documentation
change only: no commit/push, live deployment, server changes or model calls.

## Landowner plan questionnaire prototype

Created `feature/landowner-plan-prototype` from the docs worktree at
`e558d6b`, carrying forward the pending overview correction. No changes to
the PANDA dashboard entry point, the existing data tools, Railway or Irene.

- Added a separate loopback-only Streamlit entry point. A questionnaire
  becomes a reviewable fact sheet, then two editable draft sections with
  references to that snapshot. Resubmitting the form invalidates the draft.
  The text download includes the fact sheet, unanswered items and draft
  status, and calls out manual edits as unchecked.
- Distinct acreage scopes and approximate/unknown values are preserved.
  Templates always supply property text. Optional local Ollama receives
  only field counts/availability and selects from reviewed style and ordering
  choices. No service credentials or source PDF content are used, no disk
  storage is added and there is no external provider fallback.
- Prototype documentation now distinguishes what works from follow-on PDF
  extraction, project isolation, forester approval and GIS enrichment.

Commands (Python executable here was the existing
`PANDA-fastapi-integration/.venv-test/bin/python`):

```bash
git switch -c feature/landowner-plan-prototype
python -m pytest -q tests/test_landowner_prototype.py
python -m pytest -q tests
cd docs-site
npm run build
```

From the repository root, launched the actual site for a browser test:

```bash
python -m streamlit run landowner_prototype.py --server.address 127.0.0.1 --server.port 8504 --server.headless true --browser.gatherUsageStats false
```

The restricted sandbox blocked the first loopback bind; scoped retry worked.
Headless Chrome via the existing Playwright package ran the fictional intake,
confirmation and download. Checked the draft text, acreage reference, and
downloaded file header/fact sheet; stopped the server with Ctrl+C afterward.
Test results: 75 Python tests passed (19 new), Docusaurus production build
passed, browser flow passed. The optional Ollama request and failure path were
tested with mocks; no live local model was available and none was installed
or downloaded. No Railway/Irene runs, no real landowner data used.
