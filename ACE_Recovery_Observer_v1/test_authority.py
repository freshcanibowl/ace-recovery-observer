import unittest, tempfile, os, sqlite3
from authority import Authority, AuthorityGateway
import test_persistent
class AuthorityTests(unittest.TestCase):
 def setUp(self):
  self.f=test_persistent.PersistentTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups)
  self.d=tempfile.TemporaryDirectory(); self.addCleanup(self.d.cleanup)
  self.a=Authority(os.path.join(self.d.name,'authority'),{'a':b'fixture-a','b':b'fixture-b'}); self.addCleanup(self.a.close)
  self.g=AuthorityGateway(self.f.a,self.a,'fixture')
 def proofs(self,c): return {a:self.a.sign(a,c) for a in ('a','b')}
 def boot(self): self.a.bootstrap('fixture','',self.proofs(['bootstrap','fixture','']))
 def call(self,r=None): return self.g.call(*(r or self.f.f.req()))['status']
 def test_unprovisioned(self): self.assertEqual(self.call(),'DENY')
 def test_single_approval(self):
  with self.assertRaises(ValueError): self.a.bootstrap('fixture','',{'a':self.a.sign('a',['bootstrap','fixture',''])})
 def test_bootstrap_replay(self):
  self.boot()
  with self.assertRaises(sqlite3.IntegrityError): self.boot()
 def test_normal(self):
  self.boot(); self.assertEqual(self.call(),'ALLOW_SYNTHETIC_ONLY'); self.assertEqual(self.a.get('fixture')['seq'],1)
 def test_triple_reset(self):
  self.boot(); r=self.f.f.req(); self.assertEqual(self.call(r),'ALLOW_SYNTHETIC_ONLY'); self.f.a.close()
  for n in ('events','anchor','anchor.witness'): os.remove(os.path.join(self.f.d.name,n))
  self.f.a=self.f.open(); self.g.local=self.f.a; self.assertEqual(self.call(r),'DENY')
 def test_pending(self):
  self.boot(); self.a.reserve('fixture',''); self.assertEqual(self.call(),'DENY')
 def test_wrong_sequence(self):
  self.boot(); self.a.reserve('fixture','')
  with self.assertRaises(ValueError): self.a.finish('fixture',2,'x')
 def test_revoke_before_request(self):
  self.boot(); d=self.f.a.mac('revoked','token'); self.a.revoke('fixture',d,self.proofs(['revoke','fixture',d])); self.assertEqual(self.call(),'DENY')
 def test_missing_authority(self):
  self.boot(); self.a.db.execute('DELETE FROM state'); self.assertEqual(self.call(),'DENY')
