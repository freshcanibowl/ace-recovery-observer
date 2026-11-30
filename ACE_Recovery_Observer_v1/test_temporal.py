import unittest
from dataclasses import replace
import test_graph
from temporal import Memory,Grant,Observation,digest
class TemporalTests(unittest.TestCase):
    def setUp(self):
        f=test_graph.GraphTests(); f.setUp(); f.add(); self.f=f
        self.now='2026-11-27T12:00:00+00:00'; self.m=Memory(f.g,{'token':Grant('fixture','A','SYN-1','2026-12-01T00:00:00Z')})
        self.o=Observation('OBS-1','A','SYN-1','weight',60,'kg','2026-11-25T12:00:00Z','fixture-manual')
    def add(self,**kw): self.m.add('token',replace(self.o,**kw),self.now)
    def snap(self): return self.m.snapshot('token','A','SYN-1',self.now,'ckd')
    def test_trend(self):
        self.add(); self.add(id='OBS-2',value=61,observed_at=self.now); s=self.snap(); self.assertEqual(s['payload']['trends']['weight'],{'count':2,'delta':1,'missing_days_between_observations':1}); self.assertEqual(s['digest'],digest(s['payload']))
    def test_empty(self): self.assertIsNone(self.snap()['payload']['trends']['weight']['delta'])
    def test_duplicate(self):
        self.add()
        with self.assertRaises(ValueError): self.add()
    def test_event_duplicate(self):
        self.add()
        with self.assertRaises(ValueError): self.add(id='OBS-2',observed_at='2026-11-25T20:00:00+08:00')
    def test_bad_values(self):
        for v in [True,float('nan'),float('inf'),-1,'60']:
            with self.subTest(v=v),self.assertRaises(ValueError): self.add(value=v)
    def test_unit(self):
        with self.assertRaises(ValueError): self.add(unit='lb')
    def test_future(self):
        with self.assertRaises(ValueError): self.add(observed_at='2026-11-28T00:00:00Z')
    def test_naive(self):
        with self.assertRaises(ValueError): self.add(observed_at='2026-11-25T12:00:00')
    def test_real(self):
        with self.assertRaises(ValueError): self.add(synthetic=False)
    def test_tenant(self):
        with self.assertRaises(PermissionError): self.add(tenant='B')
    def test_patient(self):
        with self.assertRaises(PermissionError): self.add(patient='SYN-2')
    def test_unknown_token(self):
        with self.assertRaises(PermissionError): self.m.add('bad',self.o,self.now)
    def test_revocation(self):
        self.add(); self.m.revoked.add('token')
        with self.assertRaises(PermissionError): self.snap()
    def test_expiry(self):
        with self.assertRaises(PermissionError): self.m.snapshot('token','A','SYN-1','2026-12-01T00:00:00Z','ckd')
    def test_evidence_revocation(self):
        self.add(); self.f.r.revoked.add(('ev','1')); self.assertEqual(self.snap(),{'status':'DENY_RECORD'})
    def test_snapshot_change(self):
        a=self.snap(); self.add(); b=self.snap(); self.assertNotEqual(a['digest'],b['digest'])
    def test_source(self):
        with self.assertRaises(ValueError): self.add(source='unknown')
    def test_order(self):
        self.add(id='OBS-2',observed_at=self.now); self.add(); self.assertEqual(self.snap()['payload']['observations'][0]['id'],'OBS-1')
