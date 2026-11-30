"""Synthetic graph only. No clinical inference or production identity."""
from dataclasses import dataclass, asdict
from registry import canonical
import hashlib,json

@dataclass(frozen=True)
class Entity:
    id: str
    kind: str
    label: str

@dataclass(frozen=True)
class Edge:
    id: str
    version: str
    subject: str
    predicate: str
    object: str
    polarity: bool
    evidence_id: str
    evidence_version: str
    scope: str='adult'
    jurisdiction: str='MY'
    def claim(self):
        # Exact claim binding, independent of evidence identifier.
        d=asdict(self); del d['evidence_id']; del d['evidence_version']
        return canonical(d).decode()

class Graph:
    allowed={('condition','observed_with','observation'),('observation','documented_in','workflow')}
    def __init__(self,registry):
        self.registry=registry; self.entities={}; self.edges={}; self.reviews={}; self.active={}
    def add_entity(self,e):
        if not isinstance(e,Entity) or not e.id or not e.label or e.kind not in {'condition','observation','workflow'} or e.id in self.entities: raise ValueError('entity')
        self.entities[e.id]=e
    def add_edge(self,e,review,today):
        k=(e.id,e.version)
        if k in self.edges or not e.id or not e.version or type(e.polarity) is not bool: raise ValueError('edge')
        if e.subject not in self.entities or e.object not in self.entities: raise ValueError('endpoint')
        if (self.entities[e.subject].kind,e.predicate,self.entities[e.object].kind) not in self.allowed: raise ValueError('predicate')
        if self._check(e,review,today,e.scope,e.jurisdiction)!='ALLOW_SYNTHETIC_ONLY': raise ValueError('evidence')
        if e.id in self.active: raise ValueError('explicit retirement required; use new edge id')
        self.edges[k]=e; self.reviews[k]=json.loads(json.dumps(review)); self.active[e.id]=k
    def _check(self,e,review,today,scope,jurisdiction):
        ev=self.registry.records.get((e.evidence_id,e.evidence_version))
        if ev is None or ev.content!=e.claim(): return 'DENY_BINDING'
        if (scope,jurisdiction)!=(e.scope,e.jurisdiction): return 'DENY_SCOPE'
        return self.registry.check(ev,review,scope,jurisdiction,today)
    def query(self,subject,scope,jurisdiction,today,synthetic,purpose='synthetic_research'):
        if synthetic is not True or purpose!='synthetic_research': return {'status':'DENY_DATA','edges':[]}
        if subject not in self.entities: return {'status':'DENY_ENTITY','edges':[]}
        candidates=[self.edges[k] for k in self.active.values() if self.edges[k].subject==subject and (self.edges[k].scope,self.edges[k].jurisdiction)==(scope,jurisdiction)]
        # Conservative: conflicting active claims block even if one review expired.
        signs={}
        for e in candidates:
            key=(e.subject,e.predicate,e.object); signs.setdefault(key,set()).add(e.polarity)
        if any(len(s)>1 for s in signs.values()): return {'status':'DENY_CONFLICT','edges':[]}
        out=[]
        for e in candidates:
            status=self._check(e,self.reviews[(e.id,e.version)],today,scope,jurisdiction)
            if status!='ALLOW_SYNTHETIC_ONLY': return {'status':status,'edges':[]}
            ev=self.registry.records[(e.evidence_id,e.evidence_version)]
            out.append({'edge':asdict(e),'evidence_digest':ev.digest(),'locator':ev.locator})
        return {'status':'ALLOW_SYNTHETIC_ONLY' if out else 'NO_EVIDENCE','edges':out}
