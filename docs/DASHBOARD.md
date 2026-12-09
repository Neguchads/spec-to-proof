# Evidence dashboard maintenance

The root README is the dashboard entry point. Its SVG cards and graph are local, deterministic, dependency-free assets, not third-party telemetry. The source is [status.json](dashboard/status.json). The snapshot is pinned to the tested commit, not the latest branch or release. Update only from actual observed logs; never increment a value because a test was authored.

## Verified milestone history

| Milestone | Passed tests | CI evidence |
| --- | ---: | --- |
| Structural | 15 | [Run 48374289499](https://github.com/Neguchads/spec-to-proof/actions/runs/48374289499) |
| Hardened | 35 | [Run 48377591578](https://github.com/Neguchads/spec-to-proof/actions/runs/48377591578) |
| Data pilot | 45 | [Run 48379043152](https://github.com/Neguchads/spec-to-proof/actions/runs/48379043152) |
| State | 62 | [Run 48379433156](https://github.com/Neguchads/spec-to-proof/actions/runs/48379433156) |
| Input bounds | 76 | [Run 48385009045](https://github.com/Neguchads/spec-to-proof/actions/runs/48385009045) |
| Bootstrap | 82 | [Run 48385930411](https://github.com/Neguchads/spec-to-proof/actions/runs/48385930411) |
| Memory | 93 | [Run 48386332979](https://github.com/Neguchads/spec-to-proof/actions/runs/48386332979) |
| Journal | 102 | [Run 48387288799](https://github.com/Neguchads/spec-to-proof/actions/runs/48387288799) |
| Integration | 109 | [Run 48389195727](https://github.com/Neguchads/spec-to-proof/actions/runs/48389195727) |
| Final | 119 | [Run 48390391209](https://github.com/Neguchads/spec-to-proof/actions/runs/48390391209) |
| Review | 127 | [Run 48396369611](https://github.com/Neguchads/spec-to-proof/actions/runs/48396369611) |

Latest snapshot: `b6dd1444edb154e176a2dc9ca1cae58876c3564b`, job 148633754802, 127 tests in 1.298s, OK. Container/deadline fixture passed separately. Earlier historical failure/recovery is preserved in HANDOFF.md; this graph shows successful milestone snapshots only.

## Meaning of completion

Reference implementation: 16/17, including documented protocols and experimental reference adapters. Controlled release is blocked. This count does not measure code coverage, production reliability, independent review, or agent effectiveness. External qualification remains open for each component's listed gate. No actual comparative agent measurements are available.

## Update procedure

1. Inspect exact revision and actual completed run/job logs. Record observed counts, skips, failures and evidence URLs in status.json, update README snapshot and audit/handoff.
2. Preserve up to 256 historical milestone entries; the chart displays the latest ten and scales its vertical range to the observed counts. Never replace an earlier recorded outcome with an invented one.
3. Run `python3 scripts/render_dashboard.py` to regenerate assets; run `python3 scripts/render_dashboard.py --check` to verify deterministic output. CI checks committed assets without writes.
4. Do not use candidate-controlled dashboard data as approval. Independent reviewers and owner must evaluate the actual gates separately. Do not expose secrets or private logs.

SVG cards use accessible titles and Markdown alt text; links point to local references. A textual audit remains available for clients that do not render images.

## Renderer verification

Dashboard implementation `0115225440ca3eda90ebf6d8f674a666076e5fdb`: [CI](https://github.com/Neguchads/spec-to-proof/actions/runs/48391994777), job 148618084051, reported 119 tests in 1.761s, OK, successful controlled container fixture and `Dashboard: 19 deterministic assets; snapshot is not release approval.` Security and advanced-quality workflows also passed. At that time the dashboard retained its original f701c78 evidence snapshot. The later review increment updates it using observed logs. Actual GitHub UI rendering and independent review remain unverified.
