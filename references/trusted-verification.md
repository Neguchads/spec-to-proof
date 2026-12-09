# Trusted verification boundary (candidate)

The structural gate remains available for ordinary tasks. This optional hardened gate checks contract traceability, tracked oracle integrity and evidence-byte integrity. It does not execute product tests, prove isolation, authenticate a reviewer, sign artifacts, or decide whether an expected outcome is adequate.

## Trust model

- An authorized owner approves the contract before implementation. A trusted caller pins its exact SHA-256 outside the builder's write authority.
- The contract selects an immutable Git baseline commit and protected files or directory scopes (acceptance tests, fixtures, benchmark scripts, verification configuration and relevant transitive dependencies). Protect the trusted verifier, runner configuration and invocation itself outside the candidate tree.
- The builder may add ordinary tests outside protected scopes. Legitimate oracle changes require separate owner review, a new approved baseline and contract, and reruns. Do not silently weaken a failing test.
- Run product tests in an isolated, unprivileged worker using approved oracle bytes and a fresh candidate checkout. Do not expose secrets, privileged tokens, the protected policy store or the receipt issuer's credentials to candidate code. Never use a privileged pull_request_target workflow to execute untrusted candidate code.
- The trusted runner/reviewer service checks actual commands, exit codes, discovered cases, environment, artifact identity, coverage and reviewer provenance, then records the exact approved result and evidence digests. The receipt and its SHA-256 pin must be issued/stored outside builder authority. A builder-generated receipt and self-selected hash are NOT trusted proof.
- The gate uses a trusted Git installation and object store, clean runner environment, and stable read-only evidence staging directory. Do not execute the candidate's copy of the validator as the independent gate. Git tree comparison checks committed content and modes, not working-tree changes, runtime behavior or dependencies omitted from the contract. Evidence hashes check bytes, not truth; do not allow concurrent writers, hard-link aliases to mutable data, or untrusted archive extraction. A missing trust prerequisite is BLOCKED/unverified.

## Contract v1

Illustrative shape (replace the placeholder commit with a real full Git commit ID):
```json
{
  "version": 1,
  "mode": "standard",
  "baseline_commit": "0123456789abcdef0123456789abcdef01234567",
  "protected_paths": ["tests/acceptance", "benchmarks", ".github/workflows/verify.yml"],
  "required_reviews": ["human"],
  "criteria": [
    {"id": "C01", "required": true, "expected": "Previous release save loads and advances gameplay"}
  ]
}
```

The gate requires exact criterion IDs, required flags and expected strings, and the approved mode; additional review requirements are allowed, removal is not. Strict implies artifact and technical reviews. Reapprove contract changes before continuing, including legitimate escalations. Each protected scope must exist in the baseline and candidate; regular tracked files only. Additions, deletions, renames, mode or content changes within protected scopes block. The candidate must descend from the baseline. Protect all relevant oracle inputs, not only the test directory.

## Receipt v1

The trusted issuer creates the receipt only after independent checks. It binds the candidate commit, contract digest, exact result record digest, verified artifact identity and all referenced evidence files. The following is a shape example, not a real receipt:
```json
{
  "version": 1,
  "candidate_commit": "0123456789abcdef0123456789abcdef01234567",
  "contract_sha256": "<64 lowercase hex characters>",
  "record_sha256": "<64 lowercase hex characters>",
  "artifact_id": "verified-build-identity",
  "evidence": {"run.log": "<64 lowercase hex characters>"}
}
```

The existing structural record is unchanged, except that evidence entries in hardened mode must be portable relative file paths with no fragment or traversal. All criterion/review/finding evidence and rerun references must appear in the receipt, and no extra manifest entries are accepted. Symlinks are rejected; use sanitized ordinary files. Record command, exit code, actual execution, coverage and limitations in the evidence files; the trusted issuer is responsible for checking them.

## Run

From a trusted installed copy, with paths and pins delivered by the trusted caller:
```sh
python3 scripts/validate_trusted.py \
  --contract-path /trusted/contract.json \
  --contract-sha256 "$APPROVED_CONTRACT_SHA256" \
  --receipt-path /trusted/receipt.json \
  --receipt-sha256 "$TRUSTED_RECEIPT_SHA256" \
  --record-path /staged/record.json \
  --evidence-root /staged/evidence \
  --repo /trusted/repo \
  --candidate "$VERIFIED_CANDIDATE_COMMIT"
```

Exit 0 is **integrity pass only**, exit 1 is blocked or unreadable input, and CLI usage errors exit 2. Never equate integrity with actual product verification or merge authorization. Reuse existing project governance; do not install duplicate state systems or modify administrative protections automatically. This repository's CI tests synthetic adversarial fixtures, not deployment of an independent verification service in consumer projects.

## Rollout

Start with an authorized isolated fixture and independently controlled inputs. Test omitted/downgraded criteria, changed oracle trees, stale commits, altered receipts and evidence, missing files and path escapes. Then pilot with the project's protected verifier and actual runtime. Until trusted execution and reviewer provenance exist, report the hardened assurance gate as unverified, even if the CLI succeeds locally.

## Resource limits

The candidate CLI rejects JSON inputs over 4 MiB or 64 nesting levels, non-finite JSON numbers, duplicate keys, invalid Unicode and nonregular/symlink/hard-linked inputs. Git captured output is bounded to 16 MiB per call, with a read timeout; protected scopes are limited to 128 and criteria to 512. Evidence is limited to 256 files, 64 MiB per file and 256 MiB total. Portable paths reject traversal, control characters, reserved Windows names, fragments and case-colliding evidence references. These limits are conservative defaults, not a general sandbox. Trusted staging and host-enforced total CPU, memory, disk and process limits remain mandatory. Larger legitimate workloads require a reviewed policy change, not a silent bypass.

For a controlled host capability experiment, see docs/RUNTIME_PROBE.md in the source repository. It executes a fixed trusted Linux fixture only; do not use it as a general candidate sandbox or independent approval.
