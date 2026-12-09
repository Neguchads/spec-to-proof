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

Candidate structural checks passed at the implementation revision below; fresh-host behavioral evaluation and independent review remain pending. See ROADMAP.md and [behavioral evaluation plan](docs/BEHAVIORAL_EVALUATION.md). Keep PR #8 draft until the required gates have evidence. Rollback: revert the candidate commit; no migration or external service is required.

## Verification record — 2026-12-09

Tested implementation revision: `254d7f12759e9e608027c322aacfa61a35e95f70`. Scope: validator and its synthetic tests, not agent behavior or authenticity of product evidence.

| Check | Observed | Status |
| --- | --- | --- |
| Local clone | DNS could not resolve github.com; alternative source reconstruction from connector reads | Limited |
| Exact file identity | Git blob hashes matched: validator e5910083d586bbd696377e52161a1d56c84e0816; tests 1051d84240d5a9a20787338cca184167406905b1 | Passed |
| Python 3.13.5: `python3 -m unittest discover -s tests -v` | Ran 15 tests in 0.003s; OK | Passed |
| [Documentation integrity](https://github.com/Neguchads/spec-to-proof/actions/runs/48374289499) | Required files, merge markers, unit tests; job log: Ran 15 tests in 0.002s; OK | Passed |
| [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48374289525) | Workflow conclusion success | Passed |
| [Advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48374290599) | Workflow conclusion success (docs profile; no product performance claim) | Passed |
| Fresh-host A/B and independent reviews | No execution or independent approval established | Unverified |

The documentation-only evidence commit does not alter the validator or test files. CI on the new head is a separate check. No product runtime, release, or host behavioral approval is implied.

## Hardened increment — 2026-12-09

Implementation commit 77abf3d adds a separate optional CLI for pinned contract and receipt comparison, protected Git oracle tree integrity, and evidence digest validation. Existing structural checks are preserved. The 20 new fixture tests cover policy and evidence tampering, stale revision, missing files and path escapes; execution passed on implementation revision 6116b86. See references/trusted-verification.md for trust assumptions and command usage. No trusted issuer or consumer runner is deployed; actual product checks, reviewer authenticity, safe staging and externally managed pins remain external obligations. Keep PR #8 draft. Do not alter main, development, permissions, release or consumer automation settings.

### Hardened verification record

Tested implementation revision: `6116b86f22035a2d3b1c46f00393fd5a8c453ad2`. The previous v2 head 2a08363 also passed its three workflows. Local network check `git ls-remote https://github.com/Neguchads/spec-to-proof.git refs/heads/feat/proof-v2` exited 128 because github.com could not resolve; no local test run is claimed for this increment.

| Check | Observed | Status |
| --- | --- | --- |
| [Documentation integrity and regression suite](https://github.com/Neguchads/spec-to-proof/actions/runs/48377591578) | Job 148566469710: python3 -m unittest discover -s tests -v; Ran 35 tests in 0.605s; OK (15 existing + 20 new; no skips reported) | Passed |
| [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48377591597) | Completed success | Passed |
| [Advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48377592927) | Completed success; docs profile | Passed |
| Independent trusted receipt issuance, protected runner deployment, fresh-host agent evaluations | No independent infrastructure or execution established | Unverified |

The evidence record commit changes only documentation; check its final CI separately. The CLI depends on a trusted caller, Git object store and stable read-only staging. It does not cryptographically authenticate a reviewer, execute or attest product checks, protect omitted oracle dependencies, enforce process/resource budgets, or deploy the trusted boundary. Next: test resource exhaustion, malformed inputs and isolated runner integration, then a controlled consumer pilot. Rollback: revert the hardened commits; no external state migration is required.

## Reference runner increment

The previous head 10a53147 passed documentation, workflow security and advanced quality CI. Added a reference data-only runner, not a deployed independent service. It reads committed regular Git blobs, compares owner-pinned SHA-256 expectations, records actual observations and issues a completion marker only after integrity validation. It refuses Strict and required reviews. Ten new fixture tests passed in CI at 511744b, together with the 35 earlier tests. General runtime isolation and external trust remain required. No consumer projects or permissions changed.

### Pilot verification

Implementation revision 511744b61f7976adfc3a41f2bf8504d240b4b6b8: [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48379043152), job 148571669170, reported `Ran 45 tests in 1.411s`, `OK`, including all 10 data-pilot tests. [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48379043193) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48379044004) completed successfully. This proves fixture behavior only, not deployed isolation.

### Task state increment

Added dependency-aware, deterministic replay of a pinned policy and journal with terminal states, candidate/contract binding, elapsed counters and retry circuit breaker. The host must own the durable journal, enforce external budgets and authenticate receipt events. Seventeen state tests passed in CI. No runtime sandbox or process supervision deployed. Keep PR #8 draft.

### State verification

Implementation revision 87ae9a2757de35e0acba50d62415fb2b8f956c7b: [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48379433156), job 148573062718, ran 62 tests in 1.613s, OK (17 new state tests, 10 pilot tests, 35 earlier tests). [Advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48379433723) passed. [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48379433109) was still running at the evidence snapshot. No local execution is claimed. The fixtures exercise policy replay, not an actually deployed persistent store, trusted issuer, or running-process circuit breaker. Verify final head CI separately. Next: independent review of trust boundaries, bounded input/resource handling and actual runtime worker pilot; then fresh-host agent evaluation. Rollback: revert these increment commits; no state migration.

## Consolidation increment

The previous head 03bcaf7 passed all three CI workflows. Added shared bounded strict JSON reader, per-command Git output and evidence byte/count limits, regular single-link input checks, portable path restrictions, and deadline transition validation. Thirteen new test methods initially covered input bounds and deadline handling; an additional depth boundary regression test was added after the initial failure. Limits do not replace trusted staging or process isolation. No consumer projects, permissions or release changes.

### Failed attempt and correction

Consolidation revision a62b1e21 failed [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48384726988), job 148591960321: 75 tests, one failure in test_nested_json. The parser accepted 5000 levels on the CI interpreter; relying on a RecursionError is not a portable depth limit. Added a string-aware pre-parse nesting bound (64), boundary regression test and explicit Git exit timeout cleanup. Also condensed SKILL.md and moved optional context discipline guidance into the engineering reference. No behavioral benefit is claimed without fresh-host evals. Rerun required.

### Consolidation verification

Tested implementation revision: `1f94308b841d5f73451c6f5651a4b86c3503f72f`. Job 148592985935 logged `Ran 76 tests in 0.977s`, `OK` (62 earlier tests plus 14 new). No local execution is claimed. The initial 75-test run failed one depth case; the corrected revision passed the full suite.

- [Workflow security (zizmor)](https://github.com/Neguchads/spec-to-proof/actions/runs/48385009062): completed/success.
- [Advanced quality — fuzzing and benchmarks](https://github.com/Neguchads/spec-to-proof/actions/runs/48385009492): completed/success.
- [Documentation integrity](https://github.com/Neguchads/spec-to-proof/actions/runs/48385009045): completed/success.

Core SKILL.md was reduced from 90 to 51 lines and 12,164 to 6,108 characters (connector text measurement). This is a size measurement, not a token or behavioral improvement claim. Fixed limits are conservative candidate decisions. Trusted stable staging, authenticated externally pinned receipts, host process supervision, consumer integration and independent review remain unverified. No general runtime worker deployed. Confirm final documentation-only head CI separately. Next: independent trust-boundary review and a real isolated runtime pilot, then comparative fresh-host evals. No merge or release.

## Harness-first integration — preflight

Parent 5376fb2 passed all three CI workflows. The owner requested bootstrap-first engineering and per-component audits. New starter uses five planning tasks, concise AGENTS.md, empty confirmed error memory, progress handoff and a real CLI smoke oracle. Do not copy over existing projects or claim owner protection from the example. Blind critic and technical diff review remain separate; 30 seconds is an advisory smoke target; destructive reset is not authorized. No independent subagent tool is available in this host; concurrent tool calls are not independent reviewer approval. Test execution pending.

### Bootstrap verification and memory audit

Bootstrap revision bc153192047a739904d0f54f3f8cc0850ce27f3f: [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48385930411), job 148596279538, ran 82 tests in 1.083s, OK. [Security](https://github.com/Neguchads/spec-to-proof/actions/runs/48385930486) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48385930969) passed. Self-audit found a gap in memory deduplication and status validation; optional JSON validator and eleven tests added. docs/lessons.json records the observed JSON depth incident with pending owner review; no permanent approval is fabricated. CI must validate this new revision. No independent subagent facility available.

### Memory verification and runtime probe

Memory revision 5686bc2b0033e54cab8c5c6dd027176ba67c608e: [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48386332979), job 148597732302, ran 93 tests in 1.376s, OK; memory example reported structural pass only. [Security](https://github.com/Neguchads/spec-to-proof/actions/runs/48386332983) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48386333950) passed. A fixed local Linux probe also exited 0 with fourteen PASS observations. See docs/RUNTIME_PROBE.md for exact source hashes, command, environment and limits; published blob identity must be checked separately. This is not deployed isolation or independent review. docs/REVIEW_HANDOFF.md prepares separate read-only reviewer lanes; no subagents were spawned. All work stays in PR #8.

### Runtime probe verification and journal storage audit

Published probe files at 07e396a match both local Git blob hashes. [Documentation](https://github.com/Neguchads/spec-to-proof/actions/runs/48386981563), [security](https://github.com/Neguchads/spec-to-proof/actions/runs/48386981427) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48386982062) passed; CI did not execute the local namespace probe. Added optional trusted POSIX journal writer after auditing the gap between deterministic replay and durable append. Nine fixture tests authored: recovery, CAS, invalid transitions, lock contention, deadline, symlink and uncertain fsync. Execution pending. State remains external to the builder; no distributed or consumer deployment is claimed.

### Final audit snapshot — 2026-12-09

Implementation revision `41ff134435ba400bad7451a08ac5cb1cabace82d`: [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48387288799), job 148601114659, reported `Ran 102 tests in 0.976s`, `OK`; all nine new POSIX journal tests passed. [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48387288780) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48387289708) completed successfully. Separately executed local fixed deadline probes: exit 124 at 1.002 s, SIGKILL return -9 at 2.006 s; see RUNTIME_PROBE.md. Do not count these two observations or the 14 runtime fixture checks as unit tests. Final documentation revision requires separate CI confirmation. All 17 components re-audited in COMPONENT_AUDIT.md; independent reviewers and actual agent evaluation unavailable. No claim of deployed isolation, complete runtime supervision or authenticated receipt issuance. Next: authorized clean Codex review lanes and consumer pilot per REVIEW_HANDOFF.md. No changes to main/development, releases, permissions, automations or consumer repositories.

## Receipt promotion increment

Parent c722b35 passed documentation, security and advanced quality. The bridge derives candidate and approved contract from externally pinned task state, validates evidence/receipt before CAS append, and accounts for elapsed time. Seven integration tests use actual disposable Git blobs and journal writes. CI pending. External issuer authentication and real runtime/review proof remain caller obligations; no Codex CLI, independent agent tool or Docker/Podman available locally; GitHub DNS failed for local clone. No merge or consumer changes.

### Integrated pilot verification and container increment

Revision f9ab9726a6ecf62964997731c8b9fd7c51c8ea28: [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48389195727), job 148607978530, 109 tests in 1.458s, OK. [Security](https://github.com/Neguchads/spec-to-proof/actions/runs/48389196092) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48389196677) passed. Added controlled Docker scratch-image fixture; execution pending. Local Docker unavailable. Candidate CI has read-only contents token and checkout without persisted credentials, but is not a separately administered trusted runner. Do not use fixture to run arbitrary candidate programs.

### Container verification and comparative evaluation preparation

Revision 067d1fe2cdbcb150f40202e67c9c4c4a389ff1a8: [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48389574446), job 148609339824, logged 109 tests in 1.273s, OK, plus controlled container runtime/cleanup probe success; [security](https://github.com/Neguchads/spec-to-proof/actions/runs/48389574397) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48389575499) passed. Added matched evaluation scorer with ten synthetic test cases, pending CI. CDOS read-only pilot uses existing exact-head evidence: five save interoperability tests passed on both OS; no new runs, game assets or consumer writes. See CDOS_PILOT.md. The independent reviewer, trusted issuer deployment and real agent comparative runs remain unverified; do not count these tests as such.

### Final bounded implementation audit

Implementation head d9232355a5594464ccc8e086556ac108784e8968: [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48390160944), job 148611462957, logged `Ran 119 tests in 1.267s`, `OK` and `CONTROLLED CONTAINER AND DEADLINE FIXTURES PASS`. [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48390160787) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48390162150) passed. All 10 synthetic scorer tests passed. No agent efficacy, independent review, general sandbox certification or gameplay result is claimed. CDOS audit: exact existing CI evidence, not a new execution; no consumer writes. Implementation is ready for external qualification, not stable release. Remaining external tasks and decision are in docs/COMPONENT_AUDIT.md and ROADMAP.md. No changes to main, development, administrative settings, automation or releases. The final audit-only commit must be checked independently for CI. Rollback: revert bounded increment commits, not destructive reset.

## Dashboard integration — 2026-12-09

Parent f701c78ce059c9e82950f895d4c0fc627ac34cd8 passed [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48390391209), job 148612308060: 119 tests in 1.841s, OK and container/deadline fixture pass. [Security](https://github.com/Neguchads/spec-to-proof/actions/runs/48390390336) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48390390713) passed. Dashboard snapshot references this exact parent. Added local SVG overview, 17 system cards, observed milestone chart, machine-readable source and reproducibility check. Dashboard does not grant release authority. No independent subagent tool available; actual agent evals, trusted consumer deployment, human QA and approval remain external. No merge, release, or consumer changes. Dashboard candidate 0115225440ca3eda90ebf6d8f674a666076e5fdb passed [documentation CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48391994777), job 148618084051: 119 tests in 1.761s, OK; controlled container probe passed; 19 deterministic SVG assets matched the source. [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48391994788) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48391996015) passed. GitHub browser rendering was not independently inspected. The final documentation-only reconciliation needs exact-head CI before promotion.

## Development integration review

Owner explicitly requested a merge to development after test/review. Scope is experimental integration, with stable release and consumer adoption blocked by existing external gates. Prior head 58ed8c3 had 119 tests passing, controlled Docker probe and all three workflows green. Added eight tests covering canonical structural IDs, duplicate required reviews, canonical session IDs, minimal skill copy/link resolution and scalable SVG snapshot rendering. This is maintainer self-review, not independent approval; local git DNS and Codex CLI remain unavailable. Await exact-head CI. No changes to main or administrative protections.

### Development review evidence

Implementation b6dd1444edb154e176a2dc9ca1cae58876c3564b: [CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48396369611), job 148633754802, 127 tests in 1.298s, OK; eight new cases passed, container deadline fixture and 19 SVG checks passed; [security](https://github.com/Neguchads/spec-to-proof/actions/runs/48396369765) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48396370423) passed. Updated pinned dashboard snapshot. Owner authorized experimental integration into development, not stable release. This supersedes prior draft-only disposition only for development; independent review, actual Codex evals, production isolation/issuer, consumer QA and release approval remain open. Final documentation-only revision requires separate CI. Record actual merge outcome on PR #8. No changes to main, release or settings; no independent approval claimed.
