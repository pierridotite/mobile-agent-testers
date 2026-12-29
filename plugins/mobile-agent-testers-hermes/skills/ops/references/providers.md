# Provider endpoints for custom-LLM testers

Use when wiring a non-Claude provider into a testers repo (see SKILL.md → "Custom LLM
provider"). `llm_base_url` is the base WITHOUT `/v1` (Claude Code appends `/v1/messages`);
`model` is the provider's real model name. Verify each with the 1x1-PNG image probe before a
batch — an endpoint that drops images is useless for testers.

| Provider | `llm_base_url` | Image input |
|---|---|---|
| **Self-hosted Anthropic-compat** | your gateway's base URL (no `/v1`) | Serves both Anthropic `/v1/messages` and `/v1/chat/completions` under one key; `GET /v1/models` lists the models. Models are few and change; read the list at run time. |
| OpenRouter | `https://openrouter.ai/api` | Pick a model that takes images (Gemini, Qwen, GLM, Kimi, ...) |
| DeepSeek | `https://api.deepseek.com/anthropic` | Model-dependent; some replace images with a text placeholder |
| Moonshot (Kimi) | `https://api.moonshot.ai/anthropic` | Check the model you pick |
| Z.ai (GLM) | `https://api.z.ai/api/anthropic` | Check the model you pick |
| MiniMax | `https://api.minimax.io/anthropic` | Some models only |
| Alibaba Cloud (Qwen) | `https://dashscope-intl.aliyuncs.com/apps/anthropic` | Check the model you pick |

## Self-hosted Anthropic-compat gateways

A self-hosted gateway (the kind Hermes itself can run on) that speaks both Anthropic Messages and
chat-completions under one key:

- Base URL: the no-`/v1` form (Claude Code appends `/v1/messages`); if your config's `model.base_url`
  is the `/v1`-suffixed chat form, strip the suffix for testers.
- `GET /v1/models` returns only the models the key actually exposes — read it, don't hardcode a
  model name.
- A model id that isn't a Claude name is fine for Claude Code: it logs
  `[unrecognized_model] <id>` and proceeds. Not an error.
- `llm_env.sh` routes EVERY agent request (including background "haiku" calls) through the
  base URL and keeps Claude secrets out of the run, so no `ANTHROPIC_API_KEY` secret is needed.
