---
name: mobile-agent-testers-ops
description: "Use when running or debugging mobile-agent-testers runs."
version: 1.0.0
author: Hermes Agent
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [mobile, agents, github-actions, testing, claude-code, personas]
    category: software-development
    related_skills: [github, hermes-agent]
---

# Mobile Agent Testers — operations

## When to use

- Running or debugging **pierridotite/mobile-agent-testers** (the persona-driven
  GitHub-Actions testers; setup itself is covered by the read-only
  `mobile-agent-testers:setup` plugin skill).
- Wiring a custom LLM provider — self-hosted, OpenRouter, DeepSeek, Kimi, GLM, MiniMax, Qwen,
  or any Anthropic-compatible endpoint — in place of the Claude secrets.
- A run failed or finished empty and you need to know whether it's inputs, the account,
  or the model.

## What this is

Companion to the plugin skill: the OPERATIONAL layer — custom LLM provider wiring, smoke
runs, and failure diagnosis, the parts the plugin's static text predates.

## Repo creation (when the plugin's setup path applies)

`setup.sh` only offers the two Claude credentials. With `gh` authenticated, creation and
setup are deterministic without the interactive script — ask the user for the name and
public/private, then:

```bash
gh repo create <name> --template pierridotite/mobile-agent-testers --public --clone
# (gh repo create accepts --clone but NOT --cd — it silently prints help instead)
cd <clone>
KEYDIR="$HOME/.mobile-agent-testers"; mkdir -p "$KEYDIR"; chmod 700 "$KEYDIR"
PRIV="$KEYDIR/<owner>_<repo>.pem"
[ -f "$PRIV" ] || { openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:4096 -out "$PRIV"; chmod 600 "$PRIV"; }
openssl pkey -in "$PRIV" -pubout -out results_public.pem
openssl rand -hex 32 | gh secret set ARTIFACT_PASSPHRASE   # stdin, never argv
git add results_public.pem && git commit -qm "Add results public key" && git push -q
```

## Custom LLM provider (no Claude secret)

Any Anthropic-compatible endpoint: set the `LLM_API_KEY` secret, then run with
`-f llm_base_url=<base URL> -f model=<provider model name>`. `scripts/llm_env.sh` on the
runner points Claude Code at that URL and forces every model slot (including background
"haiku" calls) to `model`; the key never appears in logs.

1. **Set the key without displaying it.** The user does this in their own
   terminal — the agent never reads the key (same rule as every other
   credential):
   ```bash
   # from the file holding it, without ever printing it
   grep '^YOUR_PROVIDER_KEY_ENV=' ~/.your-provider/.env | head -1 \
     | cut -d= -f2- | tr -d '"'" | tr -d '\r' | gh secret set LLM_API_KEY
   # or, simplest, let gh prompt:
   gh secret set LLM_API_KEY      # reads the value from stdin
   ```
2. **Probe the endpoint** — Anthropic Messages format (`/v1/messages`) AND image input.
   Endpoint table (self-hosted, OpenRouter, DeepSeek, Kimi, GLM, MiniMax, Qwen) and
   self-hosted-gateway specifics: `references/providers.md`. Testers screenshot every step, so an
   endpoint that silently drops images is useless.
   Stage the auth header in a file (never inline the key on a command line) and send a
   1x1 PNG with a one-word question; expect 200 and a color reference in the reply or
   thinking block:
   ```bash
   # the user exports the key into their shell once, e.g. read -rs KEY
   HDRF="$TMPDIR/probe.hdr"; printf 'x-api-key: %s\n' "$KEY" > "$HDRF"
   IMG=$(python -c "import base64;print(base64.b64encode(base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==')).decode())")
   curl -s -m 40 -X POST <base_url>/v1/messages \
     -H "x-api-key: $(cat "$HDRF" | cut -d' ' -f2-)" -H "anthropic-version: 2023-06-01" \
     -H "Content-Type: application/json" \
     -d "{\"model\":\"<model>\",\"max_tokens\":32,\"messages\":[{\"role\":\"user\",\"content\":[{\"type\":\"image\",\"source\":{\"type\":\"base64\",\"media_type\":\"image/png\",\"data\":\"$IMG\"}},{\"type\":\"text\",\"text\":\"What color is this 1x1 image? One word.\"}]}]}"
   ```
   (Chat-format-only endpoints also answer `POST /v1/chat/completions` with a Bearer
   header — the testers need the Messages route regardless.) Model list:
   `GET <base_url>/models` with the same key.
