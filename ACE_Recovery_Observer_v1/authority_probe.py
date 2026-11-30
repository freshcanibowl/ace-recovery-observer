import unittest,json
import test_authority
class AuthorityProbe(unittest.TestCase):
 def setUp(self):
  self.f=test_authority.AuthorityTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups); self.f.boot()
 def test_authority_rollback_revocation(self):
  f=self.f; old=f.a.get('fixture'); d=f.f.a.mac('revoked','token'); f.a.revoke('fixture',d,f.proofs(['revoke','fixture',d])); f.a.db.execute('UPDATE state SET body=? WHERE id=?',(json.dumps(old),'fixture')); self.assertEqual(f.call(),'DENY')
 def test_direct_legacy_bypass(self):
  f=self.f; f.a.reserve('fixture',''); self.assertEqual(f.f.a.call(*f.f.f.req())['status'],'DENY')
 def test_revocation_during_reservation(self):
  f=self.f; original=f.f.a.call
  def wrapped(*args,**kw):
   d=f.f.a.mac('revoked','token'); f.a.revoke('fixture',d,f.proofs(['revoke','fixture',d])); return original(*args,**kw)
  f.f.a.call=wrapped; self.assertEqual(f.call(),'DENY')
