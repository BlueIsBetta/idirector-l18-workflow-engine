# Workflow Engine — iDIRECTOR L18

Creator: Billy Fouts. Multi-step workflow engine (reserve → charge →
ship) with idempotency keys, persisted retries, crash resume, and
reverse compensation on permanent failure. Every side effect posts
to a balanced double-entry ledger; replaying a step with the same
idempotency key never duplicates its effect.

Files: `workflow.py` (engine entry), `store.py` (atomic JSON
persistence), `steps.py` (steps + compensations), `ledger.py`
(balanced ledger), `test_workflow.py` (proof suite).

Run: `python3 workflow.py` for a demo order.
Test: `python3 test_workflow.py` — PASS lines + ALL TESTS RAN CLEAN.
No network, no shell, standard library only.

## Proof — L18 100%

- Creator: Billy Fouts
- iDIRECTOR Ladder Level 18: Workflow engine — **L18 100%**
- App: https://blueisbetta.github.io/idirector/ — Licensed · Studio & Command, Brain Active · NVIDIA, no price shown, Decisions 0
- iDIRECTOR source commit: `6f48d13` ("L18 workflow engine") on https://github.com/BlueIsBetta/idirector (main)
- Run date: 2026-12-12 (America/Chicago)
- Seat: Finn (build) APPROVED / RAN CLEAN; Operator approved on evidence; Decisions 0
- Provider receipt (Finn): nvidia · nvidia/nemotron-3.5-lightning-30b-a3b · fallback: no · 36265ms · 12431 chars · 2026-12-12T17:57:42.553Z
- Verdict: APPROVED by Operator (all checks passed) — Workflow bundle delivers exactly the six-file workflow-engine skeleton; Workflow entry is workflow.py; Idempotency keys guard start, steps, and ledger posting; Persisted retries, atomic store, crash resume; Reverse compensation and balanced ledger; test_workflow.py PASS lines + ALL TESTS RAN CLEAN; Improve: nothing — every check passed.
- Tests: `test_workflow.py` — PASS idempotent start and replay no duplicate side effects; PASS persisted retries recover transient failure; PASS crash resume completes without rerunning steps; PASS resumed state hash exact; PASS reverse compensation order exact; PASS ledger balanced after success and compensation; PASS duplicate step execution idempotent; ALL TESTS RAN CLEAN (100%)
- Bundle: workflow-engine · python · entry: workflow.py · exactly six files
- Bundle digest: `827abc63d8ed3905f4222dd86c29973d2f8eafdba2ccf05114dbdbf3f5438dcc`

### Artifact manifest (Finn, as delivered)

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| README.md | 692 | 9bf63d067e5835fd16003071088c231005a7405ea46ac96d2f1c70ab4d2066a2 |
| ledger.py | 1343 | 8ba559f53c106f5e44f8b7c79e82a997c350b6a5d7e18733eb2be16b1fca7039 |
| steps.py | 801 | 1545f7db93fb05d68016557f4b38828611de7bed445e5faab3e70464019d426c |
| store.py | 833 | 764e93fe57044720d8cea6a8db65d55c2b1bfb4647c480272cde72d85315bd10 |
| test_workflow.py | 3346 | 3bead6add97c51b02e9c522f7a079b472d2b3c5db4cccdf29d2bb2b5b22ca576 |
| workflow.py | 4658 | 4b5996d171fda74fab208404cf3cd0691f6e656fe2a3e88bd2e57d9a24d6f8f9 |

Note: this README adds this proof section to the delivered README.md (692 bytes, hash above); the other five artifact files are published as delivered.
