"""Local synthetic service adapters. No network or production credentials."""
import sqlite3, json, hmac, hashlib, uuid
from temporal import instant, digest
from registry import canonical
ROLES={'missy':{'observe','language','reminder','escalate'},'pair':{'recall','explain','handoff','consent'}}
class Adapter:
    def __init__(self,service,key): self.service,self.key=service,key
    def request(self,tenant,patient,skill,args,now,event_id=None):
        p=dict(service=self.service,tenant=tenant,patient=patient,skill=skill,args=args,issued=now,id=event_id or uuid.uuid4().hex,synthetic=True)
        return p,hmac.new(self.key,canonical(p),hashlib.sha256).hexdigest()
class ACE:
    def __init__(self,gateway,identities,path=':memory:'):
        self.gateway,self.identities=gateway,dict(identities)
        self.security_audit=[]
        self.highwater=None
        self.expected_actor={service: "fixture" for service in identities}
        self.seen=set()
        self.db=sqlite3.connect(path)
        self.db.execute('CREATE TABLE IF NOT EXISTS outbox(service TEXT,id TEXT,hash TEXT,state TEXT, result TEXT, PRIMARY KEY(service,id))')
    def call(self,p,sig,now):
        result=self._call(p,sig,now)
        self.security_audit.append({'status':result['status']})
        if result['status']=='DENY':
            self.gateway.audit.append({'sequence':len(self.gateway.audit)+1,'skill':'gateway','status':'DENY'})
        return result
    def _call(self,p,sig,now):
        deny={'status':'DENY'}
        try:
            current=instant(now)
            if self.highwater is not None and current<self.highwater: return deny
            self.highwater=current
            if set(p)!={'service','tenant','patient','skill','args','issued','id','synthetic'} or p['synthetic'] is not True: return deny
            service=p['service']; key,token,tenant,patient=self.identities[service]
            if not hmac.compare_digest(sig,hmac.new(key,canonical(p),hashlib.sha256).hexdigest()): return deny
            if (tenant,patient)!=(p['tenant'],p['patient']) or p['skill'] not in ROLES[service]: return deny
            if not isinstance(p['id'],str) or not 1<=len(p['id'])<=80 or not 0<=(instant(now)-instant(p['issued'])).total_seconds()<=60: return deny
            self.gateway.memory.authorize(token,tenant,patient,now)
            if self.gateway.memory.grants[token].actor!=self.expected_actor[service]: return deny
            fingerprint=digest(p)
            with self.db:
                old=self.db.execute('SELECT hash,state FROM outbox WHERE service=? AND id=?',(service,p['id'])).fetchone()
                if (service,p['id']) in self.seen and not old: return deny
                if old: return {'status':'DUPLICATE_NO_REPLAY'} if old==(fingerprint,'DONE') else deny
                self.db.execute('INSERT INTO outbox VALUES(?,?,?,?,?)',(service,p['id'],fingerprint,'PENDING',None))
            self.seen.add((service,p['id']))
            # Deliberately fail closed on ambiguous crash: no automatic re-execution.
            result=self.gateway.call(token,tenant,patient,now,p['skill'],p['args'],True)
            with self.db: self.db.execute('UPDATE outbox SET state=?,result=? WHERE service=? AND id=?',('DONE',json.dumps({'status':result['status']}),service,p['id']))
            return result
        except Exception: return deny
