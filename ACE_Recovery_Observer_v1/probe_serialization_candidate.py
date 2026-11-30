import unittest
import test_authority
from serialization_candidate import SerializedAuthorityGateway

class SerializationCandidateTests(unittest.TestCase):
    def setUp(self):
        self.f = test_authority.AuthorityTests()
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        self.f.boot()
        self.f.g = SerializedAuthorityGateway(
            self.f.f.a, self.f.a, "fixture"
        )

    def test_normal_synthetic_call(self):
        self.assertEqual(self.f.call(), "ALLOW_SYNTHETIC_ONLY")
        self.assertFalse(self.f.a.db.in_transaction)

    def test_reentrant_revocation_blocks_before_action(self):
        f = self.f
        original_factory = f.g.permit
        original_action = f.f.a.gateway.call
        trace = []
        actions = []

        def action(*args, **kwargs):
            actions.append(True)
            return original_action(*args, **kwargs)

        def factory(p, sig, state):
            consume_original = original_factory(p, sig, state)
            def consume(request, signature):
                allowed = consume_original(request, signature)
                trace.append(allowed)
                if allowed:
                    digest = f.f.a.mac("revoked", "token")
                    command = ["revoke", "fixture", digest]
                    # Same-connection reentrant write must fail closed.
                    f.a.revoke("fixture", digest, f.proofs(command))
                return allowed
            return consume

        f.f.a.gateway.call = action
        f.g.permit = factory
        self.assertEqual(f.call(), "DENY")
        self.assertEqual(trace, [True])
        self.assertEqual(actions, [])
        self.assertFalse(f.a.db.in_transaction)

unittest.main(verbosity=2)
