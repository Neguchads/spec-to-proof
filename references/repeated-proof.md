# Repeated proof

Use this protocol when a change claims improvement — behavior,
performance, quality — and a single before/after run cannot separate
the effect from run-to-run variance. One execution per scenario per
phase measures an outcome; it does not demonstrate improvement.

## Design (fixed before running)

- Freeze scenarios, rubrics, workloads, and scoring before the first
  run. Never edit a scored scenario or rubric in place; create a new
  version and restart the comparison.
- Repeat each scenario at least 3 times per phase (baseline and
  treatment) under identical conditions: same inputs, environment,
  wrapper, and information available to the system under test.
- Keep the baseline honest: remove or disable the change for baseline
  runs, restore it immediately after dispatch, and record both states.
- Score blind when feasible. When the scorer knows the phase, record
  that limitation instead of claiming independence.
- Archive or file raw runs after scoring so the working surface stays
  clean while history remains retrievable.

## Pass criteria (fixed before running)

Improvement is demonstrated only when the predeclared criteria hold,
for example:

1. Mean score or metric improves by at least the declared margin in
   at least one set and does not regress in the others.
2. The specific criteria the change targets reach full marks in a
   majority of treatment runs.
3. Zero critical failures in every run.
4. No scenario mean drops by more than the declared tolerance.

Anything else keeps the claim `unverified`. A critical failure or a
regression beyond tolerance triggers reverting the change and
recording the regression. State the number of runs, the conditions,
and the metric or threshold that closes the case whenever proposing
repeated tests or measurements — "repeat a few times" is not a pass
criterion.

## Alternative: real-task tracking

Equivalent real tasks may substitute for synthetic repetitions when
each is logged with the [verification template](verification-template.md):
source and timestamp, permission scope, preparation before asking,
decision format, and pass criterion. Declare the required count in
advance (for example, at least 10 tasks scored against the same
behaviors, zero critical failures).

## Reporting

Report per-scenario and total results for both phases, the criteria
that moved, compensating losses, and the limitations: sample size,
variance, scorer independence, isolation between runs, and how
representative the scenarios are of real work. Keeping a change as a
convention is a legitimate decision; claiming demonstrated improvement
without meeting the criteria is not.

## Resumo em Português (PT-BR)

Protocolo para provar ou refutar ganho de uma mudança: cenários e
rubricas congelados, pelo menos 3 execuções por cenário por fase,
critérios e limiares fixados antes, falhas críticas zeradas. Sem
atingir os critérios, o status continua não verificado — manter a
mudança como convenção é válido, alegar melhoria demonstrada não é.
