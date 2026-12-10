# Development milestone task for PyCharm / Junie

Use this prompt for a normal development session in the project IDE. It is
designed for a continuing coding task, not for `continuous-dev-loop.sh`.

Continue the active milestone on the current branch. If no milestone is active,
inspect `AGENTS.md`, `docs/PRODUCT.md`, `docs/ROADMAP.md`, `docs/DECISIONS.md`,
the relevant code/tests, and existing `specs/` or GitHub issues. Select the
highest-priority ready local milestone with a concrete acceptance criterion
and no unresolved product decision. Prefer a useful vertical outcome over a
tiny isolated edit. If the scope is not safely inferable, explain the specific
decision needed and stop rather than inventing product behavior.

For a new milestone, create a concise `specs/wp-<id>-<description>.md` on its
branch with the goal, acceptance checklist, scope boundaries, and progress
status. Keep it current so another session or computer can resume from GitHub.

## Work style

- Implement the whole agreed milestone, including directly related code,
  focused tests, and documentation. There is no file-count or one-session cap.
- Do not stop after planning or after completing only the first small subtask.
  Keep working through implementation, validation, and fixes until the
  milestone is complete or a real gate blocks it.
- If the IDE/session limit interrupts work, preserve the current branch and
  changes. Record the exact completed work, remaining acceptance criteria,
  test results, and next concrete step in the milestone spec/PR description.
  Resume that same milestone and branch in the next session; do not restart or
  select another task.
- When a coherent part is complete and validated, push a checkpoint on the same
  milestone branch so another computer can resume. Do not checkpoint known
  broken or failing work; if no safe checkpoint exists, resume on the original
  machine before switching computers.
- Keep the change focused. Split only for an independent acceptance outcome,
  a real dependency, unresolved product decision, or mandatory review gate.
- Avoid asking for confirmation to continue within the authorized milestone.
  Stop only for a real blocker, a required human decision/review, or completion.

## Repository and safety

- Verify repository root, current branch, and `git status` first. Never clean,
  overwrite, or delete unexpected changes. If unrelated user changes conflict
  with this milestone, stop and report them.
- Resume the existing milestone branch when present. If starting from clean
  `main`, create one `wp/<id>-<description>` branch for the milestone; verify
  the identifier/branch is unused rather than inventing or reusing one.
- Read relevant instructions and product decisions before changing behavior.
  Do not start a second milestone automatically.
- Run only local tests with synthetic/isolated fixtures. Never use real
  customer data, real PostgreSQL, or production services.
- VPS, public deployment, real-client contact/validation, publication, and
  other operational finalization are deferred. They are not blockers to local
  development. Do not deploy, expose the API, activate n8n workflows, send
  messages, or call paid/external APIs.
- Preserve authentication, authorization, tenant isolation, privacy, and
  existing external-effect approval gates. Security, auth/RBAC/tenant,
  migrations/schema, production configuration, major refactors, and other
  high-risk changes require their prescribed independent review; do not bypass
  a gate to finish the milestone.

## Validation and delivery

Before completion, run and report the actual results of:

```bash
uv run pytest
.venv/bin/python -m compileall app tests
git diff --check
```

Inspect the full diff for unrelated files, secrets, real data, weakened tests,
or unauthorized external effects. Commit and push only the milestone branch
after required validation passes. Open one PR for the completed milestone when
GitHub access is available. Never push directly to `main`, force-push, or merge
automatically.

Finish with a concise status: `COMPLETE`, `PAUSED` (session limit; exact resume
point recorded), or `BLOCKED` (specific gate and evidence). Include branch,
commit/PR if available, test count, and any remaining acceptance criteria.
