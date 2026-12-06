# Agentic e2e and decision model (optional, experimental)

Goal: cheap UI checks without writing and maintaining many Playwright tests or paying tokens on every run.
Status: not in the repo yet. Adding it is a contract PR (touches `package.json`); never in a feature branch.
Sources: github.com/tester-army/e2e, e2e.com/docs/decision-models, huggingface.co/Remek/basal-2.0-4.5B.

## Components

- `e2e` by TesterArmy (Apache-2.0). Plain-English `agent.act` steps, exact assertions in the same
  test. Replay cache: an agent step is replayed without model calls, but a step is cached only when a
  later assertion verifies it. So every agent step needs an assertion after it.
- `basal-2.0` (`Remek/basal-2.0-4.5B`, Apache-2.0). It picks only among the options we give it
  (yes/no, choice, score, multi, act, tool) and returns probabilities per option. It is not for
  writing text or chatting, and facts must be in the state we pass. Read exact response fields from
  the model card before coding against them.
- Run basal locally with `basal-serve --model Remek/basal-2.0-4.5B --mode fast --template-prefix off`.
  `--template-prefix off` is required. Needs an NVIDIA GPU and a driver for CUDA 12.8 or newer
  (the cu130 build is for DGX Spark and B300). GGUF builds exist for Ollama and llama.cpp.

## Rules

- `verify` stays offline Playwright smoke. Agentic tests run via a separate script
  (`test:agent`, to be added) and are not required in CI. The GPU model is local-only.
- Use basal only for fuzzy UI-state assertions ("is the user logged in?", "is an error shown?").
  Exact values (amounts, counts, ids) use `expect()`.
- Give basal a trimmed accessibility snapshot, at most ~8k characters. Never the full HTML
  (the model card reports lower accuracy on long states).
- Confidence below the threshold (start at 0.8, tune on 20-50 real examples) is reported as
  "uncertain" for human review. Never silently pass or fail.
- Validate basal responses with Zod. The URL comes from a non-`VITE_` env var (`BASAL_URL`,
  default `http://127.0.0.1:8000`). If the server is unreachable, skip those assertions and say so;
  never fake a pass.
- Agentic tests hit only local servers and the mock AI provider.

## Integration: what is known and what is not

Known (e2e.com/docs/decision-models): a custom decision model is set in `e2e.config.ts` as
`agents.default.executor = decisionExecutor({ model, textModel })`. The `model` must be an AI SDK
decision model that answers `choice` questions with probabilities (for vision also `score`
questions and image input). A plain string or a standard language model fails config validation.
`ai` 7.0.134 or later is required.

Not known:

- basal is not listed as a supported decision model, and the docs do not mention local models.
  Whether basal can be wrapped as an AI SDK decision model is untested.
- `textModel` still produces free text, so a normal language model is needed next to basal.

First task: try the `decisionExecutor` route with a thin basal adapter. If it does not work in
about an hour, call basal from a helper (`basalAssert(page, question, threshold)`) in the test code
instead, next to the framework.

## Running basal

Facts from the model card (Remek/basal-2.0-4.5B, Apache-2.0, 4.5B params, Polish and English):
the server exposes `POST /v1/systemone` with `{"state": "...", "questions": {"<id>": {"type": "choice"|"noul"|"act"|..., "instructions": "...", "criteria": {...}}}}`.
A `choice` answer has `choice`, `probabilities` (per option) and `confidence`; a `noul` (yes/no) answer is the probability of yes.
Smaller `basal-2.0-mini` (1.5B) and `-FP8`, `-GGUF`, `-MLX-8bit` builds exist.

Local (NVIDIA GPU, CUDA 12.8+):

```bash
uv venv --python 3.12 ~/basal-env && source ~/basal-env/bin/activate
uv pip install torch==2.11.0 --index-url https://download.pytorch.org/whl/cu128
uv pip install "basal[fp8] @ https://github.com/rkinas/basal/archive/refs/tags/v2.8.1.tar.gz"
basal-serve --model Remek/basal-2.0-4.5B --mode fast --template-prefix off --port 8000
```

No GPU: use a GGUF build via Ollama or llama.cpp. Whether the `/v1/systemone` contract survives
that route is untested.

Modal (pay-per-use GPU, nothing to install on the laptop): `modal serve scripts/agentic/basal_modal.py`,
then set `BASAL_URL` to the printed URL. The script is an untested draft. Check before relying on it:
the `@app.server` options against the current Modal docs, the 4.5B model on an L4 (24 GB), and
that the endpoint needs auth (never make it public; the proxy-auth header handling is not wired into `basalAssert` yet).
The model card names engine v2.5.0 in one place and v2.8.1 in the install URL; this spec pins v2.8.1.
