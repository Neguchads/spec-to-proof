# Roadmap

- Done: acceptance criteria, reproducible checks, and guidance for optional specialist skills.
- Planned: validate invocation and behavior in a fresh Codex session using representative repository tasks.

## v2 candidate rollout

- [x] Define assurance modes, incremental contract, curated error memory, independent review, and gate semantics.
- [x] Add a dependency-free structural evidence validator and regression test cases.
- [x] Run validator tests and documentation CI on implementation revision 254d7f1; record actual outputs in HANDOFF.md.
- [ ] Confirm CI on the final PR head before promotion.
- [ ] Add fresh-host behavioral scenarios and compare v1/v2 on representative tasks.
- [ ] Validate Strict mode with genuinely independent artifact and technical review, and a missing-review negative case.
- [ ] Audit upstream provenance before incorporating any externally sourced wording; no Min Kim source text is imported.
- [ ] Pilot on one project with existing governance, obtain owner approval, then distribute a versioned bundle.

## Hardened v2 candidate

- [x] Add contract traceability, protected Git oracle comparison, evidence-byte checks and externally pinned receipts.
- [x] Add synthetic adversarial tests and document trusted-caller assumptions.
- [x] Execute all 35 tests and record exact CI evidence on implementation revision 6116b86 in HANDOFF.md.
- [ ] Confirm final documentation-only head CI and independent review before promotion.
- [ ] Extend adversarial coverage (including resource limits, malformed inputs and independent runner boundaries).
- [ ] Design optional trusted-runner integration; prove real isolation and receipt issuance in a controlled pilot.
- [ ] Add state/recovery and executable budgets by reusing consumer orchestration where available.
- [ ] Compare baseline/no skill, v1, v2 and hardened v2 in fresh host sessions; validate overhead, false completion and gate bypass rates.

## Reference runner increment

- [x] Implement bounded, data-only Git oracle execution and receipt lifecycle (no candidate code execution).
- [x] Confirm 45 tests (10 pilot + 35 earlier) at 511744b; all three CI workflows passed.
- [ ] Deploy a separately controlled trusted verifier and issuer; general runtime sandbox and review authentication remain pending.

## Task-state increment

- [x] Implement bounded journal replay, dependency checks, stale candidate/contract checks and executable transition/retry policy.
- [x] Verify 62 tests (17 new state tests) on implementation revision 87ae9a2; record exact CI links in HANDOFF.md.
- [ ] Integrate with a trusted durable store, external budget accounting and process supervision; validate consumer pilot.

## Consolidation

- [x] Bound JSON ingestion, Git captured output and evidence size/count; reject nonregular inputs and nonportable evidence paths.
- [x] Tighten deadline transition handling and add regression cases.
- [x] Verify corrected consolidation suite: 76 tests passed at 1f94308; record failure/correction and CI evidence in HANDOFF.md.
- [ ] Independently review and exercise real runtime isolation, trusted issuance and host supervision.

- [x] Condense core instructions and preserve reference-based routing; compare behavior before promotion.
- [x] Fix observed nested JSON parser failure with explicit depth bound and regression test.

## Harness-first integration

- [x] Document bootstrap, first smoke, separate reviewer inputs and non-destructive recovery.
- [x] Add a runnable dependency-free CLI starter and planning-only task map.
- [x] Audit all 17 components and run 82 tests on bootstrap revision bc15319; six new smoke/plan tests passed.
- [x] Add optional structured memory validation and proposed real lesson.
- [x] Verify 93 tests and memory example on revision 5686bc2; all three workflows passed.
- [ ] Obtain independent review of new gates.
- [ ] Deploy trusted runtime, state and reviewer boundaries in an approved pilot; execute comparative agent evals before release.

- [x] Run controlled Linux runtime fixture; record observed output and exact local source hashes.
- [x] Prepare separate independent review lanes and clean-session eval handoff.
- [x] Verify published probe blob identity and CI on 07e396a.
- [ ] Deploy and review real consumer runtime isolation and trusted issuer (not established by the fixture).
- [x] Implement optional trusted POSIX journal storage with lock and CAS.
- [x] Verify 102 tests on 41ff134, including nine journal fixtures; all three workflows passed.
- [x] Exercise controlled local process timeout and forced termination; record exact observations.
- [ ] Integrate with existing consumer store, trusted process-tree supervisor and authenticated host observations.

See docs/COMPONENT_AUDIT.md for the complete component matrix and promotion checklist. The remaining gates require real independent host/reviewer evidence; keep PR #8 draft.

## Integrated reference pilot

- [x] Confirm all three workflows on c722b35.
- [x] Integrate pinned receipt verification with atomic journal promotion and deadline accounting.
- [x] Run 109 tests at f9ab972, including seven receipt-to-state integration fixtures.
- [ ] Authenticate and deploy the issuer/supervisor in a separate trusted host before consumer or Strict promotion.

- [x] Author a fixed container capability/deadline/cleanup probe in disposable CI.
- [x] Confirm fixed Docker fixture and deadline cleanup on 067d1fe; all three workflows passed.
- [ ] Independently review/deploy the trusted runtime boundary.

- [x] Add executable evaluation matrix scoring and separate clean-session runbook.
- [x] Audit actual existing CDOS ROM-free save interoperability evidence read-only; record scope and limitations.
- [x] Verify 119 tests on d923235, including ten scoring tests; container probe and all three workflows passed.
- [ ] Execute actual clean agent sessions and consumer runtime under existing governance.

## Final candidate decision

Implementation and controlled fixture validation complete for this bounded increment. Release remains blocked by external gates in COMPONENT_AUDIT.md. No additional speculative features are required before the independent review/evaluation/consumer phase. Preserve the draft, use the runbooks, and only promote on real evidence and owner authorization. Final documentation-only CI must be checked separately.

## Evidence dashboard

- [x] Confirm prior final audit revision f701c78 (119 tests, all three workflows and controlled container fixture passed).
- [x] Add 17 linked system cards, observed test history, explicit external gates and reproducible local SVG rendering.
- [x] Confirm dashboard implementation CI at 0115225: 119 tests, container fixture, 19 deterministic assets and three successful workflows.
- [ ] Inspect actual GitHub browser rendering in an independent session; verify exact final reconciliation head CI.
- [ ] Complete external qualification gates in COMPONENT_AUDIT.md before stable release.

## Development integration

- [x] Reconcile prior 58ed8c3 CI (119 tests, three workflows, 19 assets and controlled container fixture passed).
- [x] Correct final maintainer-review findings and add installation and dashboard regression tests.
- [x] Verify reviewed implementation b6dd144: 127 tests, container probe, 19 assets and three workflows passed.
- [ ] Confirm final snapshot commit CI and integrate the experimental candidate into development if repository checks permit.
- [ ] Keep independent qualification, consumer deployment, actual Codex evals and stable release blocked until real evidence is available.
