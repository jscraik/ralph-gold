---
last_validated: 2026-04-11
---

# Validation and governance

## Table of Contents
- [Working with project instructions](#working-with-project-instructions)
- [ExecPlans](#execplans)
- [Security and configuration](#security-and-configuration)
- [AI assistance governance (Model A)](#ai-assistance-governance-model-a)
- [Scaffold checks](#scaffold-checks)
- [Hook governance scope policy](#hook-governance-scope-policy)

## Working with project instructions
- Project scope: discover instruction files from repo root to working directory.
- Per-directory order: `AGENTS.override.md`, `AGENTS.md`, then fallback names in `project_doc_fallback_filenames`.
- Use `CODEX_HOME` to switch profiles when needed.

## ExecPlans
- For complex features or major refactors, follow:
  - `.agent/PLANS.md` (if present)

## Security and configuration
- Treat `.ralph/*` logs as sensitive.
- Do not store secrets in prompts or logs.
- Prefer least-privilege environments for long-running loops.

## AI assistance governance (Model A)
When a PR uses AI assistance:
1. Save artifacts:
   - Prompt: `ai/prompts/YYYY-MM-DD-<slug>.yaml`
   - Session: `ai/sessions/YYYY-MM-DD-<slug>.json`
2. Commit both files.
3. Reference exact artifact paths in the PR body.
4. Do not paste prompt/log excerpts into PR descriptions.
5. Abort if artifacts cannot be created and committed.

Templates:
- `ai/prompts/.template.yaml`
- `ai/sessions/.template.json`

PR template:
- `.github/PULL_REQUEST_TEMPLATE.md`

## Scaffold checks
- Plan graph lint:
  - `uv run python scripts/check_plan.py .agent/PLANS.md`
- Local verification needs no workspace verifier. Only for `--workspace-governance`, set `CODEX_VERIFY_WORK_PATH` to the absolute path of your trusted workspace verifier.
  - `bash scripts/verify-work.sh --fast`
  - `bash scripts/verify-work.sh --fast --workspace-governance` (explicit cross-repo opt-in)

## Hook governance scope policy
- Scope defaults reference:
  - `docs/agents/hook-governance-scope-defaults.md`
