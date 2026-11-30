"""Synthetic local trust witness; not an independent production trust domain."""
import sqlite3, hmac, hashlib, json, os
from integration import ACE
from temporal import instant
from registry import canonical
class PersistentACE(ACE):
    def __init__(self,gateway,identities,path,anchor_path,key,clock,actors):
        witness_path=str(anchor_path)+'.witness'
        fresh=not any(os.path.exists(x) for x in (path,anchor_path,witness_path))
        self.invalid=not fresh and not all(os.path.exists(x) for x in (path,anchor_path,witness_path))
        super().__init__(gateway,identities,path)
        self.anchor=sqlite3.connect(anchor_path,timeout=10)
        self.anchor.execute('CREATE TABLE IF NOT EXISTS journal(seq INTEGER PRIMARY KEY, body TEXT, mac TEXT)')
        self.anchor.commit(); self.key=key; self.clock=clock; self.expected_actor=dict(actors)
        self.witness=sqlite3.connect(witness_path,timeout=10)
        self.witness.execute('CREATE TABLE IF NOT EXISTS witness(id INTEGER PRIMARY KEY, body TEXT, mac TEXT)')
        if fresh: self.save_witness({'head':'','quarantine':False,'revoked':[]})
        self.witness.commit()
    def mac(self,prev,body):
        return hmac.new(self.key,canonical([prev,body]),hashlib.sha256).hexdigest()
    def load_witness(self):
        row=self.witness.execute('SELECT body,mac FROM witness WHERE id=1').fetchone()
        if not row: raise ValueError('missing witness')
        data=json.loads(row[0])
        if not hmac.compare_digest(row[1],self.mac('witness',data)): raise ValueError('witness integrity')
        return data
    def save_witness(self,data):
        with self.witness:
            self.witness.execute('INSERT OR REPLACE INTO witness VALUES(1,?,?)',(json.dumps(data),self.mac('witness',data)))
    def snapshot(self):
        return [list(r) for r in self.db.execute('SELECT service,id,hash,state,result FROM outbox ORDER BY service,id')]
    def read(self):
        prev=''; last=None
        for seq,body,mac in self.anchor.execute('SELECT seq,body,mac FROM journal ORDER BY seq'):
            data=json.loads(body)
            if data['seq']!=seq or not hmac.compare_digest(mac,self.mac(prev,data)): raise ValueError('anchor integrity')
            prev=mac; last=data
        return prev,last
    def append(self,prev,last,now,status,rows):
        data=dict(seq=1 if last is None else last['seq']+1,time=now,status=status,rows=rows)
        head=self.mac(prev,data); w=self.load_witness()
        if w['head']!=prev or w['quarantine']: raise ValueError('witness mismatch')
        self.anchor.execute('INSERT INTO journal VALUES(?,?,?)',(data['seq'],json.dumps(data),head))
        w['head']=head; self.save_witness(w)
    def call(self,p,sig,now=None,permit=None):
        try:
            if getattr(self,'authority_required',False) and (permit is None or not permit(p,sig)): return {'status':'DENY'}
            self.anchor.execute('BEGIN IMMEDIATE')
            w=self.load_witness(); prev,last=self.read(); current=instant(self.clock()).isoformat(); rows=self.snapshot()
            if self.invalid or w['quarantine'] or w['head']!=prev or (last and rows!=last['rows']) or (last is None and rows):
                w['quarantine']=True; self.save_witness(w); raise ValueError('quarantine')
            if last and last['status']=='INTENT': raise ValueError('ambiguous execution')
            if last and instant(current)<instant(last['time']): raise ValueError('clock rollback')
            # Store only digests of revoked fixture tokens; no raw tokens in witness.
            revoked=set(w['revoked'])|{self.mac('revoked',t) for t in self.gateway.memory.revoked}
            w['revoked']=sorted(revoked); self.save_witness(w)
            for t in self.gateway.memory.grants:
                if self.mac('revoked',t) in revoked: self.gateway.memory.revoked.add(t)
            self.append(prev,last,current,'INTENT',rows); self.anchor.commit()
            self.anchor.execute('BEGIN IMMEDIATE')
            prev,last=self.read(); w=self.load_witness()
            if w['quarantine'] or w['head']!=prev: raise ValueError('quarantine')
            result=super().call(p,sig,current)
            self.append(prev,last,current,result['status'],self.snapshot()); self.anchor.commit()
            return result
        except Exception:
            self.anchor.rollback(); return {'status':'DENY'}
    def close(self): self.db.close(); self.anchor.close(); self.witness.close()
