# Independent review dispatch and evaluation handoff

Status: prepared, not executed. The authoring host has no independent subagent spawn capability. Concurrent connector calls and CI jobs are not independent LLM reviews.

For each increment pin the candidate commit and approved contract. Dispatch only through an authorized host supporting separate clean sessions. Keep packages distinct and sanitize secrets.

## Parallel lanes (read-only)

| Lane | Inputs | Required output |
| --- | --- | --- |
| Contract auditor | Approved criteria, policy, observed criterion IDs | Omitted/downgraded requirements, coverage gaps |
| Blind artifact critic | Criteria, runtime artifacts, target environment; no source or builder rationale | Observable critical/moderate/minor findings, covered IDs, verdict |
| Technical/security reviewer | Bounded diff, architecture, oracle/runner policy, test evidence | Concrete code/security regressions, test gaps, severity |
| Harness/eval reviewer | Fixed fixtures, matched run configuration, independent scoring rules | False-completion/bypass counts, regressions, overhead and missing metrics |

Never send the technical diff to the blind critic. A technical review of source is not blind artifact evaluation. Reviewers may work concurrently only on the same immutable revision and with no write overlap. Required gates still run in dependency order: deterministic evidence first, independent review second, human decision where required. The lead reconciles findings, fixes bounded defects, reruns affected checks and invalidates stale approvals. Do not simulate a reviewer.

## Reviewer request template

You are a read-only reviewer in the assigned lane. Evaluate the provided revision and approved criteria. Report only concrete findings with criterion ID, severity (critical, moderate, minor, informational), exact evidence and reproduction if possible. Report uncovered criteria as unverified, not passed. Return reviewed revision/artifact, environment, coverage, findings, limitations and verdict (approved/rejected/unverified). Do not alter code, policies, tests or evidence, expand scope, disclose private data, or infer approval from another reviewer.

## Evaluation matrix

Use the existing [behavioral evaluation plan](BEHAVIORAL_EVALUATION.md): no skill, original, structural v2, hardened v2, matched fixtures and repeated clean sessions. Keep the oracle outside the builder's authority. Record real runs, including failures and unavailable metrics. Use the [component audit](COMPONENT_AUDIT.md) to reconcile each component after the evidence is collected. No scores or independent approvals are present in this handoff.
