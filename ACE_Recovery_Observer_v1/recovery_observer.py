"""Read-only observation of trusted synthetic objects, never recovery approval."""
import hashlib
from registry import canonical

def fingerprint(value):
    return hashlib.sha256(canonical(value)).hexdigest()

def inspect_pending(local, authority, identity):
    report = {"schema": "ace.synthetic-recovery-observation/1",
              "classification": "HOLD_UNVERIFIED",
              "recovery_authorized": False, "replay_authorized": False,
              "release_gate": "NO_GO", "coherent_cross_database_snapshot": False,
              "quiescent_copy_required_for_manual_review": True}
    try:
        before = authority.get(identity)
        head, last = local.read()
        witness = local.load_witness()
        rows = local.snapshot()
        after = authority.get(identity)
        report["observed_snapshot_sha256"] = fingerprint(
            [before, head, last, witness, rows, after])
        if before != after:
            report["classification"] = "HOLD_AUTHORITY_CHANGED"
        elif (getattr(local, "invalid", True) or witness["quarantine"]
              or witness["head"] != head
              or (last is None and rows)
              or (last is not None and last["rows"] != rows)):
            report["classification"] = "HOLD_INCONSISTENT_OR_QUARANTINED"
        elif before["pending"] is True:
            if last is None:
                report["classification"] = "HOLD_PENDING_WITHOUT_LOCAL_JOURNAL"
            elif last["status"] == "INTENT" or any(r[3] != "DONE" for r in rows):
                report["classification"] = "HOLD_AMBIGUOUS_LOCAL_ACTION"
            elif last["status"] == "ALLOW_SYNTHETIC_ONLY" and rows:
                report["classification"] = "OBSERVED_LOCAL_COMPLETION_HOLD"
            else:
                report["classification"] = "HOLD_OTHER_PENDING_STATE"
        elif before["pending"] is False and before["head"] == head:
            report["classification"] = "OBSERVED_IDLE_NOT_RECOVERY_APPROVAL"
        else:
            report["classification"] = "HOLD_INCONSISTENT_OR_QUARANTINED"
    except Exception as exc:
        report["classification"] = "HOLD_READ_OR_INTEGRITY_ERROR"
        report["error_type"] = type(exc).__name__
    return report
