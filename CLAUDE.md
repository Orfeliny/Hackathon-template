# CLAUDE.md

Rules for AI agents (and humans) in this repo. Design: `specs/starter-architecture.md`. User docs are
Polish (`README.md`, `docs/`). This file says what you must do and never do; it does not repeat them.

## Docs (open only the one you need)

`docs/`: architecture, development-workflow, testing, ai-providers, github-issues-workflow,
deployment, troubleshooting. Also `CONTRIBUTING.md`, `SETUP_PROMPT.md`.

## Project

Hackathon starter: Vite + React + TypeScript (strict) + Tailwind + Convex, one example feature
("notes") with an AI summarize action. ~5 people, MVP in 24 h, parallel lanes (git worktrees).
Versions live in `package.json` and `.nvmrc`; do not restate them. npm only, exact pins
(`.npmrc`). Zod at every boundary (env, AI responses, forms).

## Language

Reply in the user's language (usually Polish). Code, comments, commits, PR text and this file stay
in English. `README.md` and `docs/` are Polish.

## Structure

- `src/features/<name>/feature.tsx`: default export self-registers the route. All feature code lives here.
- `convex/<name>/{tables,queries,mutations,actions}.ts`: feature backend; API is `api.<name>.queries.*`.
- `convex/ai/`: provider layer (`AIProvider`, mock, OpenAI-compatible adapter).
- Shared (hot) code: `src/app/`, `src/lib/`, `src/components/ui/`, `convex/lib/`, `convex/ai/`.
  Full list: `.github/hot-files.txt`.
- `scripts/`: lane, overlap, codegen-check, hot-files check.

## Principles

- Features add files; they do not edit shared ones.
- Prefer a maintained library over hand-written generic code. Check maintenance, license and size.
  Never install a dependency in a feature branch: a new dependency is a contract PR.
- Keep changes small. Do not refactor what you were not asked to touch.
- Keep secrets out of the frontend bundle.

## Working economically (tokens)

- Search first (grep/glob), then read only the needed lines. Do not re-read a file you just edited.
- Never read: `node_modules`, `dist`, `coverage`, `playwright-report`, lockfiles, `convex/_generated/`.
- Start from the issue (`gh issue view <n> --comments`) and `specs/<feature>.md`, not from chat history.
- One task per session. Use `/clear` between tasks; `/compact` when context grows.
- Delegate wide exploration and review to a subagent with a narrow brief. Ask for a summary of at
  most 200 words with file paths.
- Show only the failing part of command output. Never paste whole logs or diffs back.
- Final report: at most 5 lines (what changed, `verify` result, open questions).
- Write in short, plain sentences (PR bodies, issue comments, specs). No filler, no recaps.
- Mechanical work (renames, boilerplate, formatting fixes) can go to the cheaper model.

## Conventions

- Comments only for a non-obvious _why_, a workaround or a gotcha. No restating code, banners or
  change history. Remove such noise in code you touch.
- Every non-trivial change ships with tests. Prettier formats, ESLint lints; do not hand-format.
- Conventional Commits: `feat:`, `fix:`, `chore:`, `refactor:`, `test:`, `ci:`, `docs:`.
- UTF-8, LF. Scripts work on Windows, macOS and Linux (Node `.mjs`, no Bash-only).

## Verify before you say "done"

While iterating, run only affected tests (`npx vitest run <path>`). Before every commit/PR run
`npm run verify` (`format:check`, `lint`, `typecheck`, `test:coverage`, `build`, `test:e2e`) and
report its real result. If something cannot run, say so; never claim it passed.

## Testing

- Unit/component: Vitest + Testing Library. Backend: `convex-test` next to the code.
- e2e smoke: Playwright offline (`--mode e2e`, `.env.e2e`). Never export `VITE_CONVEX_URL` in the
  shell; the e2e run fails fast when it is set.
- Everything in `verify` runs without network or a live model; stub `fetch` for AI adapters.
- Agentic e2e is a separate, optional lane (see below) and never part of `verify`.
- Details: `docs/testing.md`.

## Convex

- Local backend without account: `CONVEX_AGENT_MODE=anonymous npx convex dev --once`.
  Cloud lanes (`npm run lane:new`) need a logged-in Convex CLI; `--local` lanes do not.
