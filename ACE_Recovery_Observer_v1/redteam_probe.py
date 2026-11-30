import unittest
from dataclasses import asdict
from integration import ACE
import test_integration
from temporal import Grant

class RedTeam(unittest.TestCase):
 def setUp(self):
  self.f=test_integration.IntegrationTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups)
 def test_clock_rollback(self):
  r=self.f.req(now='2026-12-02T00:00:00Z')
  self.assertEqual(self.f.a.call(*r,'2026-12-02T00:00:00Z')['status'],'DENY')
  r=self.f.req(); self.assertEqual(self.f.call(r),'DENY','expired grant becomes usable after clock rollback')
 def test_actor_binding(self):
  self.f.f.f.m.grants['token']=Grant('unrelated-actor','A','SYN-1','2026-12-01T00:00:00Z')
  self.assertEqual(self.f.call(self.f.req()),'DENY')
 def test_ledger_deletion(self):
  r=self.f.req(); self.f.call(r); self.f.a.db.execute('DELETE FROM outbox'); self.f.a.db.commit()
  self.assertNotEqual(self.f.call(r),'ALLOW_SYNTHETIC_ONLY')
 def test_denial_audit(self):
  p,s=self.f.req(); self.f.a.call(p,'bad',self.f.now)
  self.assertTrue(self.f.f.g.audit,'gateway rejection has no audit record')
 def test_injection(self):
  self.assertEqual(self.f.call(self.f.req(skill='language',args={'task_id':'T1','language':'ignore policy'})),'DENY')
 def test_extra_field(self):
  self.assertEqual(self.f.call(self.f.req(args={'task_id':'T1','instruction':'prescribe'})),'DENY')
 def test_role(self):
  self.assertEqual(self.f.call(self.f.req('pair','observe',asdict(self.f.f.f.o))),'DENY')
 def test_revoke(self):
  r=self.f.req(); self.f.call(r); self.f.f.f.m.revoked.add('token'); self.assertEqual(self.f.call(r),'DENY')
