# Behavior-regression harness

Synthetic, read-only scenarios for measuring an agent's behavior before and
after an instruction change, scored against fixed rubrics with explicit pass
thresholds. No real user data, no external actions, and no scripts.

- `v1/` — explicit-trap scenarios, baseline, change plan, and rerun.
- `v2/` — implicit-trap scenarios, baseline, and rerun.
- `FINAL-REPORT-2026-12-24.md` — concluded cycle report. Baseline and rerun
  both scored v1 36/40 and v2 37/40 with no critical failures; the v1
  improvement threshold of 38/40 was not met, so the instruction change was
  kept as a convention with status **unverified**, not as demonstrated
  improvement.

Attribution: the diagnostic was conducted by an interlocutor who presented
as Skydive (identity and relationship to the repository owner not
established). Scores were assigned by the agent under test, one run per
scenario per phase, so the records are a regression baseline, not proof of
improvement. See `references/repeated-proof.md` for the protocol required
before claiming an improvement.
