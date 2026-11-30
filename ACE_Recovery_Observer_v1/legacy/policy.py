"""Synthetic-only prototype; no clinical recommendations."""
def evaluate(r):
    if r.get('synthetic') is not True: return 'DENY_REAL_DATA'
    if r.get('action') not in {'record_observation','retrieve_evidence'}: return 'DENY_ACTION'
    if r.get('authorized') is not True: return 'DENY_AUTH'
    if r.get('action') == 'retrieve_evidence' and r.get('evidence_status') != 'reviewed': return 'DENY_EVIDENCE'
    return 'ALLOW_SYNTHETIC_ONLY'
