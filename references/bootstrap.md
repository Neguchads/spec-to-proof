# Harness-first bootstrap

Use this workflow for a new repository or a genuinely new subsystem. For existing projects, inventory and reuse the existing governance, state store, tests and commands; do not overwrite AGENTS.md or create a second source of truth. Bootstrap only when writes are authorized.

## Gate 0 — Prepare the harness

1. Agree on one observable product outcome, non-goals, target environment and assurance mode. Identify the actual user entry point.
2. Keep AGENTS.md a concise map (aim for 60–80 lines where practical, not a universal hard limit): real commands, non-obvious architectural boundaries, pointers to relevant permanent lessons. Do not invent commands.
3. Prepare a small dependency-ordered plan (typically 5–10 tasks). Reuse the project's state system. For a standalone starter, state/tasks.json is planning-only and state/progress.txt is a short handoff; actual verified status comes from trusted evidence/journal, not a builder-editable flag.
4. Define the first real smoke oracle before feature work. Protect acceptance tests, fixtures, runner config and transitive inputs using an authorized owner-controlled Git baseline and external enforcement. A local hook is a convenience, not a security boundary; read-only files alone are insufficient if the builder controls the host.
5. Approve the contract and establish trusted pins. Do not fabricate a baseline, reviewer or receipt. A missing required protection is unverified.

## Gate 1 — Smallest observable slice

Implement only the smallest working entry point. Confirm the smoke oracle rejects a controlled incorrect fixture and accepts the correct result. Measure the actual feedback loop; aim for a fast local loop (30 seconds is a suggested target, not a pass criterion unless approved). Keep longer builds, integration tests and benchmarks separate but mandatory where applicable. Record command, exit code, environment and observations. No second feature until prerequisites pass.

| Domain | First real smoke | Additional check |
| --- | --- | --- |
| Web | Launch the real app; assert a visible interactive state using Playwright | Console/network errors and a fixed screenshot |
| API | Real local HTTP endpoint and persisted state if applicable | Invalid request and restart behavior |
| Automation/CLI | Real invocation with a disposable fixture and expected exit/output | Invalid input, idempotence, safe failure |
| Game/recomp | Build, launch and reach a real controllable state | Input, screenshot, frame timing and existing save compatibility |

The Python CLI starter (`examples/greenfield/python-cli/` in the source repository; copy it separately from the installed skill) demonstrates a runnable smoke test using only Python. Copy it only into a new authorized directory. It is illustrative, not a full app, protected runtime sandbox or verified consumer project.

## Gate 2 — Work and review

Select one bounded ready slice; record a short micro-plan with files, acceptance criteria and checks. Run deterministic checks before required independent review. Blind artifact critique receives criteria and sanitized artifacts only; technical review receives the bounded diff separately. Do not send source to the blind critic. Convert confirmed recurring defects into focused regression tests or reviewed prevention lessons; do not bloat AGENTS.md.

## Gate 3 — Recover and hand off

Honor stricter project limits (default candidate policy stops on a repeated failure after a fix or two no-progress attempts; at most three attempts when configured). Stop dependent promotion on regression, missing proof, contradictions or exhausted budget. Preserve failed attempts and working changes, inspect git status and diff, record the last verified commit, and use a clean session or a separate worktree if authorized. Never automatically run git reset --hard, clean, force push or delete user work. Split the task and obtain approval when material acceptance changes. Persist the handoff and roadmap; commit by explicit paths only when authorized.

## Before promotion

Audit each increment against the component gate matrix (`docs/COMPONENT_AUDIT.md` in the source repository). Distinguish implementation, fixture evidence, independent review and deployment. A passing candidate CI does not establish independent acceptance or permit merge/release. The host must provide actual isolation, authenticated receipt issuance, durable state and runtime budget enforcement when required.
