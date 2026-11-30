"""Adversarial tests against synthetic local fixtures only."""
import unittest, sqlite3, os, subprocess, sys, json
import test_persistent

class TrustTests(unittest.TestCase):
 def setUp(self):
  self.f=test_persistent.PersistentTests(); self.f.setUp(); self.addCleanup(self.f.doCleanups)
 def test_dual_reset(self):
  f=self.f; r=f.f.req(); self.assertEqual(f.call(r),'ALLOW_SYNTHETIC_ONLY')
  f.a.db.execute('DELETE FROM outbox'); f.a.db.commit(); f.a.anchor.execute('DELETE FROM journal'); f.a.anchor.commit(); f.restart()
  self.assertNotEqual(f.call(r),'ALLOW_SYNTHETIC_ONLY')
 def test_anchor_missing_empty_ledger(self):
  f=self.f; f.call((f.f.req()[0],'bad')); f.a.close(); os.remove(os.path.join(f.d.name,'anchor')); f.a=f.open()
  self.assertEqual(f.call(f.f.req()),'DENY')
 def test_tail_truncation(self):
  f=self.f; f.call((f.f.req()[0],'bad')); f.a.anchor.execute('DELETE FROM journal WHERE seq=(SELECT MAX(seq) FROM journal)'); f.a.anchor.commit(); f.restart()
  self.assertEqual(f.call(f.f.req()),'DENY')
 def test_intent_latch_after_mismatch(self):
  f=self.f; f.a.append('',None,f.now,'INTENT',[]); f.a.anchor.commit(); f.a.db.execute("INSERT INTO outbox VALUES('missy','x','x','PENDING',NULL)"); f.a.db.commit()
  self.assertEqual(f.call(f.f.req()),'DENY'); f.a.db.execute('DELETE FROM outbox'); f.a.db.commit(); self.assertEqual(f.call(f.f.req()),'DENY')
 def test_revocation_lost_on_fresh_memory(self):
  f=self.f; f.f.f.f.m.revoked.add('token'); self.assertEqual(f.call(f.f.req()),'DENY'); f.f.f.f.m.revoked.clear(); f.restart(); self.assertEqual(f.call(f.f.req()),'DENY')
 def test_process_exit_after_intent(self):
  f=self.f; f.a.close()
  code="import test_persistent; from persistent import PersistentACE; import sys,os; f=test_persistent.PersistentTests(); f.setUp(); a=PersistentACE(f.f.f.g,f.f.ids,sys.argv[1],sys.argv[2],b'fixture-anchor',lambda:f.now,{'missy':'fixture','pair':'fixture'}); a.append('',None,f.now,'INTENT',[]); a.anchor.commit(); os._exit(23)"
  r=subprocess.run([sys.executable,'-c',code,os.path.join(f.d.name,'events'),os.path.join(f.d.name,'anchor')]); f.a=f.open(); self.assertEqual(r.returncode,23); self.assertEqual(f.call(f.f.req()),'DENY')
 def test_two_process_same_event(self):
  f=self.f; r=f.f.req(); payload=json.dumps(r)
  code="import test_persistent; from persistent import PersistentACE; import sys,json; f=test_persistent.PersistentTests(); f.setUp(); a=PersistentACE(f.f.f.g,f.f.ids,sys.argv[1],sys.argv[2],b'fixture-anchor',lambda:f.now,{'missy':'fixture','pair':'fixture'}); print(a.call(*json.loads(sys.argv[3]))['status']); a.close(); f.doCleanups()"
  args=[sys.executable,'-c',code,os.path.join(f.d.name,'events'),os.path.join(f.d.name,'anchor'),payload]; ps=[subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(2)]; results=[]
  for p in ps:
   out,err=p.communicate(timeout=20); self.assertEqual(p.returncode,0,err); results.append(out.strip())
  self.assertEqual(results.count('ALLOW_SYNTHETIC_ONLY'),1); self.assertTrue(all(x in ('ALLOW_SYNTHETIC_ONLY','DENY','DUPLICATE_NO_REPLAY') for x in results))