3. **Smoke run** — one persona, one platform (the documented first-run shape):
   ```bash
   gh workflow run agent-testers.yml -f llm_base_url=<base_url> -f model=<model> \
     -f android_personas=anna -f ios_personas=none
   ```
   (Add `-f max_budget_usd=<n>` on the first run of any custom provider — see the
   no-default-budget pitfall below.)

### Provider pitfalls

- `llm_base_url` set ⇒ **no default budget**: `llm_env.sh` only caps Claude ($3) because it
  knows Claude's prices; a custom endpoint is uncapped and thinking models emit more output
  tokens. Pass an explicit budget input on first runs.
- `model` must be the provider's real model name — `sonnet|opus|haiku|default` with a base
  URL is a hard error (`llm_env.sh`: "put the provider's model name in the model input").
- `llm_base_url` is mutually exclusive with the `codex:`/`gemini:`/`opencode:` model forms:
  Codex wants `codex:<model>` + URL; Gemini and OpenCode refuse `llm_base_url` entirely.
- The template is built and tested with Claude models. A weaker model may stop early, loop,
  or fail a tool call — that's the model, not the setup. Judge one persona before a batch.
- `llm_base_url` takes NO trailing `/v1`: `llm_env.sh` sets `ANTHROPIC_BASE_URL=${LLM_BASE_URL%/}`
  and Claude Code appends `/v1/messages` itself — a `/v1` suffix becomes `.../v1/v1/messages`.

## Testing a real app (prebuilt APK)

To point the testers at an app you already have (not the demo Tiny Todo), stage the APK in the
testers repo and use the `android_build` + `apk_path` inputs. Paths are relative to `app_dir`.

```bash
mkdir -p apps/<name> && cp <local>.apk apps/<name>/app.apk
git add apps/ && git commit -qm "Add <name> APK" && git push -q
```

Then run with a no-op build command + `apk_path` relative to the app dir:

```bash
gh workflow run agent-testers.yml -f llm_base_url=<base_url> -f model=<model> \
  -f android_personas=anna -f ios_personas=none \
  -f app_dir=apps/<name> -f android_build=true -f apk_path=app.apk
```

### Pitfalls

- **`framework=native` is NOT a prebuilt shortcut.** With no `android_build`, `native` falls into
  the gradle branch (`android.sh:49`) and dies on `cd: android: No such file or directory` because
  a bare APK has no `android/` subdir. `android_build` (non-empty) is what forces the custom /
  prebuilt path; it sets `FW=custom` and just copies `ARTIFACT` (apk_path) to `app.apk`.
- **`apk_path` is relative to `app_dir`**, not the repo root. `app_dir=apps/<name>` +
  `apk_path=app.apk` → the APK at `apps/<name>/app.apk`. (Passing `apk_path=apps/<name>/app.apk`
  with `app_dir=apps/<name>` double-prefixes and 404s.)
- **`android_build` is the build COMMAND, not a flag.** It runs via `bash -c`, so a no-op like
  `true` is the cleanest value to satisfy the "required with BUILD_COMMAND" check. Any harmless
  command works.
