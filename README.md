# spec-to-proof

A Codex skill for turning software requirements into explicit acceptance criteria and verifying them against the running system. It scales from a single regression check to a controlled benchmark or an artifact review.

## Install and invoke

Copy [`SKILL.md`](SKILL.md) and the [`references/`](references/) directory into `$CODEX_HOME/skills/spec-to-proof/`. If `CODEX_HOME` is unset, use `~/.codex` as the base directory.

In Codex, invoke the skill by name:

> $spec-to-proof Fix the crash when loading a save from the previous release. Use a representative save and verify that the loaded game can advance one turn.

## Candidate validation status

See [component audit and promotion checklist](docs/COMPONENT_AUDIT.md), [controlled runtime probe](docs/RUNTIME_PROBE.md) and [independent review/eval handoff](docs/REVIEW_HANDOFF.md), [evaluation runbook](docs/EVAL_RUNBOOK.md) and [CDOS read-only pilot](docs/CDOS_PILOT.md). The v2 candidate passed 119 automated fixture tests and a controlled container probe at the implementation revision recorded in the audit. It is not a certified sandbox or a stable release; independent qualification and real agent evaluation remain required.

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
