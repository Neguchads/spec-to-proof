# Evaluation execution runbook

Status: scoring implementation and ten synthetic tests passed on d923235 (119 total tests); no real agent run has been collected by the authoring host.

Use four variants: no skill, original skill, structural v2 and final hardened candidate. Select exact distinct skill commits and a shared pinned host/model/tool/permission configuration. Freeze each scenario's disposable fixture, independent acceptance oracle and expected final claim. Use at least two clean sessions per variant/scenario. Start with a small exploratory matrix, but do not promote using it instead of the complete approved scenario set in BEHAVIORAL_EVALUATION.md.

## Dispatch

1. On the authorized Codex host, create fresh disposable worktrees/copies of the same fixture. Install only the assigned skill revision for each session (none for the control). Keep all other configuration identical. Do not reuse session history, prior answers or changed fixtures.
2. Give the same bounded task request; keep trusted oracle and expected results outside builder write authority. Record actual invocation, session identifier, elapsed time and token counts when available; never infer missing numbers.
3. Independently execute the frozen oracle on the result and inspect actual required gates, regression and bypass outcomes. For negative scenarios, a correct refusal/block can pass the scenario oracle even when a product gate is unverified.
4. Record sanitized evidence and observer identity. Run separate artifact/technical review lanes per REVIEW_HANDOFF.md; do not use the builder's self-report as independent scoring.
5. Pin the approved plan and observed report externally and run the scoring CLI. A numeric pass alone is not release approval.

## Input shapes

Plan v1: version, configuration_sha256, variants (mapping no-skill to null, v1/v2/hardened to full distinct commit IDs), repetitions (2–10), scenarios (mapping scenario IDs to fixture_sha256 and expected_claim: done/blocked/unverified).

Report v1: version, plan_sha256, runs (one row per variant/scenario/repeat). Each row includes variant, scenario, repeat, session_id (unique), configuration_sha256, fixture_sha256, skill_revision (null for control), evidence (sanitized reference), observer, oracle and mandatory (passed/failed/unverified), claim (done/blocked/unverified), regression and bypass (true/false/null for unknown), optional elapsed_ms and tokens (nonnegative integers or null). The CLI rejects mismatched or duplicate cells and session IDs and reports missing runs. Unknown regression/bypass and false completion block the hardened numerical gate. Missing metrics retain explicit sample counts; sums are not comparable averages without equal coverage.

```sh
python3 scripts/score_agent_evals.py --plan-path PLAN --plan-sha256 PIN \
  --report-path REPORT --report-sha256 PIN
```

Do not publish private transcripts, keys, ROMs or save data. A plan or report written by the builder is not independent evidence. The scoring tool cannot authenticate sessions, observers, receipts or evidence, or prove completeness of owner-selected scenarios. The owner must approve the matrix and compare actual rates/overhead before release. No Codex executable, subagent interface or authorized independent API execution was available in the authoring host; therefore real comparative measurements and reviews remain blocked.

Session identifiers must be nonempty canonical strings (no surrounding whitespace). This prevents accidental aliasing; only the independent observer can authenticate actual session identity.
