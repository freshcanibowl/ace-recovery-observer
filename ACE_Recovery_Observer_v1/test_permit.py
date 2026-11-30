import unittest
import test_authority
class PermitTests(unittest.TestCase):
 def setUp(self):
  self.f=test_authority.AuthorityTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups); self.f.boot()
 def test_single_use(self):
  f=self.f; p,s=f.f.f.req(); state=f.a.reserve('fixture',''); permit=f.g.permit(p,s,state); self.assertTrue(permit(p,s)); self.assertFalse(permit(p,s))
 def test_payload_binding(self):
  f=self.f; p,s=f.f.f.req(); state=f.a.reserve('fixture',''); permit=f.g.permit(p,s,state); p['id']='changed'; self.assertFalse(permit(p,s))
 def test_revoked_permit(self):
  f=self.f; p,s=f.f.f.req(); state=f.a.reserve('fixture',''); permit=f.g.permit(p,s,state); d=f.f.a.mac('revoked','token'); f.a.revoke('fixture',d,f.proofs(['revoke','fixture',d])); self.assertFalse(permit(p,s))
 def test_direct_without_reservation(self):
  f=self.f; self.assertEqual(f.f.a.call(*f.f.f.req())['status'],'DENY')
