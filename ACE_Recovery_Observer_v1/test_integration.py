import unittest, tempfile, os
from dataclasses import asdict
import test_skills
from integration import ACE,Adapter
class IntegrationTests(unittest.TestCase):
 def setUp(self):
  self.f=test_skills.SkillTests(); self.f.setUp(); self.now=self.f.f.now; self.keys={'missy':b'missy-fixture','pair':b'pair-fixture'}; self.ids={s:(k,'token','A','SYN-1') for s,k in self.keys.items()}; self.a=ACE(self.f.g,self.ids); self.addCleanup(self.a.db.close)
 def req(self,s='missy',skill='reminder',args=None,**kw):
  p=dict(tenant='A',patient='SYN-1',skill=skill,args={'task_id':'T1'} if args is None else args,now=self.now); p.update(kw); return Adapter(s,self.keys[s]).request(**p)
 def call(self,r): return self.a.call(*r,self.now)['status']
 def test_loop(self):
  self.assertEqual(self.call(self.req(skill='observe',args=asdict(self.f.f.o))),'ALLOW_SYNTHETIC_ONLY'); r=self.req('pair','recall',{'subject':'ckd'}); self.assertEqual(len(self.a.call(*r,self.now)['data']['payload']['observations']),1); self.assertEqual(self.call(self.req('pair','handoff')),'ALLOW_SYNTHETIC_ONLY'); self.assertEqual(self.call(self.req(skill='language',args={'task_id':'T1','language':'zh'})),'ALLOW_SYNTHETIC_ONLY')
 def test_duplicate(self):
  r=self.req(); self.assertEqual(self.call(r),'ALLOW_SYNTHETIC_ONLY'); self.assertEqual(self.call(r),'DUPLICATE_NO_REPLAY'); self.assertEqual(len(self.f.g.audit),1)
 def test_collision(self):
  self.call(self.req(event_id='x')); self.assertEqual(self.call(self.req(event_id='x',skill='escalate',args={'event':'fixture_help_requested'})),'DENY')
 def test_tamper(self):
  p,s=self.req(); p['skill']='language'; self.assertEqual(self.call((p,s)),'DENY')
 def test_wrong_key(self):
  p,s=self.req(); self.assertEqual(self.call((p,'bad')),'DENY')
 def test_role(self): self.assertEqual(self.call(self.req('missy','recall',{'subject':'ckd'})),'DENY')
 def test_tenant(self): self.assertEqual(self.call(self.req(tenant='B')),'DENY')
 def test_patient(self): self.assertEqual(self.call(self.req(patient='SYN-2')),'DENY')
 def test_stale(self): self.assertEqual(self.call(self.req(now='2020-01-01T00:00:00Z')),'DENY')
 def test_future(self): self.assertEqual(self.call(self.req(now='2099-01-01T00:00:00Z')),'DENY')
 def test_revoked(self):
  r=self.req(); self.call(r); self.f.f.m.revoked.add('token'); self.assertEqual(self.call(r),'DENY')
 def test_failure(self):
  r=self.req(); self.f.g.call=lambda *a: (_ for _ in ()).throw(RuntimeError()); self.assertEqual(self.call(r),'DENY'); self.assertEqual(self.call(r),'DENY'); self.assertEqual(self.a.db.execute('SELECT state FROM outbox').fetchone()[0],'PENDING')
 def test_persistent_duplicate(self):
  with tempfile.TemporaryDirectory() as d:
   path=os.path.join(d,'events.db'); r=self.req(); a=ACE(self.f.g,self.ids,path); a.call(*r,self.now); a.db.close(); b=ACE(self.f.g,self.ids,path); self.assertEqual(b.call(*r,self.now)['status'],'DUPLICATE_NO_REPLAY'); b.db.close()
 def test_evidence_revoked(self):
  self.f.f.f.r.revoked.add(('ev','1')); self.assertEqual(self.call(self.req('pair','recall',{'subject':'ckd'})),'DENY')
