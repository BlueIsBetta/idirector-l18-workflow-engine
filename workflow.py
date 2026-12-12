"""Multi-step workflow engine: idempotency, persisted retries,
crash resume, reverse compensation, balanced ledger.

State is persisted after every attempt, so a new engine instance on
the same store resumes exactly where a crashed one stopped. State
carries no timestamps, so a crash-resumed run hashes identically to
an uninterrupted run of the same order.
"""
import hashlib
import json
import os
import tempfile

from ledger import Ledger
from steps import STEPS, compensate_step, run_step
from store import JsonStore

CONFIG = {"title": "Workflow Engine L18", "max_attempts": 5}


class SimulatedCrash(Exception):
    """Raised by the crash_after hook to prove crash resume."""


class PermanentFailure(Exception):
    pass


def state_hash(state):
    canonical = json.dumps(state, sort_keys=True)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class WorkflowEngine:
    def __init__(self, store_path):
        self.store = JsonStore(store_path)
        self.ledger = Ledger(self.store)

    def _workflows(self):
        return self.store.get("workflows", {})

    def _save(self, state):
        workflows = self._workflows()
        workflows[state["id"]] = state
        self.store.put("workflows", workflows)

    def get(self, workflow_id):
        return self._workflows().get(workflow_id)

    def start(self, workflow_id, amount, idempotency_key,
              fail_plan=None, permanent_fail=None):
        existing = self.get(workflow_id)
        if existing and existing["idempotency_key"] == idempotency_key:
            return existing
        state = {
            "id": workflow_id,
            "idempotency_key": idempotency_key,
            "amount": amount,
            "status": "running",
            "steps": {name: {"status": "pending", "attempts": 0}
                      for name in STEPS},
            "compensation_order": [],
            "fail_plan": dict(fail_plan or {}),
            "permanent_fail": permanent_fail,
        }
        self._save(state)
        return state

    def run(self, workflow_id, crash_after=None):
        state = self.get(workflow_id)
        if state["status"] in ("completed", "compensated"):
            return state
        for name in STEPS:
            step = state["steps"][name]
            if step["status"] == "completed":
                continue
            while True:
                step["attempts"] += 1
                self._save(state)
                if state["permanent_fail"] == name:
                    step["status"] = "failed"
                    self._save(state)
                    return self.compensate(state)
                if state["fail_plan"].get(name, 0) > 0:
                    state["fail_plan"][name] -= 1
                    step["status"] = "retrying"
                    self._save(state)
                    if step["attempts"] >= CONFIG["max_attempts"]:
                        step["status"] = "failed"
                        self._save(state)
                        return self.compensate(state)
                    continue
                run_step(name, self.ledger,
                         state["id"] + ":" + name, state["amount"])
                step["status"] = "completed"
                self._save(state)
                break
            if crash_after == name:
                raise SimulatedCrash("crash after " + name)
        state["status"] = "completed"
        self._save(state)
        return state

    def compensate(self, state):
        """Reverse compensation: undo completed steps in exact
        reverse order, each under its own idempotency key."""
        for name in reversed(STEPS):
            if state["steps"][name]["status"] != "completed":
                continue
            compensate_step(name, self.ledger,
                            state["id"] + ":compensate:" + name,
                            state["amount"])
            state["steps"][name]["status"] = "compensated"
            state["compensation_order"].append(name)
            self._save(state)
        state["status"] = "compensated"
        self._save(state)
        return state


def demo():
    path = os.path.join(tempfile.mkdtemp(), "state.json")
    engine = WorkflowEngine(path)
    engine.start("order-1", 100, "order-1-key",
                 fail_plan={"charge": 2})
    state = engine.run("order-1")
    return {
        "status": state["status"],
        "charge_attempts": state["steps"]["charge"]["attempts"],
        "ledger_entries": len(engine.ledger.entries()),
        "ledger_balanced": engine.ledger.is_balanced(),
    }


if __name__ == "__main__":
    print(json.dumps(demo(), sort_keys=True))