- **The build is public but the APK is encrypted** — `Encrypt APK` re-encrypts with
  `ARTIFACT_PASSPHRASE`; the public log only shows the source repo + `apk_sha256`. A real app's
  APK in a public repo is fine (it's a debug build), but note the whole repo (APK included) is
  world-readable.
- **`MAX_BUDGET_USD` is a repo ACTION VARIABLE**, set via the REST API
  `PUT /repos/<o>/<r>/actions/variables/MAX_BUDGET_USD` — it 404s without Actions-variables write
  scope. With no cap, a single persona is still fine (observed 47 turns / $0.64 on a self-hosted
  model); only a full-persona batch (20 mobile / 24 with web) needs the cap set.
- **Two apps = two separate runs** (one `app_dir` per run). Launch both; they queue and the free
  ubuntu runner runs them one at a time (second stays `queued/` with zero jobs until the first
  finishes). `gh run cancel <id>` a stale one (a completed run can't be cancelled — "Cannot
  cancel a workflow run that is completed"). Collect the finished one immediately — don't wait
  for the pair; each `collect.sh` is independent.

## The repo is a multi-app tester (reuse, no hard limits)

The testers repo is app-agnostic — personas, briefs, the `LLM_API_KEY` provider, `ARTIFACT_PASSPHRASE`
and the workflow all live once; only `app_dir` picks what a run tests. To reuse for another app:
stage its APK under `apps/<name>/` (or point `-f source_repo=owner/repo -f ref=<branch> -f
app_dir=<subdir>` at a git repo and let the runner build it), push, and run with `-f app_dir=
apps/<name>`. Same personas, same provider, same everything. The same repo also covers iOS (macOS
runners) and web (`web_personas` + `web_url`) for one app.

**Concurrency is a usage choice, not a limit.** The job matrices have `max-parallel` (android 10,
web 10, ios 5 — free-plan macOS cap). It only SPACES jobs out; on a free runner they execute one
at a time regardless, so `-f android_personas=a,b,c` is 3 sequential agent sessions, not 3
parallel. Don't hard-cap or enforce a ceiling — just pass as many personas as a given run needs.
(`max-parallel` is the lever if you ever want to force 5-at-a-time on a paid plan; leave it at the
upstream default otherwise.)

## Watching a run

A successful run goes plan → build-android/ios → android/ios (per persona) → web. Poll
with `gh run view <id> --json status,conclusion,jobs`. The android/ios job is the long one
(emulator boot + the agent loop); a build job is minutes, an agent job is 15–35+ — a real app
with no obvious entry point runs far longer than the two-screen demo (144 turns / 30+ min on
a single persona). Read the per-step state with `gh api .../actions/jobs/<id> -q '.steps[]'`
to see WHERE it is (step 17 "Emulator + agent" in progress = the loop is live), not just that
it's running. For long waits, use a background `sleep N && gh run view ...` terminal with
notify_on_complete — foreground timeouts cap at 600s and the agent job routinely exceeds it. When the job is `completed/success`, collect:

```bash
bash scripts/collect.sh <run id>   # decrypts into runs/<id>/, prints turns + cost
```

## Judging a finished run

- **The report is `runs/<id>/SUMMARY.md`** — per-issue severity/screen/class, a
  personas-found-each-class table, and a per-agent table (turns, cost, screenshots,
  distinct, no-effect actions). That per-agent table comes from the tools, not the agent's
  prose: it's the ground truth for whether the agent actually worked.
- **Score the DEMO run against `demo-app/BUGS.md`** (the 11 planted Tiny Todo bugs). A
  persona that never leaves sign-up only scores the sign-up bugs — an agent that stops at
  the first screen isn't broken, it just hasn't reached the Home-screen bugs. Read which
  SCREEN the findings are on before calling the run weak. A REAL-APP run has no bug sheet:
  judge it by the per-agent table instead — `Different` screenshots close to total and `no-
  effect actions` near 0 means the agent genuinely explored; a report full of one-screen
  findings plus a low turn count means it never got past the first screen.
- **`runs/<id>/<persona>/results/agent-output.json` can be empty** (0 issues, no score) on
  non-Claude models while SUMMARY.md still assembles fine from what collect can read. A
  Claude Code warning `[unrecognized_model] <provider model>` in `agent-errors.txt` is
  expected for a custom model id and is NOT a failure. Judge the run by SUMMARY.md + the
  per-agent table, not by the structured JSON.
- Judge ONE persona's quality before scaling to a batch; a batch only multiplies the
  per-persona verdict.

## Failed runs

Diagnosis order and the billing-lock signature: the **github** skill's
`references/ci-troubleshooting.md` (annotations-first, then step list, raw logs last).
Summary rule: **plan/setup job fails in seconds + everything else `skipped` = inputs or
OWNER-account Actions state, not the app.** Billing lock is fixed at
github.com/settings/billing on the repo's owner; the rerun command is unchanged. The lock
shows as the job annotation *"The job was not started because your account is locked due to
a billing issue"* — read it with `gh run view <id> --job <id>` (annotations render there,
`--log-failed` may 404 on a fresh job). It's an ACCOUNT gate, so once billing is cleared the
exact same rerun command works unchanged.

## Windows/git-bash pitfalls

- `$TMPDIR` is `/tmp`, which MSYS maps but NATIVE binaries (curl, gh) resolve to a Windows
  path — `curl -o "$TMPDIR/x"` then `cat "$TMPDIR/x"` silently misses. Use an explicit
  `C:/Users/...`-style scratch path for files a native tool writes.
- Native `gh`/`git` invoked from bash: pass `C:/...`-style paths, not `/c/...` (MSYS
  conversion is disabled for native tools here).
