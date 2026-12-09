# Data-only trusted runner pilot

This reference pilot executes real deterministic exact-byte checks over committed data, without checking out or executing candidate code. It is deliberately not a general build sandbox, an independent service, a reviewer, or a signing authority. Use it to test the receipt lifecycle before introducing a runtime worker.

## Trust and scope

Run a separately installed trusted copy of scripts/run_data_pilot.py and its dependencies from a trusted environment. Use an owner-approved contract pin, a trusted Git installation/object store, and a new output directory outside builder write authority. No environment or credential from the builder may control the verifier. The host must enforce those boundaries; the script does not provision them. Never use the candidate copy as the trusted verifier.

The pilot supports Lite/Standard, required exact-byte criteria only, no mandatory reviews, at most 64 checks and 1 MiB per inspected blob. The contract extends version 1 with data_checks: a mapping from each criterion ID to an object with a portable tracked file path and expected SHA-256 digest. The owner defines the actual acceptance semantics and expected bytes before implementation. The Git baseline must protect the oracle inputs. Strict and mandatory human/technical/artifact review are refused rather than fabricated.

Example extension for C01 (illustrative):
```json
{"data_checks":{"C01":{"path":"fixtures/result.txt","sha256":"<approved 64-character lowercase digest>"}}}
```

Run from the trusted installation:
```sh
python3 scripts/run_data_pilot.py \
  --contract-path /trusted/contract.json \
  --contract-sha256 "$APPROVED_CONTRACT_SHA256" \
  --repo /trusted/repo --candidate "$CANDIDATE_COMMIT" \
  --output /trusted/new-run
```

The pilot derives observations from Git blob bytes, creates a structural record and receipt, and validates them with validate_trusted.py. Output is never overwritten. Only a successful integrity check emits receipt.sha256, the completion marker. A failed check emits BLOCKED and no usable success marker. The trusted caller must transport/pin the receipt digest outside builder authority. A hash computed in a builder-owned process is not proof of provenance. The candidate commit identifies the tested data; it is not a built executable or an attestation of runtime behavior.

## Next boundary

A general runtime adapter requires an independently controlled runner, pinned oracle and execution environment, restricted secrets/network/filesystem, resource budgets, authenticated result transfer, and a separate receipt issuer. Never execute arbitrary candidate commands in the issuer process. The pilot tests the restricted data-only path; it neither deploys nor proves that general boundary. Keep product and agent evaluation pending.
