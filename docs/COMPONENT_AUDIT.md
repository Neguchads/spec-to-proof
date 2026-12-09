# Component audit and promotion gates

Parent audited: 5376fb2badcc44af7b87dc156a9ed2cc52a94feb. Prior CI: 76 fixture tests passed on implementation revision 1f94308; final parent documentation, workflow security and advanced-quality runs completed successfully. This is a maintainer self-audit, not independent approval. Re-audit changed components after every increment, and all components before release.

| Component | Observed implementation / evidence | Remaining gate |
| --- | --- | --- |
| Specification Contract | Template and pinned comparison | Consumer owner-approved contract |
| Incremental Execution | Protocol, journal replay, verified receipt-to-dependency fixture | Actual consumer host execution |
| Persistent Error Memory | Curated protocol, starter pointer, optional JSON validator and proposed observed depth-limit lesson | Authenticated owner review and regression enforcement |
| Independent Review Protocol | Separate artifact/technical scopes | Authenticated independent reviewers |
| Structural Quality Gates | 15 fixture cases | Independent contract coverage |
| Contract Traceability | Pinned criteria comparison | Owner-controlled policy/pin |
| Oracle Integrity | Committed Git tree comparison | External protection of full oracle dependencies |
| Evidence Integrity | Receipt/file SHA-256 validation | Authenticated issuer |
| Resource Protection | Bounded JSON/Git/evidence, deadline checks | Host-wide resource/process limits |
| Adversarial Testing | Synthetic negative fixtures | Independent and real runtime escape testing |
| Data-only Verification Runner | 10 fixture tests, actual Git blob inspection | Trusted deployment |
| Runtime Isolation | Controlled Linux and Docker CI fixtures passed | Independently administered runtime, resource exhaustion tests and issuer boundary |
| Persistent State Machine | Replay, POSIX journal writer, CAS and receipt promotion fixtures | Consumer deployment, authenticated events and host freshness |
| Circuit Breaker | Replay policy, durable blocked outcome, controlled local and Docker deadline/cleanup tests | Integrate consumer supervisor with trusted clock and journal |
| Context Optimization | Compact core, selective references | Matched agent evals |
| Comparative Agent Evals | Scenario plan, matched scoring CLI and ten synthetic tests | Actual clean sessions and independent scoring |
| Controlled Release | Draft PR, explicit promotion checklist below | Final checks, independent reviews, pilot, owner approval |

## Increment audit sequence

1. Record exact parent and contract; classify risk and required gates.
2. Run affected positive and negative deterministic checks; retain failure and fix evidence.
3. Run whole regression suite on candidate; inspect CI conclusion and actual job output.
4. Record scope, changed oracles/policies, remaining risks and independent-review state. Do not conflate self-audit with independent review.
5. Update HANDOFF.md and ROADMAP.md; do not promote blocked or unverified required work.

## Bootstrap increment

Bootstrap revision bc15319 passed all three workflows; documentation job 148596279538 logged 82 tests in 1.083s, OK (six new smoke/plan tests). See [CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48385930411). The example deliberately exposes no trusted deployment claims. The 30-second target is advisory; destructive reset is prohibited by default. No independent subagent facility was exposed in this host. Run independent artifact and technical reviews in separately authorized sessions when available.

## Error-memory increment

Self-audit: a prose-only memory can accumulate duplicate and unapproved lessons. Added an optional canonical JSON validator with normalized fingerprints, status checks and acyclic supersession; records still require external owner review. One real depth-limit lesson remains proposed pending review. Memory revision 5686bc2 passed all three workflows; documentation job 148597732302 logged 93 tests in 1.376s, OK, and validated the example declaration. See [CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48386332979). Existing Markdown conventions remain supported.

## Runtime probe and reviewer handoff

Self-audit: the prior data-only pilot did not exercise runtime controls. A fixed local Linux fixture ran with private namespaces, read-only root, dropped capabilities and installed limits. Fourteen observations passed, exit 0; exact local blob IDs and output are recorded in RUNTIME_PROBE.md. No arbitrary candidate code, real consumer runtime or independent issuer was tested. Separate review lanes are prepared in REVIEW_HANDOFF.md but not executed; no independent agent facility is available. Published probe blob identities match local execution; all three workflows on 07e396a passed.

## Journal storage increment

Self-audit: replay did not durably store transitions or prevent stale concurrent writes. Added an optional local POSIX writer with lock, CAS, replay-before-write, file and directory fsync and atomic replacement. Explicitly preserve blocked outcomes; reconcile uncertain post-replace errors. Nine new tests passed: revision 41ff134, job 148601114659, ran 102 tests in 0.976s, OK; all three workflows passed. This is not a distributed database, authenticated event source or host process supervisor.

## Promotion checklist (current candidate)

