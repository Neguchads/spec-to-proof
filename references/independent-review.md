# Independent review

Separate the builder, blind artifact critic, technical reviewer, and any required human approver. A builder cannot certify its own independence. Use a separate authorized session or agent with a restricted evidence package; if isolation cannot be established, mark the independent review unverified. A second prompt in the same context is not blind review.

## Artifact critic

Provide criterion IDs, expected behavior, tested artifact identity, target environment, and sanitized screenshots, recordings or runtime outputs. Do not provide source code, implementation reasoning, builder verdicts, or irrelevant private data. Ask the critic to report only observable findings, their evidence, affected criteria and coverage gaps; require an explicit verdict (approved, rejected, or unverified). Missing proof is unverified, not passed. Do not ask the critic to infer inaccessible security or correctness properties.

## Technical reviewer

Provide the bounded diff, architecture and applicable project rules. Inspect security, data integrity, compatibility, tests and maintainability as relevant. Record actual scope and independent review status. Artifact critique does not replace technical review, and neither replaces required human QA.

## Findings and disposition

- Critical: prevents the principal outcome, compromises security/integrity or causes serious regression.
- Moderate: materially impairs a required flow, stability, or usability.
- Minor: limited impact; document fix or accepted deferral.
- Informational: suggestion without demonstrated defect.

Each finding has a stable ID, severity, criterion, concrete observation, evidence reference, disposition, and rerun evidence when fixed. Reject or mark unverified when coverage is insufficient. Open critical/moderate findings block completion. Rerun affected checks and obtain fresh approval after changes to the artifact. Do not claim human or independent approval that did not occur.
