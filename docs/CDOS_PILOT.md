# CDOS consumer pilot — read-only verification audit

Scope: ROM-free save interoperability evidence only. No writes, lease acquisition, new workflow run, game build, release or product change authorized or performed during this audit. Source: Neguchads/cdos-nintendods-recomp development at 835b47691271e4245f7cc8284913066aeb25a475 (observed on 2026-12-09). Existing CI ran on 2026-12-02, not a newly executed check. The repository's AGENTS.md requires shared lease/CAS and deterministic engine verification for gated writes; do not introduce a competing state system.

## Acceptance contract and observed evidence

Target: Python 3.12 tools on Linux and Windows using synthetic EEPROM fixtures; no proprietary saves or ROMs. Non-goals: actual prior-release gameplay save migration, native Windows runtime, visual quality and release approval. Ordered priorities: byte integrity, backup preservation, invalid input rejection, diagnostics.

| ID | Expected | Existing exact-head CI evidence |
| --- | --- | --- |
| C01 | Raw SAV → DSV → raw SAV preserves synthetic EEPROM bytes | test_raw_sav_inspect_and_dsv_round_trip passed on both OS |
| C02 | Existing destination is backed up on import | test_import_creates_backup_of_existing_save passed on both |
| C03 | Invalid cookie and size rejected | test_rejects_bad_dsv_cookie_and_wrong_sizes passed on both |
| C04 | CLI inspect/export and invalid input report proper status | test_cli_subcommands passed on both |
| C05 | Directory destinations rejected | test_directory_destination_raises_save_interop_error passed on both |
| C06 | A real previous-release save loads and advances gameplay | Unverified; intentionally excluded from this ROM-free audit, required for actual save compatibility claim |

Source: [tests/test_save_interop.py](https://github.com/Neguchads/cdos-nintendods-recomp/blob/835b47691271e4245f7cc8284913066aeb25a475/tests/test_save_interop.py); [exact-head CI](https://github.com/Neguchads/cdos-nintendods-recomp/actions/runs/46992912769). Job 143864450549 (Windows): Ran 88 tests in 3.080s, OK (skipped=6). Job 143864450823 (Ubuntu): Ran 88 tests in 1.400s, OK (skipped=6). All five scoped save tests individually logged ok on both OS. Native source ROM-free and hygiene jobs also succeeded; these are not proof of gameplay. This audit did not rerun or independently protect those tests, issue a trusted receipt, or authenticate reviewer independence.

## Next authorized consumer increment

Use existing CDOS lease, queue and exact-head evidence registry. Establish an owner-approved contract and external trusted pin for a single bounded task, protect tools' acceptance inputs and fixture provenance, run the normal Python test and a separately approved actual prior-release gameplay save check on the owner's supported Windows/hardware environment. Keep human QA mandatory; use sanitized evidence and no proprietary assets in the repository. Record the result in existing CDOS governance, not a duplicate local journal. No deployment or changes were made to CDOS by the read-only audit.
