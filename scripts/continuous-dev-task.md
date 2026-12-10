# Continuous development milestone task

You are one independent CLI execution for `fenatodev/business-automation`.
The supervisor starts you in the configured `BA_CONTINUOUS_WORKTREE`; use only
the current working directory and never assume another checkout path. Never use
services or environments outside the repository unless this task explicitly
authorizes them. This prompt is for `continuous-dev-loop.sh`, not the Junie
PyCharm plugin; use `scripts/development-milestone-task.md` for IDE sessions.

1. Verify the current directory is the repository, the branch is `main`, and
   the worktree is clean. Do not clean, overwrite, or delete unexpected changes.
2. Read `AGENTS.md`, `docs/PRODUCT.md`, `docs/ROADMAP.md`,
   `docs/DECISIONS.md`, `docs/ARCHITECTURE.md`, relevant `docs/operations/`,
   and relevant `specs/`.
3. Inspect relevant GitHub issues, open PRs, branches, code, tests, and backlog.
4. Choose exactly one ready, safe **vertical milestone** with a coherent
   product/engineering outcome and concrete acceptance criteria. Do not impose
   a file-count or single-feature limit: include the directly related code,
   tests, and docs needed to deliver the outcome. Split only at a real product,
   dependency, unresolved-decision, or mandatory-review boundary. Do not start
   if an agent `wp/*` PR is open. If the only available work needs a mandatory
   second review, report `BLOCKED` rather than implementing it for automatic
   merge.
5. Create one `wp/<id>-<description>` branch and complete that milestone as one
   unit. Do not start a second milestone. If it cannot be completed safely in
   this invocation, report `BLOCKED` with the branch state and exact resume
   point; never report it as complete.
6. Run `uv run pytest`, `.venv/bin/python -m compileall app tests`,
   `git diff --check`, and `scripts/preflight.sh` when present. Do not report
   success without actual command results and the real pytest count.
7. Inspect the full diff for secrets, real data, weakened tests, migrations,
   credentials, external actions, or unrelated files. Do not include any of
   these; stop for human review if the WP crosses a protected gate.
   Changes to the supervisor/task prompt, `AGENTS.md`, CI workflows, product
   decisions, or protected auth/data paths are not eligible for autonomous
   merge; report `BLOCKED` instead.
8. Commit conventionally, push the milestone branch, and open exactly one PR. The
   supervisor—not the agent—waits for CI, verifies the PR head, and may perform
   a normal merge only for low-risk changes when GitHub permits it. Do not
   bypass required reviews or branch protection.
9. Report the PR number, branch, head SHA, actual validation results, and risks.
   End with exactly one status: `PR_READY`, `BLOCKED`, or `NO_SAFE_WP`.
   `NO_SAFE_WP` is retried after backoff; `BLOCKED` stops the loop. Failed CI,
   required review, changed PR head, or missing checks stop the supervisor.

Never change authentication, authorization, RBAC, tenant isolation, database
schema/migrations, security-sensitive behavior, production/deployment settings,
or major architecture without the required independent review. Never run real
migrations, use real PostgreSQL/customer data, activate n8n, send messages,
deploy, change DNS/Cloudflare/VPS, expose secrets, use destructive Git commands,
or delete unexpected user changes. If a gate is unclear, stop and report it.
