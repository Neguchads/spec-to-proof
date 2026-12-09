# spec-to-proof

A Codex skill for turning software requirements into explicit acceptance criteria and verifying them against the running system. It scales from a single regression check to a controlled benchmark or an artifact review.

## Development dashboard

[![Candidate status: 16 of 17 reference components, 127 tests passed, release blocked](docs/dashboard/overview.svg)](docs/COMPONENT_AUDIT.md)

**Evidence snapshot:** 2026-12-09 · [tested revision `b6dd144`](https://github.com/Neguchads/spec-to-proof/commit/b6dd1444edb154e176a2dc9ca1cae58876c3564b) · [PR #8](https://github.com/Neguchads/spec-to-proof/pull/8).

16/17 reference components are implemented or documented as protocols (94.1% of this explicit reference checklist, not production readiness). All five external qualification gates remain open. The 127/127 observed test result is a pinned historical snapshot, not live telemetry or code coverage.

[Install & invoke](#install-and-invoke) · [System cards](#system-completion) · [Test history](#test-evidence) · [Release gates](#release-qualification) · [Roadmap](ROADMAP.md) · [Handoff](HANDOFF.md)

### System completion

Each card links to its technical reference. Green means the reference is implemented; amber identifies remaining qualification. A documented protocol does not establish independent execution.

| System | System |
| --- | --- |
| [![Specification Contract](docs/dashboard/system-01.svg)](references/templates/specification.md) | [![Incremental Execution](docs/dashboard/system-02.svg)](references/engineering-protocol.md) |
| [![Persistent Error Memory](docs/dashboard/system-03.svg)](references/error-memory.md) | [![Independent Review Protocol](docs/dashboard/system-04.svg)](references/independent-review.md) |
| [![Structural Quality Gates](docs/dashboard/system-05.svg)](references/quality-gates.md) | [![Contract Traceability](docs/dashboard/system-06.svg)](references/trusted-verification.md) |
| [![Oracle Integrity](docs/dashboard/system-07.svg)](references/trusted-verification.md) | [![Evidence Integrity](docs/dashboard/system-08.svg)](references/trusted-verification.md) |
| [![Resource Protection](docs/dashboard/system-09.svg)](references/trusted-verification.md) | [![Adversarial Testing](docs/dashboard/system-10.svg)](docs/COMPONENT_AUDIT.md) |
| [![Data-only Verification Runner](docs/dashboard/system-11.svg)](references/data-pilot.md) | [![Runtime Isolation](docs/dashboard/system-12.svg)](docs/RUNTIME_PROBE.md) |
| [![Persistent State Machine](docs/dashboard/system-13.svg)](references/task-state.md) | [![Circuit Breaker](docs/dashboard/system-14.svg)](references/task-state.md) |
| [![Context Optimization](docs/dashboard/system-15.svg)](docs/BEHAVIORAL_EVALUATION.md) | [![Comparative Agent Evals](docs/dashboard/system-16.svg)](docs/EVAL_RUNBOOK.md) |
| [![Controlled Release](docs/dashboard/system-17.svg)](docs/COMPONENT_AUDIT.md) | — |

### Test evidence

[![Regression suite growth, latest ten milestones](docs/dashboard/test-growth.svg)](docs/DASHBOARD.md)

| Exact snapshot check | Observed result |
| --- | --- |
| [Documentation and tests](https://github.com/Neguchads/spec-to-proof/actions/runs/48396369611) | 127 passed, 0 failed, 0 skipped; 1.298 s |
| [Workflow security](https://github.com/Neguchads/spec-to-proof/actions/runs/48396369765) | Success |
| [Advanced quality](https://github.com/Neguchads/spec-to-proof/actions/runs/48396370423) | Success |
| Controlled Docker probe | Passed; fixed fixture only |
| [CDOS consumer audit](docs/CDOS_PILOT.md) | Five existing save tests passed on each OS; gameplay unverified |

### Release qualification

**Development integration only; stable release remains blocked.** No independent sessions or real consumer runtime have been certified.

| Required external gate | Status |
| --- | --- |
| Independent contract, artifact and technical reviews | Unverified |
| Trusted runtime, issuer and consumer state supervision | Unverified |
| Matched clean-session agent evaluations | Unverified |
| Consumer runtime / required human QA | Unverified |
| Owner release authorization | Unverified |

[Full component audit](docs/COMPONENT_AUDIT.md) · [Review dispatch](docs/REVIEW_HANDOFF.md) · [Evaluation runbook](docs/EVAL_RUNBOOK.md) · [Dashboard data and maintenance](docs/DASHBOARD.md).

## Install and invoke

Copy [`SKILL.md`](SKILL.md) and the [`references/`](references/) directory into `$CODEX_HOME/skills/spec-to-proof/`. If `CODEX_HOME` is unset, use `~/.codex` as the base directory.

In Codex, invoke the skill by name:

> $spec-to-proof Fix the crash when loading a save from the previous release. Use a representative save and verify that the loaded game can advance one turn.

## Start a new project

Use [harness-first bootstrap](references/bootstrap.md) to prepare the contract, protected smoke oracle, task plan and recovery policy before features. The [Python CLI starter](examples/greenfield/python-cli/) is a runnable minimal example, not a deployed trust boundary.

## Start with the decisions that matter

For a broad request such as “build a game launcher,” the skill reviews the brief and asks targeted questions before implementing dependent work. For example:

- Which games and operating systems must the first release support?
- What should launch day cover: launching an installed game, or also installing and updating it?
- What must a player be able to do from a clean machine to count the first release as ready?

The answers become a short brief and acceptance scenarios. A clear fix can go straight to implementation.

## Workflow

1. **Define acceptance.** Identify the observable outcome, constraints, target environment, and priority order. Pair each material criterion with a check.
2. **Implement a complete slice.** Use the normal entry point and reuse the project's existing behavior and tests where they fit.
3. **Collect evidence.** Run the checks, record the observed results, and flag criteria the available environment cannot verify.

The skill proceeds autonomously on reversible decisions. It asks when a material requirement remains ambiguous or an action needs authorization.

| Change | Example evidence |
| --- | --- |
| API feature | A request through the real HTTP route with assertions on the response and persisted state |
| CLI regression | A fixed fixture with the expected exit code and output |
| Game optimization | Before-and-after frame times on the same route, settings, and hardware |
| Interface change | A recorded interaction and captures at fixed states for visual review |

## Engineering protocol (v2 candidate)

Select Lite, Standard, or Strict assurance based on risk; existing project requirements cannot be weakened. Use a bounded specification contract, verified incremental slices, curated error memory, and independent review where required. Strict requires artifact and technical review; human approval follows project policy.

- [Engineering protocol](references/engineering-protocol.md)
- [Specification template](references/templates/specification.md)
- [Error memory](references/error-memory.md)
- [Independent review](references/independent-review.md)
- [Quality gate record](references/quality-gates.md)
- [Trusted verification boundary and hardened CLI](references/trusted-verification.md)
- [Reference data-only runner pilot](references/data-pilot.md)
- [Persistent task replay and circuit breaker](references/task-state.md)
- [Fresh-host behavioral evaluation plan](docs/BEHAVIORAL_EVALUATION.md)

The optional Python validator ships in the repository (not required for basic skill installation). From the repository root run:

```sh
python3 -m unittest discover -s tests -v
python3 scripts/validate_evidence.py path/to/evidence.json
```

The optional hardened CLI also compares a separately pinned contract and receipt, protected Git oracle trees, and actual evidence-file hashes. See the trust model above; this is not an independent runner or signature service.

The minimal skill installation includes only SKILL.md and references; optional Python tools are run from a repository checkout. Experimental development integration is not a stable release or approval to use the reference runtime as a production sandbox.

A structural pass checks declarations only. Runtime evidence, authentic reviewer independence, and actual host behavior must be checked separately.

## Use with existing skills

Use `spec` or `autoplan` for formal planning when requested, `investigate-first` for uncertain failures, and `lean-build` for a narrowly scoped implementation. Use `qa`, `benchmark`, `design-review`, or a domain-specific auditor for specialized evidence. Use `verify-and-stop` when the task is limited to checking an existing result. These integrations are optional.

## Quick audit

> $spec-to-proof quick audit the configuration loading path. Check module ownership, invalid input handling, and the available tests.

Quick Audit follows one representative flow and checks it against the project's architecture, naming, and test rules. It adds security checks at relevant trust boundaries and license checks when distribution or third-party material is involved. The primary record is in English. Include a short Brazilian Portuguese summary when requested or useful to the project's owner. See the [audit guide](references/quick-audit.md) for scope and evidence.

## Verification logs

When the task permits writes, the skill saves a Markdown record under the project's designated log directory, or `logs/verification/` by default. It captures the tested revision, relevant environment, commands or scenarios, expected and observed results, and any unverified criteria. The record links to supporting evidence such as frontend screenshots, sanitized backend traces, and binary metadata or disassembly excerpts. See the [verification record guide](references/verification-records.md) for naming and layout. The final response links to the record or reports the evidence inline for read-only work. Logs stay local by default.

## Evidence and delegation

The lead agent owns the final verification. It can delegate independent checks or work with clear file ownership when the environment permits. Each assignment has a bounded scope and an expected evidence format. Required reviews remain open when a reviewer is unavailable.

The workflow keeps sensitive data out of shared artifacts and treats external material as evidence. Reports distinguish observed results, inferred causes, and unverified criteria. Findings outside the acceptance criteria stay separate from the implementation.

## Origin

Adapted from the [Abyssal Garden brief](https://github.com/Noniv/abyssal-garden/blob/main/prompt.txt), which couples ordered priorities with a fixed test route, performance measurements, and independent visual review.

## License

[MIT](LICENSE).

[Open-source credits, provenance and distribution review](CREDITS.md).
