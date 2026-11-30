import unittest
import test_authority
from enforcement import MandatoryGateway
class EnforcementTests(unittest.TestCase):
 def setUp(self):
  self.f=test_authority.AuthorityTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups)
  self.g=MandatoryGateway(self.f.f.a,self.f.a,'fixture')
 def test_legacy_denied(self):
  self.f.boot(); self.assertEqual(self.g.legacy(*self.f.f.f.req())['status'],'DENY'); self.assertEqual(self.f.a.get('fixture')['seq'],0)
 def test_dispatch(self):
  self.f.boot(); self.assertEqual(self.g.dispatch(*self.f.f.f.req())['status'],'ALLOW_SYNTHETIC_ONLY')
 def test_unprovisioned(self):
  self.assertEqual(self.g.dispatch(*self.f.f.f.req())['status'],'DENY')
