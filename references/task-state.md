# Persistent task replay and circuit breaker

This optional adapter validates a bounded, externally persisted event journal and derives task states without mutating the inputs. Reuse the existing state store in NAVI/Automata or the consumer project; do not create a competing scheduler. A trusted orchestrator must own the policy, journal and their pins, append observations, and enforce the returned decision. This CLI is not a process supervisor, secure append-only database, lock manager, token meter or authorization to merge.

## Policy and journal

Policy v1 has a tasks object indexed by task ID. Each task specifies depends_on (array of existing task IDs), contract_sha256 (approved contract pin), max_attempts, max_elapsed_ms, max_same_failure and max_no_progress (positive integers). Choose limits proportionate to risk; preserve stricter project rules. Typical conservative starting limits are 3 attempts, 2 repeated failures and 2 attempts without progress; elapsed budget is project-specific.

Journal v1 contains policy_sha256 and events. Each event has a contiguous one-based seq, task, event and cumulative per-task elapsed_ms. A trusted monotonic clock/accounting source supplies elapsed values across sessions; the agent may not reset them. The trusted caller supplies the exact journal digest and owns durable storage, concurrency/leases, crash-safe append and checkpointing. A stale journal digest from the builder is not proof of freshness.

Transitions:
- start: planned/retry -> implementing, only after all dependencies are verified; consumes one attempt.
- submit: implementing -> verifying, with full candidate Git commit.
- failure: verifying -> retry/blocked, with matching candidate, normalized SHA-256 failure fingerprint and boolean progress/regression observations. Repeated failures, no progress, regression or exhausted budget block.
- verified: verifying -> verified, with matching candidate, approved contract digest and trusted receipt digest. Append ONLY after independently validating all applicable evidence, runtime and review gates. The replay checker checks references and transitions, not receipt contents.
- tick: account for elapsed time while implementing/verifying/retrying.
- block: record a specific blocker reason.

Elapsed budget exhaustion blocks any further promotion. Verified and blocked tasks are terminal in this journal. Recovery needs a separately approved policy/journal revision preserving the old evidence; no silent reset. A newly changed candidate requires a new verification cycle. Reject dependency cycles, sequence gaps, stale candidates, decreasing elapsed counters, or invalid events.

## Run

```sh
python3 scripts/validate_task_state.py \
  --policy-path /trusted/policy.json --policy-sha256 "$POLICY_SHA256" \
  --journal-path /trusted/journal.json --journal-sha256 "$JOURNAL_SHA256"
```

Exit 0 means the journal is structurally valid and has no blocked task (not necessarily complete); exit 1 means blocked/invalid. Output gives each task's actual derived status. The orchestrator must stop dependent work on blockers and enforce time/process/resource limits externally. This component cannot terminate a running host process or measure model tokens. The 128-task and 4096-event bounds limit replay size; the shared JSON reader caps each input at 4 MiB. Invalid transitions are rejected even at the elapsed deadline; an otherwise valid verification at the deadline is blocked and its receipt pin is cleared. Independent deployment and behavioral evaluation remain pending.
