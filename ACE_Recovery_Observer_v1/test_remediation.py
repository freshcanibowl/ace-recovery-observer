import unittest
import test_integration
from temporal import Grant
class Remediation(unittest.TestCase):
 def setUp(self):
  self.f=test_integration.IntegrationTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups)
 def test_audit_no_payload(self):
  p,s=self.f.req(); self.f.a.call(p,'bad',self.f.now); self.assertEqual(self.f.a.security_audit,[{'status':'DENY'}])
 def test_actor_pair(self):
  self.f.f.f.m.grants['token']=Grant('wrong','A','SYN-1','2026-12-01T00:00:00Z'); self.assertEqual(self.f.call(self.f.req('pair','consent',{})),'DENY')
 def test_deleted_pending(self):
  r=self.f.req(); self.f.f.g.call=lambda *a: (_ for _ in ()).throw(RuntimeError()); self.assertEqual(self.f.call(r),'DENY'); self.f.a.db.execute('DELETE FROM outbox'); self.f.a.db.commit(); self.assertEqual(self.f.call(r),'DENY')
 def test_equal_clock(self):
  self.assertEqual(self.f.call(self.f.req()),'ALLOW_SYNTHETIC_ONLY'); self.assertEqual(self.f.call(self.f.req()),'ALLOW_SYNTHETIC_ONLY')
