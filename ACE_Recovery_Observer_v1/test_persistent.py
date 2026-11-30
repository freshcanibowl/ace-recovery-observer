import unittest,tempfile,os
import test_integration
from persistent import PersistentACE
class PersistentTests(unittest.TestCase):
 def setUp(self):
  self.f=test_integration.IntegrationTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups); self.d=tempfile.TemporaryDirectory(); self.addCleanup(self.d.cleanup); self.now=self.f.now; self.a=self.open(); self.addCleanup(lambda:self.a.close())
 def open(self): return PersistentACE(self.f.f.g,self.f.ids,os.path.join(self.d.name,'events'),os.path.join(self.d.name,'anchor'),b'fixture-anchor',lambda:self.now,{'missy':'fixture','pair':'fixture'})
 def call(self,r): return self.a.call(*r)['status']
 def restart(self): self.a.close(); self.a=self.open()
 def test_restart_duplicate(self):
  r=self.f.req(); self.assertEqual(self.call(r),'ALLOW_SYNTHETIC_ONLY'); self.restart(); self.assertEqual(self.call(r),'DUPLICATE_NO_REPLAY')
 def test_restart_delete(self):
  r=self.f.req(); self.call(r); self.a.db.execute('DELETE FROM outbox'); self.a.db.commit(); self.restart(); self.assertEqual(self.call(r),'DENY')
 def test_restart_clock(self):
  self.call(self.f.req()); self.restart(); self.now='2026-11-26T12:00:00Z'; self.assertEqual(self.call(self.f.req()),'DENY')
 def test_audit(self):
  p,s=self.f.req(); self.call((p,'bad')); self.restart(); self.assertEqual(self.a.read()[1]['status'],'DENY')
 def test_anchor_tamper(self):
  self.call(self.f.req()); self.a.anchor.execute("UPDATE journal SET mac='bad'"); self.a.anchor.commit(); self.assertEqual(self.call(self.f.req()),'DENY')
 def test_intent(self):
  self.a.append('',None,self.now,'INTENT',[]); self.a.anchor.commit(); self.restart(); self.assertEqual(self.call(self.f.req()),'DENY')
 def test_actor(self):
  self.a.expected_actor['missy']='other'; self.assertEqual(self.call(self.f.req()),'DENY')
 def test_caller_time_ignored(self):
  self.assertEqual(self.a.call(*self.f.req(),now='2099-01-01T00:00:00Z')['status'],'ALLOW_SYNTHETIC_ONLY')
