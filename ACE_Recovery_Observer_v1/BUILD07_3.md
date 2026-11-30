# Build 07.3 — Trust boundary probes
Synthetic only. Baseline 116/116; seven new probes: three pass, four fail. No production changes.

Failures: dual ledger/journal reset permits replay; missing anchor with empty ledger silently initializes; integrity mismatch overwrites INTENT latch and later restoration permits execution; clearing volatile revocation simulates loss on restart and permits execution.

Passes: one two-process same-event run permits exactly one execution; abrupt child exit (os._exit(23)) after committed synthetic intent blocks next call; truncating final journal row leaves INTENT and blocks next call. These are narrow cases, not general concurrency, OS kill during actual effect, or rollback protection proofs.

Next: explicit provisioning and independent checkpoint, irreversible quarantine latch, durable revocation, actual crash injection and repeated concurrency. No real patient data, no clinical validation. Release NO_GO.

Run python run_gate.py for baseline, then python -m unittest -v trust_probe (expected four failures on this version). Do not interpret baseline PASS as release approval.
