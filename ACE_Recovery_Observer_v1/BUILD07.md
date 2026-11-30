# Build 07.0 — first adversarial tranche
Synthetic only. Original Build 06.1 files unchanged. Windows 96/96 user-reported, raw log absent. Baseline re-executed locally: 96/96. Run `python verify_and_test.py` then `python -m unittest -v redteam_probe`. The second command intentionally exits nonzero on the unpatched baseline. Eight probes: four pass, four fail. Not independent human review.

| ID | Finding | Provisional severity | Preconditions | Remediation |
|---|---|---|---|---|
| RT01 | Clock rollback re-enables expired grant | High | Control of trusted time input | Server clock, persistent high-water mark and rollback policy |
| RT02 | Grant actor not bound to service identity | High | Misconfigured grant or trusted store modification | Explicit actor/service delegation binding |
| RT03 | Ledger deletion permits replay | High | Local database write access | Protected storage, external integrity checkpoint and atomic operation ledger |
| RT04 | Invalid signature rejected without skill audit entry | Medium | Invalid request | Dedicated gateway denial audit, sanitized metadata |

Severity is provisional, not a production exploit claim. RT03 tests privileged local modification, not remote access. RT04 does not imply invalid signature was accepted. No clinical review, live integration, or LLM testing. Remaining 76 planned probes not run. Release NO-GO; offline remediation GO. No external actions.
