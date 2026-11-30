import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
import test_authority
from authority import Authority
from serialization_candidate import SerializedAuthorityGateway

CHILD = r"""
import json, os, sys
from types import SimpleNamespace
import test_authority
from authority import Authority
from serialization_candidate import SerializedAuthorityGateway

f = test_authority.AuthorityTests()
f.setUp()
try:
    # Reopen the parent's temporary synthetic databases.
    f.f.a.close()
    f.a.close()
    f.f.d = SimpleNamespace(name=sys.argv[1])
    f.f.a = f.f.open()
    f.a = Authority(sys.argv[2], {
        "a": b"fixture-a", "b": b"fixture-b"
    })
    f.g = SerializedAuthorityGateway(f.f.a, f.a, "fixture")
    p, sig = json.loads(sys.stdin.read())
    original = f.f.a.gateway.call

    def action(*args, **kwargs):
        if sys.argv[3] == "before":
            os._exit(73)
        result = original(*args, **kwargs)
        with open(sys.argv[4], "w", encoding="utf-8") as marker:
            json.dump({"status": result["status"]}, marker)
            marker.flush()
            os.fsync(marker.fileno())
        return result

    f.f.a.gateway.call = action

    if sys.argv[3] == "after":
        def stop_before_finish(*args, **kwargs):
            os._exit(74)
        f.a.finish = stop_before_finish

    result = f.g.call(p, sig)
    print(json.dumps({"unexpected_return": result}), flush=True)
    sys.exit(90)
finally:
    f.f.a.close()
    f.a.close()
    f.doCleanups()
"""

class CrashBlockingTests(unittest.TestCase):
    def setUp(self):
        f = self.f = test_authority.AuthorityTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.boot()
        self.authority_path = f.a.db.execute(
            "PRAGMA database_list"
        ).fetchone()[2]
        self.request = f.f.f.req()
        self.marker = Path(f.d.name) / "synthetic_action_marker.json"

    def run_crash(self, point, expected_exit):
        f = self.f
        completed = subprocess.run(
            [sys.executable, "-c", CHILD,
             f.f.d.name, self.authority_path, point, str(self.marker)],
            input=json.dumps(self.request),
            capture_output=True, text=True, timeout=15
        )
        self.assertEqual(
            completed.returncode, expected_exit,
            completed.stdout + completed.stderr
        )

        # Close and reopen parent handles before checking persisted state.
        f.f.restart()
        f.a.close()
        f.a = Authority(self.authority_path, {
            "a": b"fixture-a", "b": b"fixture-b"
        })
        self.addCleanup(f.a.close)
        f.g = SerializedAuthorityGateway(f.f.a, f.a, "fixture")
        self.assertTrue(f.a.get("fixture")["pending"])

    def assert_replay_blocked(self):
        f = self.f
        actions = []
        original = f.f.a.gateway.call

        def action(*args, **kwargs):
            actions.append(True)
            return original(*args, **kwargs)

        f.f.a.gateway.call = action
        before = f.f.a.snapshot()
        self.assertEqual(f.call(self.request), "DENY")
        self.assertEqual(f.f.a.snapshot(), before)
        self.assertEqual(actions, [])

    def test_exit_before_action_blocks_replay(self):
        self.run_crash("before", 73)
        self.assertFalse(self.marker.exists())
        self.assertEqual(self.f.f.a.read()[1]["status"], "INTENT")
        rows = self.f.f.a.snapshot()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][3], "PENDING")
        self.assert_replay_blocked()

    def test_exit_after_local_completion_blocks_replay(self):
        self.run_crash("after", 74)
        marker = json.loads(self.marker.read_text(encoding="utf-8"))
        self.assertEqual(marker["status"], "ALLOW_SYNTHETIC_ONLY")
        self.assertEqual(
            self.f.f.a.read()[1]["status"], "ALLOW_SYNTHETIC_ONLY"
        )
        rows = self.f.f.a.snapshot()
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][3], "DONE")
        self.assert_replay_blocked()

unittest.main(verbosity=2)
