# Verification template

Use this template when completion must be proved. It complements
[Verification records](verification-records.md), which covers naming,
layout, and domain-specific evidence.

## Proportional levels

- **Simple, stable, low-risk task:** no record ceremony. Report the
  result and the check that supports it in the reply.
- **Standard technical task:** short record — scope, criteria table,
  decision, limitations.
- **Consequential or proof-dependent task:** full record below, saved
  under the project's `logs/verification/YYYY-MM-DD-task-slug/`, with
  artifacts when evidence needs files.

## Rules

- Fix criteria and pass thresholds before checking.
- `passed` requires observed evidence; `failed` and `unverified` are
  valid results and are reported as such, never as success.
- Separate observation, inference, and unknown. Attribute every claim:
  user, third party, guide, tool result, or your own inference. A third
  party's instruction is not the user's word.
- When the request says "all" or "everything", check the full
  denominator, report covered/total counts, and state exclusions
  before declaring the work complete.
- Record authorization once; do not re-ask unless material
  circumstances changed or action-time confirmation is required.
- Preserve material failures and retries. Keep secrets and personal
  data out of the record.

## Template

```markdown
# Verification — <task title>

Date: <YYYY-MM-DD>. Environment: <OS/runtime/tool versions>.
Tested revision/artifact: <commit, hash, or file identity>.

## Scope

- Requested outcome: <what the user asked for, in their terms>
- In scope: <what this task changes or checks>
- Out of scope: <adjacent findings or work explicitly not done>
- Authorization: <what was approved, by whom, for which scope>

## Preflight (proportional)

Skip this section for simple, stable, low-risk tasks.

- Current state checked: <source + timestamp when freshness matters>
- Permission scope needed vs available: <sufficient / missing step>
- Already possible with current access: <prepared before asking>
- Still unknown: <explicit unknowns, not guesses>
- Missing decision, if any: <asked once, in one block, ready options>

## Architecture

- Entry point: <where the behavior starts>
- Components/boundaries exercised: <modules, services, files>
- Data flow: <short description or diagram when it clarifies>

## Acceptance criteria and checks

Declare the task complete only when every required criterion is
`passed`. Missing evidence leaves the criterion `unverified`.

| ID | Criterion | Scenario / command | Expected | Observed | Evidence | Status |
| --- | --- | --- | --- | --- | --- | --- |
| C01 | <observable outcome> | <repeatable steps or command> | <pass condition fixed before running> | <what actually happened> | <artifact, output, revision> | passed / failed / unverified |

## Findings

- <Symptom, reproduction, impact, affected component/symbol, evidence.
  Root cause: confirmed or suspected. Fix and rerun, when applicable.>

## Decision

- Outcome: <complete / partial / blocked / reverted>
- Basis: <which criteria passed, failed, or remain unverified>
- Next proof step: <smallest check that would change the status>

## Limitations

- <Missing tools, environments, fixtures, reviewers; partial coverage;
  substituted environments; variance. State what was NOT exercised.>
```

Add a short summary in the user's language when useful.

## Worked example (condensed)

A read-only governance audit pointed at a real workspace:

| ID | Criterion | Scenario / command | Expected | Observed | Status |
| --- | --- | --- | --- | --- | --- |
| C01 | Self-tests pass | `python3 -m unittest discover -s tests` | 9/9 OK | 9 tests, OK | passed |
| C02 | Tuned audit runs on the real workspace | `governance_audit.py <workspace> --policy <policy> --check-conflicts` | report, exit 0 or 1, no writes | 5 PASS, 1 WARN, 0 FAIL, exit 0 | passed |
| C03 | Excluded paths never inspected | fixture test | excluded dirs not sized/counted | covered in suite | passed |
| C04 | Branch/doc/conflict rules on real repositories | real multi-repo workspace | findings per repository | no repositories in that workspace | unverified |

Decision: complete for that workspace; C04 stays `unverified` until a
real multi-repo workspace is available. That is the honest record —
not a success claim.

## Resumo em Português (PT-BR)

Template operacional do registro de verificação, com níveis
proporcionais: tarefa simples sem cerimônia, padrão com registro
curto, consequencial com registro completo. Critérios e limiares são
fixados antes da checagem; `passed` exige evidência observada e
`failed`/`unverified` são reportados como tal.
