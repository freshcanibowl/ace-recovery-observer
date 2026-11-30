import hashlib, hmac, json
from datetime import date
from dataclasses import dataclass, asdict

def canonical(x):
    return json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()

@dataclass(frozen=True)
class Evidence:
    id: str
    version: str
    publication: str
    scope: str
    jurisdiction: str
    content: str
    synthetic: bool
    author: str
    locator: str
    def digest(self): return hashlib.sha256(canonical(asdict(self))).hexdigest()

class Registry:
    # Local synthetic test trust store; not clinical identity infrastructure.
    def __init__(self, keys):
        self.keys = dict(keys); self.records = {}; self.revoked = set(); self.conflicts = set()
    def ingest(self, e):
        k=(e.id,e.version)
        if k in self.records or not all((e.id,e.version,e.content,e.locator)): raise ValueError('invalid or duplicate')
        self.records[k]=e
    def check(self, e, review, scope, jurisdiction, today, purpose='synthetic_research'):
        try:
            k=(e.id,e.version)
            if purpose!='synthetic_research' or e.synthetic is not True: return 'DENY_DATA'
            if self.records.get(k)!=e or k in self.revoked: return 'DENY_RECORD'
            if e.id in self.conflicts: return 'DENY_CONFLICT'
            if e.publication!='final': return 'DENY_PUBLICATION'
            if (e.scope,e.jurisdiction)!=(scope,jurisdiction): return 'DENY_SCOPE'
            payload=review['payload']; reviewer=payload['reviewer']
            if reviewer==e.author or reviewer not in self.keys: return 'DENY_REVIEWER'
            if payload['digest']!=e.digest() or payload['decision']!='approve' or payload['purpose']!=purpose: return 'DENY_REVIEW'
            if not date.fromisoformat(payload['issued'])<=today<date.fromisoformat(payload['expires']): return 'DENY_DATE'
            sig=hmac.new(self.keys[reviewer],canonical(payload),hashlib.sha256).hexdigest()
            if not hmac.compare_digest(sig,review['signature']): return 'DENY_SIGNATURE'
            return 'ALLOW_SYNTHETIC_ONLY'
        except (KeyError,TypeError,ValueError,AttributeError): return 'DENY_MALFORMED'
