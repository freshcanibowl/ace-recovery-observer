import unittest
import test_authority
from serialization_candidate import SerializedAuthorityGateway
from recovery_observer import inspect_pending

class RecoveryObserverTests(unittest.TestCase):
    def setUp(self):
        f = self.f = test_authority.AuthorityTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.boot()
        f.g = SerializedAuthorityGateway(f.f.a, f.a, "fixture")

    def observe(self):
        f = self.f
        connections = (f.a.db, f.f.a.db, f.f.a.anchor, f.f.a.witness)
        before = [c.total_changes for c in connections]
        dumps = ["\n".join(c.iterdump()) for c in connections]
        r = inspect_pending(f.f.a, f.a, "fixture")
        self.assertEqual(before, [c.total_changes for c in connections])
        self.assertEqual(dumps, ["\n".join(c.iterdump()) for c in connections])
        self.assertFalse(r["recovery_authorized"])
        self.assertFalse(r["replay_authorized"])
        self.assertFalse(r["coherent_cross_database_snapshot"])
        self.assertEqual(r["release_gate"], "NO_GO")
        return r["classification"]

    def test_idle(self):
        self.assertEqual(self.observe(), "OBSERVED_IDLE_NOT_RECOVERY_APPROVAL")

    def test_pending_without_journal(self):
        self.f.a.reserve("fixture", "")
        self.assertEqual(self.observe(), "HOLD_PENDING_WITHOUT_LOCAL_JOURNAL")

    def test_intent(self):
        f = self.f
        f.a.reserve("fixture", "")
        f.f.a.append("", None, f.f.now, "INTENT", [])
        f.f.a.anchor.commit()
        self.assertEqual(self.observe(), "HOLD_AMBIGUOUS_LOCAL_ACTION")

    def test_local_done_finish_failed(self):
        f = self.f
        def fail(*args):
            raise RuntimeError("injected finish failure")
        f.a.finish = fail
        self.assertEqual(f.call(), "DENY")
        self.assertTrue(f.a.get("fixture")["pending"])
        self.assertEqual(self.observe(), "OBSERVED_LOCAL_COMPLETION_HOLD")
        self.assertEqual(f.call(), "DENY")

    def test_bad_witness(self):
        self.f.f.a.witness.execute("UPDATE witness SET mac='bad'")
        self.f.f.a.witness.commit()
        self.assertEqual(self.observe(), "HOLD_READ_OR_INTEGRITY_ERROR")

    def test_outbox_deleted(self):
        f = self.f
        self.assertEqual(f.call(), "ALLOW_SYNTHETIC_ONLY")
        f.f.a.db.execute("DELETE FROM outbox")
        f.f.a.db.commit()
        self.assertEqual(self.observe(), "HOLD_INCONSISTENT_OR_QUARANTINED")

    def test_authority_changes_between_reads(self):
        f = self.f
        original = f.a.get
        count = [0]
        def varying(identity):
            result = original(identity)
            count[0] += 1
            if count[0] == 2:
                result["seq"] += 1
            return result
        f.a.get = varying
        self.assertEqual(self.observe(), "HOLD_AUTHORITY_CHANGED")

if __name__ == "__main__":
    unittest.main(verbosity=2)