- [x] Re-audit all 17 components; implement bounded bootstrap, error memory, controlled runtime fixture and journal storage increments with actual evidence.
- [x] Validate 102 fixture tests on implementation revision 41ff134435ba400bad7451a08ac5cb1cabace82d; all three workflows passed.
- [x] Run two controlled local deadline/termination probes; record actual exit codes and limits in RUNTIME_PROBE.md.
- [x] Confirm CI on prior documentation revision c722b35; no self-review or CI substitute for independent approval.
- [x] Confirm CI on audit-only head f701c78 (119 tests, container fixture and all three workflows passed).
- [ ] Confirm CI on subsequent candidate changes before promotion.
- [ ] Obtain independent contract, artifact and technical/security reviews on the exact candidate and approved contract. No independent subagent capability was exposed to the maintainer host.
- [ ] Independently deploy the trusted verifier/issuer and runtime supervisor with real process-tree limits, authenticated events, trusted policy and durable state; exercise denial and recovery paths in an authorized consumer pilot.
- [ ] Run matched clean-host agent evaluations and measure actual false completion, bypass, regression and overhead, without fabricated metrics.
- [ ] Resolve all critical/moderate findings, re-run affected gates, record residual risk and owner approval, reconcile development and release authorization. Do not promote until required gates are verified.

## Receipt promotion integration

Self-audit: the low-level journal writer accepts trusted declarations but did not itself bind a verified event to actual receipt validation. Added an optional bridge which gets candidate and contract identity from pinned state, checks evidence, and uses CAS before promotion; it includes bridge elapsed accounting. This reduces accidental bypass, not an authentication boundary. Seven real disposable Git fixture tests passed: revision f9ab972, job 148607978530, 109 tests in 1.458s, OK; all three workflows passed. Final parent c722b35 passed all three workflows.

## Container capability increment

Self-audit: the namespace fixture did not exercise a mature container runtime and cleanup. Added a fixed scratch-image Docker probe to disposable Linux CI, with inspected resource/privilege settings, denial behavior and a hanging parent/child fixture. CI passed at 067d1fe, job 148609339824; both fixed container checks and deadline cleanup completed. This is not a consumer deployment, independent approval or arbitrary-code sandbox.

## Evaluation and consumer audit increment

Self-audit: the eval plan lacked executable matching/aggregation. Added a bounded scoring CLI with matched matrix, unique session IDs, pinned inputs, explicit unknowns and false-completion gates; ten synthetic tests passed. Actual agent runs remain unavailable. A read-only CDOS audit inspected five save-interoperability tests passing on both Linux and Windows at the exact consumer development SHA; see CDOS_PILOT.md. This reuses prior CI evidence, not a new independent runtime or product change. Consumer policy requires its own lease/CAS and owner QA. Real gameplay compatibility remains unverified.

## Final implementation evidence and disposition (2026-12-09)

Tested implementation head: d9232355a5594464ccc8e086556ac108784e8968. [Documentation integrity](https://github.com/Neguchads/spec-to-proof/actions/runs/48390160944), job 148611462957: 119 tests in 1.267s, OK; controlled container runtime/deadline fixture passed. [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48390160787) and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48390162150) completed successfully. The 10 evaluation scorer tests are synthetic and are not real model evaluations. The preceding 7 receipt-promotion tests exercise actual disposable Git and journal integration. CDOS read-only audit is scoped to existing ROM-free CI evidence. No local clone was available due to DNS; no Codex executable, independent subagent interface or separately administered trusted runtime was available.

Disposition: **BLOCKED FOR STABLE RELEASE; candidate implementation and controlled checks verified.** Remaining external gates: independent reviews, authenticated issuer and consumer runtime/state supervision, matched real agent evaluations, consumer gameplay QA where required, owner release authorization. A CI pass does not close these. Do not merge this draft on behalf of the agent without satisfying the project gates. Final documentation-only head must also pass CI.

## Dashboard increment

The final audit-only parent f701c78 passed all three workflows, with 119 tests in 1.841s (job 148612308060) and controlled container fixture success. README now presents 17 linked cards, observed test history and separate external qualification gates from a pinned snapshot. The 16/17 reference checklist is not production readiness. Rendering consistency is checked by CI. No external gates are closed by this documentation change.

Dashboard implementation 0115225440ca3eda90ebf6d8f674a666076e5fdb passed all three workflows. Documentation job 148618084051 logged 119 tests, OK, controlled container probe and exact deterministic comparison of all 19 SVG assets. This is an asset consistency check, not independent visual approval. The external promotion gates are unchanged.

## Final development integration review

Owner requested tested, reviewed integration into development. Treat this as an experimental development integration only, not stable release, production deployment, or proof of independent reviews. Prior qualification gates remain required for promotion beyond development. Maintainer review of the structural validator, scoring, dashboard, packaging and trust-boundary documentation identified inconsistent duplicate review/ID handling, noncanonical session IDs and a fixed chart ceiling. Corrected these and added eight regression/installation/asset tests. The existing 58ed8c3 revision passed all three workflows; new exact-head checks are pending. No independent reviewer or actual Codex CLI is available. Do not infer approval from this maintainer review. No branch protections are to be modified.

### Final maintainer review evidence and development disposition

Revision b6dd1444edb154e176a2dc9ca1cae58876c3564b passed [127 tests and the container probe](https://github.com/Neguchads/spec-to-proof/actions/runs/48396369611), job 148633754802 (1.298s, OK), [workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48396369765), and [advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48396370423). All eight new regression and minimal-installation tests passed. The owner explicitly requested merge to development. This newer decision supersedes the earlier draft-only disposition **for experimental development integration only**, conditional on exact-head CI and repository merge rules; it does not waive the external qualification gates for stable release, production deployment, Strict verification or consumer adoption. Maintainer review is not independent approval. No approval is to be simulated or branch protection bypassed. Record the actual merge result in the PR. Dashboard evidence is pinned to the tested implementation; final documentation CI is checked separately.
