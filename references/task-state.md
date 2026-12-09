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

## Optional standalone POSIX storage adapter

For an owner-controlled local journal only, `scripts/append_task_event.py` appends one event under a nonblocking advisory flock, checks the expected SHA-256 head (CAS), replays the existing and proposed history, and replaces the journal atomically after file fsync, then fsyncs the directory. It never creates the initial journal, does not schedule tasks, and does not authenticate events or receipts. Only the trusted orchestrator may call it; use existing NAVI/Automata storage instead when present. The journal, policy, lock and parent directory must remain outside builder write authority on a local filesystem with reliable POSIX locking and rename semantics. A lock file is not a security boundary. The caller owns initial trusted pins, crash recovery, monotonic accounting and authenticated receipt review. A post-replace fsync error means the result is uncertain: inspect and reconcile the actual trusted head before retry; never silently roll back. The adapter emits derived state and new digest; exit 0 means append completed, not that a task passed. Blocked state is retained. CLI: `python3 scripts/append_task_event.py --policy-path POLICY --policy-sha256 PIN --journal-path JOURNAL --expected-sha256 CURRENT_PIN --event-path EVENT`. Windows or unsupported filesystems must use the existing trusted store. No process termination is performed by this component.

## Receipt-to-journal integration

The optional `scripts/promote_receipt.py` bridge loads externally pinned policy and journal, obtains the contract pin and candidate from the verifying task, validates the pinned receipt against actual evidence files and protected Git oracles, then appends a verified event with CAS. It accounts for bridge elapsed time and persists a blocked outcome if the deadline is reached. It refuses stale or tampered inputs without advancing the journal. The trusted caller must authenticate the issuer, provide accurate cumulative elapsed time and ensure every actual runtime/review requirement is satisfied; integrity alone never establishes these. Raw append remains a trusted low-level API, not a builder-facing promotion endpoint. A receipt check failure leaves the journal unchanged; the trusted supervisor records the actual failure/block and reconciles the head, not a guessed observation. Do not expose either writer to untrusted code. See `--help` for arguments.
