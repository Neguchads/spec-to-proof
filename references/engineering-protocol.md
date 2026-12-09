# Engineering protocol

Use this reference for Standard and Strict changes; Lite can use an inline brief.

## Contract

Before implementation, identify the normal entry point, outcome, scope/non-goals, ordered priorities, hard constraints, target environment, baseline, required and optional acceptance criteria with stable IDs, scenarios and evidence, required reviewers, and a bounded retry policy. Reuse project specifications; avoid duplicating them. Resolve consequential unknowns before dependent work. Do not invent quantitative thresholds. Changes to acceptance require an explicit rationale and owner authorization when material; record old and new criteria.

## Assurance modes

| Mode | Typical use | Minimum gate |
| --- | --- | --- |
| Lite | Small reversible fix | Focused behavior check, relevant regressions, evidence |
| Standard | Feature or cross-module change | Contract, incremental checks, risk-based review, evidence |
| Strict | Release, security, migration, save compatibility | Standard plus independent artifact and technical review, project-required human approval |

Escalate for impact, uncertainty or project policy. A mode is not permission to publish, merge or change security settings. Planning and audits do not authorize implementation.

## Incremental loop

1. Load project rules and relevant confirmed error lessons.
2. Select the smallest complete slice and its prerequisite criteria; record baseline/reproduction where feasible.
3. Implement, build the current source, execute the normal runtime path and targeted regressions.
4. Record actual observations, evidence and blockers. Review the same artifact according to risk and the contract.
5. If required criteria fail or are unverified, do not advance dependent work. Fix only within scope, preserve failed attempts and invalidate stale checks. If the same criterion fails again after a fix or two attempts leave it unimproved, stop and reassess; do not retry blindly.
6. When the slice passes, update the task record and proceed to the next eligible slice. Re-run affected checks against the final artifact before closing.
7. Promote confirmed reusable lessons into the project memory only with authorization to write; publish sanitized records only if authorized.

States: planned, implementing, verifying, reviewing, blocked, verified. A structural validator pass is not a verified state by itself.

## Protected verification

For high-risk work, use the [trusted verification boundary](trusted-verification.md) when supported and required by policy. The authorized owner freezes the contract and oracle scopes before implementation. Obtain independent execution receipts from a trusted issuer, validate the candidate and evidence, and do not accept builder-issued pins as trusted. Missing mandatory infrastructure remains unverified. A legitimate oracle change requires separate approval and reruns.

For multi-session work, reuse the consumer state store or the optional [task replay adapter](task-state.md). Preserve task dependencies, candidate identity, attempts, elapsed budget and failure history. The trusted host owns receipt validation, process limits and durable journal updates; do not claim the replay CLI alone enforces host isolation.

## Completion

All required criteria and reviews must pass on the same artifact identity. Open critical/moderate findings block completion; minor findings need a disposition. Explicitly disclose missing capabilities, substituted environments, residual risks and deviations. Preserve local evidence by default and follow project branch/PR/release policy.

## Context discipline

Load only the applicable reference for the current workflow; do not concatenate all references into the prompt. Prefer the existing AGENTS.md map, approved contract, relevant error entries and latest handoff/journal over repeating repository information. Ask about material choices only, preserve scope and use specialist skills only when their stage adds value. After a lengthy or interrupted increment, reconcile the candidate revision and trusted state before resuming. Do not infer that a shorter skill improves agent quality until matched fresh-host evaluation measures it.
