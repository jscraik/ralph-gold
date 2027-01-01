# Contributing

## Table of Contents

- [Minimum workflow contract](#minimum-workflow-contract)
- [Why this workflow exists](#why-this-workflow-exists)
- [Branching and PR rule](#branching-and-pr-rule)
- [Branch name policy](#branch-name-policy)
- [Required pre-merge gates](#required-pre-merge-gates)
- [Recommended security scanner baseline](#recommended-security-scanner-baseline)
- [Review artifacts requirement](#review-artifacts-requirement)
- [Credential-safe evidence snippets](#credential-safe-evidence-snippets)
- [Branch protection recommendation](#branch-protection-recommendation)

## Minimum workflow contract

- Branch off `main` for every change.
- No direct push to `main`.
- Pull request required for every merge.
- Required checks must pass before merge.
- Record an independent Codex review before merging.
- The coding agent must not approve its own PR; review must be independent.
- Merge only after all gates pass.
- Delete branch/worktree after merge.

## Why this workflow exists

This workflow keeps delivery auditable, reversible, and consistent even for solo development.

## Branching and PR rule

1. Create a dedicated branch/worktree for each task:
   - Agent-created branch: `git switch -c codex/<short-description>`
   - Agent-created worktree: `git worktree add ../tmp-worktree -b codex/<short-description>`
   - Human-authored optional prefixes: `feat/`, `fix/`, `docs/`, `refactor/`, `chore/`, `test/`
2. Keep commits small and focused.
3. Open a PR to merge into `main`.
4. Do not merge until checks, reviews, and checklist items are complete.
5. After merge, delete the remote branch and remove local worktree/branch.

## Branch name policy

- Use lower-case, kebab-case slugs.
- Agent-created branches must use `codex/<short-description>`.
- Human-authored branches may use: `feat/`, `fix/`, `docs/`, `refactor/`, `chore/`, `test/`.
- Avoid `main`-like names and do not include secrets or issue-pii.

## Required pre-merge gates

- uv run ruff check .
- uv run python -m ralph_gold.cli --help
- uv run pytest -q
- uv sync
- make check
- security-scan (CI required check)
- test -f memory.json && jq -e '.meta.version == "1.0" and (.preamble.bootstrap | type == "boolean") and (.preamble.search | type == "boolean") and (.entries | type == "array")' memory.json >/dev/null

## Pre-commit hooks

This repository uses `prek` for installed git hooks and repo wrapper targets for governance checks:

| Hook | Purpose |
| --- | --- |
| `pre-commit` | Runs `make hooks-pre-commit` |
| `commit-msg` | Validate with `make hooks-commit-msg HOOK_COMMIT_MSG="feat: example"` |
| `pre-push` | Runs `make hooks-pre-push` |

### Setup

**Automated setup (recommended):**

After running `harness init`, run the setup script to install `prek` hooks:

```bash
node scripts/setup-git-hooks.js
```

This script:
1. Verifies `prek.toml` exists
2. Runs `prek install`
3. Uses the canonical make wrappers for local hook execution

**Manual setup:**

Install hooks directly:

```bash
prek install
```

The installed git hooks run the repo wrapper targets for `pre-commit` and `pre-push`. The commit-message policy remains available through the explicit wrapper target:

```bash
make hooks-pre-commit
make hooks-commit-msg HOOK_COMMIT_MSG="feat: example"
make hooks-pre-push
```

### Commit message format

All commits must follow conventional commit format:

```
type(scope)!: description

Detailed body (optional).

Co-Authored-By: Name <email>
```

Types: `feat`, `fix`, `chore`, `docs`, `refactor`, `test`, `style`, `perf`, `ci`, `build`, `revert`

## Recommended security scanner baseline

For repositories that use Harness, recommend installing these scanners as project prerequisites:

- Gitleaks
- Trivy
- Semgrep

Recommended policy:

- Secret scanning is required in both local development and CI pipelines.
- Keep scanner binaries available in local development environments and CI runners.
- Run scanner checks in CI on pull requests and pushes to protected branches.
- Treat scanner findings as merge blockers unless explicitly waived with rationale.

## Review artifacts requirement

Each PR must include:

- Codex review artifact (URL, report, or comment reference).
- Confirmation that reviewer agent is independent from coding agent.

If required review evidence is missing, block merge until it is added or explicitly waived by repository policy.

## Credential-safe evidence snippets

- Never use command substitution in commit messages, PR bodies, or evidence notes for secrets.
- Do **not** use `$(gh auth token)` (or similar) inside `git commit -m ...` / `gh pr create --body ...`.
- Use placeholders in text output:
  - ✅ `$GITHUB_TOKEN`
  - ✅ `${GITHUB_TOKEN}`
  - ❌ expanded token values
- If a token value is ever exposed in commit/PR text, treat it as compromised: rotate/revoke, rewrite history where applicable, and document remediation in the issue/PR.

## Branch protection recommendation

Configure GitHub branch protection (or rulesets) on `main`:

- Bootstrap baseline via harness:
  - `harness branch-protect --owner <owner> --repo <repo>`
- Token resolution for `branch-protect`:
  - `--token <PAT>` or env `GITHUB_TOKEN` / `GITHUB_PERSONAL_ACCESS_TOKEN`
- Require pull request before merge.
- Require at least one approval.
- Require status checks: `pr-template`, `lint`, `typecheck`, `test`, `audit`, `check`, `security-scan`, `memory`.
- Block direct pushes to `main`.

## Review guidance

When changing policy, check the harness contract, contributor guide, agent instructions, agent governance docs and PR template for consistency. Include tests and validation evidence for policy, workflow and gate changes. Treat any reduction in required checks or reviews as high risk.

Use a `.js` extension for local imports in TypeScript source.
