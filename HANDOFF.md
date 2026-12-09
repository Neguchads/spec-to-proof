# Handoff — v2 candidate

## Scope and baseline

Base: development at 5557b5263413c9829b149b3d00d4da6eaf5aeaf1. This change extends the existing skill; it does not replace quick audit, verification records, security boundaries, retry limits, or local evidence policy. No product repositories, main branch, releases, rulesets, or automation settings are in scope.

## Decisions

- The core remains host-independent and installable as SKILL.md plus references.
- Lite/Standard/Strict are risk-based; mandatory project gates cannot be downgraded.
- Persistent error memory is curated, separate from per-task failure records.
- Artifact review and technical review are distinct; unavailable mandatory review blocks completion.
- The optional validator checks declared consistency, not evidence authenticity.
- The user-provided ideas were independently formulated as protocol text; no external Min Kim source was identified or copied. Preserve existing Abyssal Garden credit.

## Verification and next action

Candidate source and unit test cases are authored; actual test execution and fresh-host behavioral evaluation must be recorded before promotion. See ROADMAP.md. Review the diff, run documentation checks and Python unit tests, then execute representative clean-session scenarios. Keep the PR draft until the required gates have evidence. Rollback: revert the candidate commit; no migration or external service is required.