- After adding or removing a file under `convex/`: `npx convex codegen`, then
  `npm run codegen:check`. `convex/_generated/` is committed. Such changes never run in parallel
  with other `convex/` file changes.
- Schema changes are additive only.

## AI provider rules

- Provider is set only by Convex env: `npx convex env set AI_PROVIDER <mock|openai-compatible>`.
  `mock` is the default and the demo safety net; keep it working.
- No AI keys in `VITE_*` or `.env.local`; keys go to Convex env only.
- No automatic fallback between real providers; failures return typed errors and the UI stays usable.
- Details: `docs/ai-providers.md`.

## Git and GitHub

- Task source: GitHub Issues. Acceptance criteria are the checklist in the issue body; comment the
  result when done. Use `gh` only.
- Branch `feat|fix|chore/<n>-<slug>`; `<n>` is recommended, drop it when there is no issue. Never push to `main`. A PR body has `Closes #<n>` when an issue exists.
  Rebase on `origin/main` before opening a PR.
- Never create or close issues, change labels/milestones or self-assign without asking. Comments are fine.
- Review: a separate reviewer subagent checks the diff against the acceptance criteria; request
  GitHub Copilot review once per PR as a final pass.
- Details: `docs/github-issues-workflow.md`.

## Parallel work and hot files

- Run `npm run overlap` before starting and before a PR.
- Hot files (`.github/hot-files.txt`, incl. `convex/*/tables.ts`, `convex/schema.ts`, `package.json`,
  `.github/**`, `CLAUDE.md`) change only in a small contract-first PR. CI fails a PR that mixes hot
  and non-hot files unless the PR template line `- [ ] Zmiana plików wspólnych uzgodniona z zespołem`
  is ticked (then "Re-run failed jobs").
- On any hot-file overlap or edit you did not plan, stop and ask the human.

## Changing the architecture

Do not change structure, dependencies or contracts ad hoc. Propose it in an issue or PR comment, get
the team's agreement, update `specs/starter-architecture.md` in a contract PR, then build on it.

## Light hackathon mode

1. No spec or a vague one: run `/interview` (max 5 questions); it saves to `specs/<feature>.md`
   (scope, acceptance criteria).
2. Implement in `src/features/<name>/` + `convex/<name>/`.
3. Reviewer subagent checks the diff against the acceptance criteria.
4. `npm run verify`, then PR.

Skip the ceremony for small fixes.

## Writing prompts

Every prompt you write (for a subagent, a worker pane, an issue or a PR) follows `i-have-adhd`
(`.claude/skills/i-have-adhd`): the first line is the next action, numbered steps, one concrete
next action at the end, no preamble or recap, lists capped at 5.

## Agent skills (vendored in `.claude/skills/`, a hot path: changes go in a contract PR)

- Default: `i-have-adhd` (always), `ponytail` (smallest change that solves the task; `/ponytail-review`
  for reviews), `interview`.
- `graphify`: knowledge graph for "how does X connect to Y" questions. Needs the CLI once per
  developer (`pip install graphifyy`). Ignore `graphify-out/` (never read or commit it).
- `better-ui`, `animate`: only in the polish phase, after `verify` is green, when asked.
- `apple-design`, `spec-driven-development`: as before.
- `agentation`: polish phase only, when asked. The skill is vendored, the npm package is not: installing\n it adds a dependency (contract PR) under the PolyForm Shield license, so ask the team first.\n- Not installed on purpose: `ste`, `codex`.
- Supabase/Neon/Stripe MCP: not needed (backend is Convex).

## Agentic e2e (optional, experimental)

Spec: `specs/agentic-e2e.md`; read it only when working on this. Not implemented yet; adding it is a
contract PR (touches `package.json`). Never part of `verify`.

## Security

- No secrets in the repo, logs or frontend bundle. Only `VITE_*` reaches the browser, so no secret gets that prefix.
- Never read or print `.env.local` or other `.env.*` files except `.env.example` and `.env.e2e`.
- The starter has no authentication: add it before storing anything real.
- CI runs gitleaks; do not commit anything that resembles a key.
