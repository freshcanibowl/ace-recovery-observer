"""Synthetic authority contract. Separate storage is a simulated trust boundary."""
import sqlite3, hashlib, hmac, json
from registry import canonical
class Authority:
    def __init__(self,path,keys):
        self.db=sqlite3.connect(path,timeout=10,isolation_level=None); self.keys=dict(keys)
        self.db.execute('CREATE TABLE IF NOT EXISTS state(id TEXT PRIMARY KEY, body TEXT)')
        self.db.execute('CREATE TABLE IF NOT EXISTS state_guard(id TEXT PRIMARY KEY, digest TEXT)')
    def close(self): self.db.close()
    def sign(self,actor,command): return hmac.new(self.keys[actor],canonical(command),hashlib.sha256).hexdigest()
    def approved(self,command,proofs):
        return len({a for a,s in proofs.items() if a in self.keys and hmac.compare_digest(s,self.sign(a,command))})>=2
    def get(self,id):
        row=self.db.execute('SELECT body FROM state WHERE id=?',(id,)).fetchone()
        if not row: raise ValueError('unprovisioned')
        body=json.loads(row[0])
        guard=self.db.execute('SELECT digest FROM state_guard WHERE id=?',(id,)).fetchone()
        if not guard or not hmac.compare_digest(guard[0],self.sign(sorted(self.keys)[0],['state',id,body])): raise ValueError('state integrity')
        return body
    def bootstrap(self,id,head,proofs):
        cmd=['bootstrap',id,head]
        if not self.approved(cmd,proofs): raise ValueError('approval')
        body=dict(seq=0,head=head,pending=False,revoked=[])
        self.db.execute('BEGIN IMMEDIATE')
        try:
            self.db.execute('INSERT INTO state VALUES(?,?)',(id,json.dumps(body)))
            self.db.execute('INSERT INTO state_guard VALUES(?,?)',(id,self.sign(sorted(self.keys)[0],['state',id,body])))
            self.db.commit()
        except BaseException: self.db.rollback(); raise
    def change(self,id,fn):
        self.db.execute('BEGIN IMMEDIATE')
        try:
            s=self.get(id); fn(s); self.db.execute('UPDATE state SET body=? WHERE id=?',(json.dumps(s),id)); self.db.execute('UPDATE state_guard SET digest=? WHERE id=?',(self.sign(sorted(self.keys)[0],['state',id,s]),id)); self.db.commit(); return s
        except BaseException: self.db.rollback(); raise
    def reserve(self,id,head):
        def f(s):
            if s['pending'] or s['head']!=head: raise ValueError('blocked')
            s['pending']=True; s['seq']+=1
        return self.change(id,f)
    def finish(self,id,seq,head):
        def f(s):
            if not s['pending'] or s['seq']!=seq: raise ValueError('reservation')
            s['head']=head; s['pending']=False
        return self.change(id,f)
    def revoke(self,id,token_digest,proofs):
        if not self.approved(['revoke',id,token_digest],proofs): raise ValueError('approval')
        def f(s): s['revoked']=sorted(set(s['revoked'])|{token_digest})
        return self.change(id,f)
class AuthorityGateway:
    def __init__(self,local,authority,id): self.local,self.authority,self.id=local,authority,id; self.bind()
    def bind(self):
        self.local.authority_required=True
    def permit(self,p,sig,s):
        from registry import canonical
        import hashlib
        fingerprint=hashlib.sha256(canonical([p,sig])).hexdigest()
        used=False
        def consume(request,signature):
            nonlocal used
            if used: return False
            used=True
            if hashlib.sha256(canonical([request,signature])).hexdigest()!=fingerprint: return False
            current=self.authority.get(self.id)
            if not current['pending'] or current['seq']!=s['seq'] or current['revoked']!=s['revoked']: return False
            token=self.local.identities[request['service']][1]
            return self.local.mac('revoked',token) not in current['revoked']
        return consume
    def call(self,p,sig):
        try:
            self.bind(); head,_=self.local.read(); s=self.authority.reserve(self.id,head)
            for token in self.local.gateway.memory.grants:
                if self.local.mac('revoked',token) in s['revoked']: self.local.gateway.memory.revoked.add(token)
            result=self.local.call(p,sig,permit=self.permit(p,sig,s))
            newhead,last=self.local.read()
            if newhead==head or not last or last['status']=='INTENT' or self.local.load_witness()['quarantine']: return {'status':'DENY'}
            self.authority.finish(self.id,s['seq'],newhead)
            return result
        except Exception: return {'status':'DENY'}
