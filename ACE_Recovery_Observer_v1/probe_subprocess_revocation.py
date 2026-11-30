import json
import sqlite3
import subprocess
import sys
import unittest
import test_authority
from serialization_candidate import SerializedAuthorityGateway

CHILD = r"""
import json, sqlite3, sys
from authority import Authority

a = Authority(sys.argv[1], {
    "a": b"fixture-a", "b": b"fixture-b"
})
a.db.execute("PRAGMA busy_timeout=100")
try:
    command = ["revoke", "fixture", sys.argv[2]]
    proofs = {actor: a.sign(actor, command) for actor in ("a", "b")}
    try:
        a.revoke("fixture", sys.argv[2], proofs)
    except sqlite3.OperationalError as exc:
        if "locked" not in str(exc).lower():
            raise
        print(json.dumps({"status": "LOCKED_NOT_COMMITTED"}))
    else:
        print(json.dumps({"status": "REVOCATION_COMMITTED"}))
finally:
    a.close()
"""

class SubprocessRevocationTests(unittest.TestCase):
    def setUp(self):
        f = self.f = test_authority.AuthorityTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.boot()
        f.g = SerializedAuthorityGateway(f.f.a, f.a, "fixture")
        self.path = f.a.db.execute("PRAGMA database_list").fetchone()[2]
        self.digest = f.f.a.mac("revoked", "token")

    def child_revoke(self):
        completed = subprocess.run(
            [sys.executable, "-c", CHILD, self.path, self.digest],
            capture_output=True, text=True, timeout=10
        )
        self.assertEqual(
            completed.returncode, 0,
            completed.stdout + completed.stderr
        )
        return json.loads(completed.stdout)["status"]

    def test_child_revokes_before_call(self):
        f = self.f
        self.assertEqual(self.child_revoke(), "REVOCATION_COMMITTED")
        self.assertIn(self.digest, f.a.get("fixture")["revoked"])
        actions = []
        original = f.f.a.gateway.call

        def action(*args, **kwargs):
            actions.append(True)
            return original(*args, **kwargs)

        f.f.a.gateway.call = action
        self.assertEqual(f.call(), "DENY")
        self.assertEqual(actions, [])

    def test_child_blocked_during_action_then_retry_commits(self):
        f = self.f
        events = []
        original = f.f.a.gateway.call

        def action(*args, **kwargs):
            events.append(self.child_revoke())
            return original(*args, **kwargs)

        f.f.a.gateway.call = action
        self.assertEqual(f.call(), "ALLOW_SYNTHETIC_ONLY")
        self.assertEqual(events, ["LOCKED_NOT_COMMITTED"])
        self.assertNotIn(self.digest, f.a.get("fixture")["revoked"])
        self.assertFalse(f.a.db.in_transaction)

        self.assertEqual(self.child_revoke(), "REVOCATION_COMMITTED")
        self.assertIn(self.digest, f.a.get("fixture")["revoked"])
        f.f.a.gateway.call = original
        self.assertEqual(f.call(), "DENY")

unittest.main(verbosity=2)
