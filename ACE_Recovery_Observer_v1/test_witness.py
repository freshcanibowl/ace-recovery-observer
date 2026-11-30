import unittest, os
import test_persistent
class WitnessTests(unittest.TestCase):
 def setUp(self):
  self.f=test_persistent.PersistentTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups)
 def test_missing_witness(self):
  f=self.f; f.call(f.f.req()); f.a.close(); os.remove(os.path.join(f.d.name,'anchor.witness')); f.a=f.open(); self.assertEqual(f.call(f.f.req()),'DENY')
 def test_witness_mac(self):
  f=self.f; f.a.witness.execute("UPDATE witness SET mac='bad'"); f.a.witness.commit(); self.assertEqual(f.call(f.f.req()),'DENY')
 def test_quarantine_restart(self):
  f=self.f; f.call(f.f.req()); f.a.db.execute('DELETE FROM outbox'); f.a.db.commit(); self.assertEqual(f.call(f.f.req()),'DENY'); f.restart(); self.assertTrue(f.a.load_witness()['quarantine']); self.assertEqual(f.call(f.f.req()),'DENY')
 def test_revocation_digest(self):
  f=self.f; f.f.f.f.m.revoked.add('token'); self.assertEqual(f.call(f.f.req()),'DENY'); self.assertNotIn('token',f.a.load_witness()['revoked']); self.assertEqual(len(f.a.load_witness()['revoked']),1)
