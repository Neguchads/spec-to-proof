# Workspace Governance Audit (read-only)

Portable, read-only adaptation of the governance-gate idea documented in
`references/workspace-governance.md`. The original PowerShell scripts
(`Invoke-RecompAudit.ps1`, `Test-RecompAudit.ps1`, `policy.json`) live in
the owner's local multi-repository workspace and are not included here; this
sensor was built from the documented idea, not copied from that code.

## The idea

Three separate layers:

1. **Declarative policy** (`policy.example.json`) — the law of the
   workspace: permanent branches, worktree caps, required docs, excluded
   paths, size thresholds. Change the rule without rewriting the engine.
2. **Read-only audit** (`governance_audit.py`) — the sensor. It only reads
   files and runs read-only git plumbing (`GIT_OPTIONAL_LOCKS=0`). It never
   writes, moves, or deletes anything in the audited workspace, and the
   report goes to stdout. `FAIL` blocks reorganizing/syncing; `WARN` asks
   for human review; `SKIP` is reported honestly instead of a fake pass.
3. **Self-test** (`tests/test_governance_audit.py`) — proof that the sensor
   itself still works, including a hash-the-tree test that the audit leaves
   the workspace byte-identical.

Remediation (cleanup, quarantine into `_apagar/` with plan CSV, SHA-256 log,
and undo script) stays a separate, explicitly approved step — the audit
only reports pending quarantine items (G8), it never moves files.

## Usage

```bash
python3 scripts/governance_audit.py <workspace-root> \
    --policy scripts/policy.example.json --check-conflicts
python3 scripts/governance_audit.py <workspace-root> --json
python3 -m unittest discover -s tests -v
```

Exit codes: `0` no FAIL, `1` at least one FAIL, `2` usage/policy error.
Python 3 standard library only; requires `git` on PATH.

## Rules

| Rule | Check |
| --- | --- |
| G1 | Permanent branches exist per repository (missing = FAIL, or WARN when agent-locked); optional extra-branch warning |
| G2 | Worktree count per repository and watched-folder item caps |
| G3 | Orphan repositories (no commits) and heavy tool directories duplicated outside the tool hub |
| G4 | Required docs present; root-doc bloat caps (lines/bytes) |
| G5 | Protected links intact; excluded paths present are skipped, never inspected |
| G6 | Read-only conflict probe between the policy branches |
| G7 | Active agent locks (`.agent-lock.json`) and verification records in `logs/verification/` |
| G8 | Quarantine (`_apagar/`) pending items |

## Adaptations from the original

- **Branches:** default `main` + `development`
  instead of `main`/`dev`/`tests`; configurable in the policy.
- **G6:** the original used `git merge-tree --write-tree`, which writes
  tree objects into the repository. To stay strictly read-only, this
  version reports files changed on both sides since the merge base as a
  *potential* conflict (WARN), not a proven one.
- **G5:** symlinks instead of NTFS junctions.
- **Duplicate tools:** threshold in bytes (`duplicateToolMinBytes`) so
  tests can use small fixtures.
- Repositories nested inside another repository are not discovered;
  excluded paths are never descended into.

## Acceptance criteria

- C01: a clean fixture workspace passes with exit code 0.
- C02: missing permanent branch or required doc yields FAIL and exit 1.
- C03: agent lock and pending quarantine yield WARN without failing.
- C04: excluded paths are not inspected (a broken repo inside `android/`
  produces no findings).
- C05: the audit leaves the workspace byte-identical (tree hash before and
  after, including `.git`).
- C06: divergent branches touching the same file yield a G6 WARN.
- C07: duplicated heavy tool directories outside the hub yield a G3 WARN.
- C08: an invalid policy exits with code 2 and no audit.
- C09: heavy directories inside excluded paths or the quarantine are
  never inspected, not even sized for duplicate detection.

## Resumo em Português (PT-BR)

Recriação adaptada e somente leitura do portão de governança G1–G8:
política declarativa em JSON, auditoria em Python (só biblioteca padrão)
que nunca escreve no workspace auditado, relatório PASS/WARN/FAIL/SKIP no
stdout, código de saída 0/1/2 e autoteste com fixtures — incluindo a prova
de que a árvore auditada fica byte a byte idêntica. Limpeza e quarentena
continuam sendo etapa separada, só com aprovação explícita.
