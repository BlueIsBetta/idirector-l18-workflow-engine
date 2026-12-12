"""Workflow steps and their compensations.

Each step posts exactly one ledger entry under its idempotency key,
so re-executing a step after a crash cannot duplicate its effect.
Each compensation posts the reversing entry under its own key.
"""

STEPS = ["reserve", "charge", "ship"]

_POSTINGS = {
    "reserve": ("holds", "inventory"),
    "charge": ("cash", "revenue"),
    "ship": ("cogs", "holds"),
}


def run_step(name, ledger, idempotency_key, amount):
    debit, credit = _POSTINGS[name]
    ledger.post(idempotency_key, debit, credit, amount)
    return {"step": name, "amount": amount}


def compensate_step(name, ledger, idempotency_key, amount):
    debit, credit = _POSTINGS[name]
    ledger.post(idempotency_key, credit, debit, amount)
    return {"compensated": name, "amount": amount}
