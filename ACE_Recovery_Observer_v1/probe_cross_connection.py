import sqlite3
import unittest
import test_authority
from authority import Authority
from serialization_candidate import SerializedAuthorityGateway

class CrossConnectionTests(unittest.TestCase):
    def setUp(self):
        self.f = test_authority.AuthorityTests()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.f.boot()
        f = self.f
        f.g = SerializedAuthorityGateway(f.f.a, f.a, "fixture")
        path = f.a.db.execute("PRAGMA database_list").fetchone()[2]
        self.other = Authority(path, f.a.keys)
        self.addCleanup(self.other.close)
        self.other.db.execute("PRAGMA busy_timeout=100")

    def revoke(self):
        f = self.f
        d = f.f.a.mac("revoked", "token")
        command = ["revoke", "fixture", d]
        self.other.revoke("fixture", d, f.proofs(command))
        return d

    def test_writer_blocked_during_action_then_revocation_applies(self):
        f = self.f
        original = f.f.a.gateway.call
        trace = []

        def action(*args, **kwargs):
            trace.append("action_entered")
            try:
                self.revoke()
            except sqlite3.OperationalError as exc:
                if "locked" not in str(exc).lower():
                    raise
                trace.append("revocation_blocked_by_lock")
            else:
                trace.append("revocation_committed_during_action")
            return original(*args, **kwargs)

        f.f.a.gateway.call = action
        result = f.call()
        self.assertEqual(result, "ALLOW_SYNTHETIC_ONLY")
        self.assertEqual(trace, [
            "action_entered", "revocation_blocked_by_lock"
        ])
        self.assertFalse(f.a.db.in_transaction)

        d = self.revoke()
        self.assertIn(d, f.a.get("fixture")["revoked"])
        f.f.a.gateway.call = original
        self.assertEqual(f.call(), "DENY")

    def test_revocation_committed_before_call_blocks_action(self):
        f = self.f
        d = self.revoke()
        self.assertIn(d, f.a.get("fixture")["revoked"])
        actions = []
        original = f.f.a.gateway.call

        def action(*args, **kwargs):
            actions.append(True)
            return original(*args, **kwargs)

        f.f.a.gateway.call = action
        self.assertEqual(f.call(), "DENY")
        self.assertEqual(actions, [])

unittest.main(verbosity=2)
