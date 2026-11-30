"""Synthetic serialization candidate; not atomic medical execution."""
from authority import AuthorityGateway

class SerializedAuthorityGateway(AuthorityGateway):
    def call(self, p, sig):
        db = self.authority.db
        # Never take ownership of a caller's existing transaction.
        if db.in_transaction:
            return {"status": "DENY"}
        try:
            self.bind()
            head, _ = self.local.read()
            state = self.authority.reserve(self.id, head)

            # Serialize participating authority writers with local execution.
            db.execute("BEGIN IMMEDIATE")
            current = self.authority.get(self.id)
            if (not current["pending"]
                    or current["seq"] != state["seq"]
                    or current["head"] != head):
                raise ValueError("reservation changed")

            for token in self.local.gateway.memory.grants:
                if self.local.mac("revoked", token) in current["revoked"]:
                    self.local.gateway.memory.revoked.add(token)

            result = self.local.call(
                p, sig, permit=self.permit(p, sig, current)
            )
            newhead, last = self.local.read()
            if (newhead == head or not last
                    or last["status"] == "INTENT"
                    or self.local.load_witness()["quarantine"]):
                raise ValueError("ambiguous execution")

            db.commit()
            # Separate completion transaction: crash recovery remains unresolved.
            self.authority.finish(self.id, state["seq"], newhead)
            return result
        except Exception:
            if db.in_transaction:
                db.rollback()
            return {"status": "DENY"}
