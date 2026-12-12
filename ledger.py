"""Balanced double-entry ledger with idempotent posting."""


class Ledger:
    """Entries persist in the store; posting the same idempotency
    key twice returns the original entry and changes nothing."""

    def __init__(self, store):
        self.store = store

    def entries(self):
        return self.store.get("ledger", [])

    def post(self, idempotency_key, debit_account, credit_account, amount):
        entries = self.entries()
        for entry in entries:
            if entry["idempotency_key"] == idempotency_key:
                return entry
        entry = {
            "idempotency_key": idempotency_key,
            "debit": debit_account,
            "credit": credit_account,
            "amount": amount,
        }
        entries.append(entry)
        self.store.put("ledger", entries)
        return entry

    def balance(self, account):
        total = 0
        for entry in self.entries():
            if entry["debit"] == account:
                total += entry["amount"]
            if entry["credit"] == account:
                total -= entry["amount"]
        return total

    def is_balanced(self):
        accounts = set()
        for entry in self.entries():
            accounts.add(entry["debit"])
            accounts.add(entry["credit"])
        return sum(self.balance(a) for a in accounts) == 0
