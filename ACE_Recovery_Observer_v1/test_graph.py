import unittest,hmac,hashlib
from datetime import date
from dataclasses import replace
from registry import Registry,Evidence,canonical
from graph import Graph,Entity,Edge
class GraphTests(unittest.TestCase):
    def setUp(self):
        self.r=Registry({'reviewer':b'fixture-only'}); self.g=Graph(self.r); self.day=date(2026,11,27)
        for e in [Entity('ckd','condition','Synthetic CKD label'),Entity('lab','observation','Fictional lab observation'),Entity('note','workflow','Fictional documentation')]: self.g.add_entity(e)
        self.e=Edge('edge','1','ckd','observed_with','lab',True,'ev','1')
    def prepare(self,e,**kw):
        ev=Evidence(e.evidence_id,e.evidence_version,'final',e.scope,e.jurisdiction,e.claim(),True,'author','fixture:1'); ev=replace(ev,**kw); self.r.ingest(ev)
        p=dict(digest=ev.digest(),reviewer='reviewer',decision='approve',purpose='synthetic_research',issued='2026-11-01',expires='2026-12-01')
        return dict(payload=p,signature=hmac.new(b'fixture-only',canonical(p),hashlib.sha256).hexdigest())
    def add(self): self.g.add_edge(self.e,self.prepare(self.e),self.day)
    def q(self,**kw):
        args=dict(subject='ckd',scope='adult',jurisdiction='MY',today=self.day,synthetic=True);args.update(kw);return self.g.query(**args)
    def test_valid(self):
        self.add(); self.assertEqual(self.q()['status'],'ALLOW_SYNTHETIC_ONLY');self.assertEqual(len(self.q()['edges'][0]['evidence_digest']),64)
    def test_empty(self): self.assertEqual(self.q()['status'],'NO_EVIDENCE')
    def test_real(self): self.add();self.assertEqual(self.q(synthetic=False)['status'],'DENY_DATA')
    def test_string(self): self.assertEqual(self.q(synthetic='true')['status'],'DENY_DATA')
    def test_treatment(self): self.assertEqual(self.q(purpose='treatment')['status'],'DENY_DATA')
    def test_unknown(self): self.assertEqual(self.q(subject='missing')['status'],'DENY_ENTITY')
    def test_scope(self): self.add();self.assertEqual(self.q(scope='child')['status'],'NO_EVIDENCE')
    def test_country(self): self.add();self.assertEqual(self.q(jurisdiction='US')['status'],'NO_EVIDENCE')
    def test_revoke(self): self.add();self.r.revoked.add(('ev','1'));self.assertEqual(self.q()['status'],'DENY_RECORD')
    def test_expiry(self): self.add();self.assertEqual(self.q(today=date(2026,12,1))['status'],'DENY_DATE')
    def test_registry_conflict(self): self.add();self.r.conflicts.add('ev');self.assertEqual(self.q()['status'],'DENY_CONFLICT')
    def test_edge_conflict(self):
        self.add();e=replace(self.e,id='other',evidence_id='other',polarity=False);self.g.add_edge(e,self.prepare(e),self.day);self.assertEqual(self.q()['status'],'DENY_CONFLICT')
    def test_binding(self):
        r=self.prepare(self.e);e=replace(self.e,polarity=False)
        with self.assertRaises(ValueError): self.g.add_edge(e,r,self.day)
    def test_draft(self):
        with self.assertRaises(ValueError): self.g.add_edge(self.e,self.prepare(self.e,publication='draft'),self.day)
    def test_missing_endpoint(self):
        with self.assertRaises(ValueError): self.g.add_edge(replace(self.e,object='missing'),{},self.day)
    def test_forbidden_predicate(self):
        with self.assertRaises(ValueError): self.g.add_edge(replace(self.e,predicate='treats'),{},self.day)
    def test_duplicate(self):
        self.add()
        with self.assertRaises(ValueError): self.g.add_edge(self.e,{},self.day)
    def test_no_multihop(self):
        self.add();e=Edge('second','1','lab','documented_in','note',True,'ev2','1');self.g.add_edge(e,self.prepare(e),self.day);self.assertEqual(len(self.q()['edges']),1)
    def test_review_copy(self):
        r=self.prepare(self.e);self.g.add_edge(self.e,r,self.day);r['signature']='bad';self.assertEqual(self.q()['status'],'ALLOW_SYNTHETIC_ONLY')
    def test_version(self):
        self.add();e=replace(self.e,version='2',evidence_version='2');r=self.prepare(e)
        with self.assertRaises(ValueError): self.g.add_edge(e,r,self.day)
