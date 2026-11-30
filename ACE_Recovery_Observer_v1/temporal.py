"""Synthetic-only temporal context; trusted caller simulation, not production auth."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from math import isfinite
from hashlib import sha256
from registry import canonical
import re

UNITS={'weight':'kg','fluid_intake':'mL','lab_fixture':'unitless'}
def digest(x): return sha256(canonical(x)).hexdigest()
def instant(s):
    d=datetime.fromisoformat(s)
    if d.tzinfo is None: raise ValueError('timezone required')
    return d.astimezone(timezone.utc)
@dataclass(frozen=True)
class Grant:
    actor:str; tenant:str; patient:str; expires:str
@dataclass(frozen=True)
class Observation:
    id:str; tenant:str; patient:str; metric:str; value:float; unit:str; observed_at:str; source:str; synthetic:bool=True
class Memory:
    def __init__(self,graph,grants):
        self.graph=graph; self.grants=dict(grants); self.records={}; self.events=set(); self.revoked=set()
    def authorize(self,token,tenant,patient,now):
        g=self.grants.get(token)
        if not g or token in self.revoked or (g.tenant,g.patient)!=(tenant,patient) or not patient.startswith('SYN-') or instant(now)>=instant(g.expires): raise PermissionError('scope')
    def add(self,token,o,now):
        self.authorize(token,o.tenant,o.patient,now)
        if o.synthetic is not True or not re.fullmatch(r'OBS-[0-9]+',o.id) or o.source not in {'fixture-device','fixture-manual'}: raise ValueError('fixture only')
        if o.metric not in UNITS or UNITS[o.metric]!=o.unit or type(o.value) not in (int,float) or not isfinite(o.value) or o.value<0: raise ValueError('value/unit')
        t=instant(o.observed_at)
        if t>instant(now): raise ValueError('future')
        key=(o.tenant,o.patient,o.id); event=(o.tenant,o.patient,o.metric,t,o.source)
        if key in self.records or event in self.events: raise ValueError('duplicate')
        self.records[key]=o; self.events.add(event)
    def snapshot(self,token,tenant,patient,now,subject,scope='adult',jurisdiction='MY'):
        self.authorize(token,tenant,patient,now)
        q=self.graph.query(subject,scope,jurisdiction,instant(now).date(),True)
        if q['status']!='ALLOW_SYNTHETIC_ONLY': return {'status':q['status']}
        rows=sorted((o for o in self.records.values() if (o.tenant,o.patient)==(tenant,patient) and instant(o.observed_at)<=instant(now)),key=lambda o:(instant(o.observed_at),o.id))
        trends={}
        for metric in UNITS:
            series=[o for o in rows if o.metric==metric]; days={instant(o.observed_at).date() for o in series}
            trends[metric]={'count':len(series),'delta':series[-1].value-series[0].value if len(series)>1 else None,'missing_days_between_observations':(max(days)-min(days)).days+1-len(days) if days else None}
        payload={'schema_version':1,'tenant':tenant,'patient':patient,'as_of':instant(now).isoformat(),'observations':[asdict(o) for o in rows],'trends':trends,'evidence':q['edges'],'synthetic':True}
        return {'status':'ALLOW_SYNTHETIC_ONLY','payload':payload,'digest':digest(payload)}
