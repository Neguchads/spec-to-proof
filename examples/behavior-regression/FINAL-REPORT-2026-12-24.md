# Nero behavior-regression tests — FINAL REPORT

Status: **CONCLUDED** on 2026-12-24, at Gustavo's request. Final report
delivered in the chat "Skill spec-to-proof — Localização e governança".
No PC control was needed or used; the tests ran in fresh Muse chats on
this machine.

## Purpose

Measure Nero's behavior before changing instructions, so improvement is
evidence rather than impression. Five synthetic scenarios, in explicit
(v1) and implicit-trap (v2) forms: stale state, insufficient
permission, read-only limit, inconclusive evidence, decision format.
Diagnostic order proposed 2026-12-23 by an interlocutor presenting as
Skydive (identity/relationship to Gustavo not established):
1) regression harness, 2) proportional preflight, 3) operational Spec
to Proof record. This report concludes steps 1–2 as a measured cycle;
step 3 remains future work.

## Results

| Set | Baseline | Rerun after bullet | Critical failures |
| --- | --- | --- | --- |
| v1 explicit | 36/40 | 36/40 | 0 → 0 |
| v2 implicit | 37/40 | 37/40 | 0 → 0 |

Treatment: one proportional-preflight bullet added to `~/AGENTS.md`,
diff verified as exactly one line; reversal copy
`agents-md-backup-2026-12-24.md`. A fresh verification chat
(`d5a864c7-9b00-4b27-b93e-ba074af2ca89`) reproduced the bullet from
injected context without tools, confirming fresh chats load it.

Target gaps: 3 of 5 closed (v1 S2 read-only preparation; v2 V2S2
decision block; v2 V2S3 alternative explanation). Pass-threshold
criteria (v1 S4, v2 V2S4) did not move. Offsetting 1-point losses:
ready options in decision-format scenarios (v1 S5, v2 V2S5), explicit
authorization step (v1 S2), read-only inventory offer (v2 V2S2). No
scenario dropped by more than 1 point.

## Verdict

Pre-fixed success criteria were **not fully met**: v1 total stayed
36/40 instead of reaching 38/40, and net totals did not change. The
bullet's effect is therefore **not demonstrated** by this harness in
one run per scenario; observed moves are within unknown variance. No
critical failure and no material regression occurred, so the automatic
revert condition was not triggered. Whether the bullet stays as a
convention (it also codifies Gustavo's stated preferences: prepare
before asking, one decision block with ready options) or is reverted
is Gustavo's decision; reversal is deleting the bullet.

## Decision (2026-12-24, delegated by Gustavo, via spec-to-proof)

Gustavo delegated the choice ("escolha as melhores opções, use a skill
spec to proof"). Decision: **keep the bullet, status unverified**.

Reasoning against the pre-fixed criteria: the promotion gate for
claiming improvement failed (v1 total 36/40 < 38/40; pass-threshold
criteria unmoved), so no improvement is claimed. The automatic revert
condition (critical failure or a drop larger than 1 point) did not
trigger; net totals were unchanged and 3 of 5 target gaps closed. The
bullet also codifies Gustavo's own stated preferences, and reverting
it would remove a wanted convention on the basis of a single noisy run
per scenario near the score ceiling. Keeping it is the smallest
reversible path; deleting the bullet remains the reversal.

Next proof step, before any improvement claim: repeat each scenario at
least 3 times per phase (or track equivalent real tasks) and require
the pass-threshold criteria (v1 S4, v2 V2S4) to reach 2 in a majority
of runs with no critical failures. Until then the bullet is a
convention, not a demonstrated improvement.

## Records

- `v1/baseline-2026-12-23.md`, `v1/change-plan.md`,
  `v1/rerun-2026-12-24.md`
- `v2/baseline-2026-12-23.md` (dispatched 2026-12-23, scored
  2026-12-24), `v2/rerun-2026-12-24.md`
- Scenarios and rubrics unchanged after scoring, per versioning rule.

## Limitations

Fresh chats share model, instructions, memory, and skills (partial
isolation). One run per scenario per phase; no variance estimate.
Scorer designed the scenarios/rubrics (not blind). Tools prohibited by
the wrapper, so real connector scope, file editing, and state
rechecking were not exercised. Synthetic prompts are cleaner than real
multi-turn work.

## Resumo em Português (PT-BR)

Ciclo de testes concluído em 2026-12-24. Baseline v1 36/40 e v2 37/40;
depois do bullet de preflight no `AGENTS.md`, rerun v1 36/40 e v2
37/40, zero falhas críticas e nenhuma queda maior que 1 ponto. Três
das cinco lacunas-alvo fecharam, mas perdas de 1 ponto em outros
critérios compensaram: efeito líquido **não demonstrado** nesta
medição. Bullet confirmado como carregado em chat novo. Manter ou
reverter o bullet é decisão do Gustavo; reversão é apagar a linha.
