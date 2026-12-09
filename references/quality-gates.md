# Structural quality gate

The optional Python validator checks a compact JSON declaration against the rules below. The Markdown verification record remains canonical for actual evidence. The validator has no network access, executes no product commands, reads no linked artifacts, and cannot authenticate reviewer identities. A successful exit means structural consistency only. Use it alongside actual checks, not as a substitute.

## Record format

```json
{
  "mode": "standard",
  "artifact_id": "example-build-sha256",
  "builder": "example-builder",
  "required_reviews": [],
  "criteria": [
    {"id": "C01", "artifact_id": "example-build-sha256", "required": true, "status": "passed", "expected": "Expected behavior", "observed": "Illustrative observation", "evidence": ["verification.md#c01"]}
  ],
  "reviews": [],
  "findings": []
}
```

This is illustrative, not real proof. Use the actual commit plus worktree/build digest as needed. Criteria statuses are passed, failed, unverified. Each criterion must identify the current artifact. Every criterion has nonempty expected and observed text; passed criteria require evidence references. At least one criterion must be required; every required criterion must pass. Optional failed/unverified criteria remain visible in the canonical record.

Review entries: kind (artifact, technical, human), artifact_id, status (approved, rejected, unverified), reviewer, independent (boolean), evidence (list). Strict automatically requires artifact and technical review; project-mandated reviews must be declared in required_reviews. All supplied review entries must refer to the current artifact; required reviews must be approved, independent, and have evidence. Every declared approval must identify a reviewer other than the declared builder. An explicit rejected review blocks even when optional. An optional unverified review remains a limitation. No self-review should be labeled independent.

Finding entries: id, severity (critical, moderate, minor, informational), status (open, fixed, deferred), evidence (list), disposition (nonempty text for fixed or deferred). Fixed findings require a matching artifact_id and rerun_evidence list. All findings require a final disposition; minor and informational findings may be deferred with rationale. Critical/moderate findings must be fixed, never deferred. Minor and informational findings must have a recorded disposition; minor findings can be deferred with rationale.

The tool exits 0 for structural pass, 1 for blocked/inconsistent records, and 2 for unreadable or invalid JSON. It cannot know whether required criteria or project policies were omitted; review contract coverage independently. Retest after artifact changes; do not reuse stale evidence. Never include private data in records intended for publication.

## Optional hardened checks

Use [trusted verification](trusted-verification.md) to compare against an externally pinned contract and receipt and verify protected Git oracle trees and evidence bytes. The structural CLI remains backward-compatible. Neither CLI authenticates a self-issued receipt or proves runtime behavior.

Criterion and finding IDs must be nonempty and free of leading/trailing whitespace. Duplicate declared required review kinds are rejected, consistent with the hardened contract gate.
