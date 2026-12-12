"""Proof suite: idempotency, persisted retries, crash resume,
reverse compensation, balanced ledger."""
import os
import tempfile

from workflow import SimulatedCrash, WorkflowEngine, state_hash


def fresh():
    return os.path.join(tempfile.mkdtemp(), "state.json")


def main():
    # Idempotent start + replay: no duplicate side effects.
    path = fresh()
    engine = WorkflowEngine(path)
    engine.start("order-1", 100, "key-1", fail_plan={"charge": 2})
    state = engine.run("order-1")
    entries_after = len(engine.ledger.entries())
    again = WorkflowEngine(path)
    again.start("order-1", 100, "key-1")
    replayed = again.run("order-1")
    assert state["status"] == "completed"
    assert replayed["status"] == "completed"
    assert len(again.ledger.entries()) == entries_after == 3
    print("PASS idempotent start and replay no duplicate side effects")

    # Persisted retries: charge failed twice, attempts persisted.
    assert state["steps"]["charge"]["attempts"] == 3
    assert state["steps"]["reserve"]["attempts"] == 1
    print("PASS persisted retries recover transient failure")

    # Crash resume: crash after charge, new engine resumes, ship
    # runs once, completed steps never rerun.
    crash_path = fresh()
    crashed = WorkflowEngine(crash_path)
    crashed.start("order-2", 100, "key-2")
    try:
        crashed.run("order-2", crash_after="charge")
        raise AssertionError("crash did not fire")
    except SimulatedCrash:
        pass
    resumed_engine = WorkflowEngine(crash_path)
    resumed = resumed_engine.run("order-2")
    assert resumed["status"] == "completed"
    assert resumed["steps"]["reserve"]["attempts"] == 1
    assert resumed["steps"]["charge"]["attempts"] == 1
    assert len(resumed_engine.ledger.entries()) == 3
    print("PASS crash resume completes without rerunning steps")

    # Resumed state hash exact vs uninterrupted run of same order.
    clean_path = fresh()
    clean = WorkflowEngine(clean_path)
    clean.start("order-2", 100, "key-2")
    clean_state = clean.run("order-2")
    assert state_hash(resumed) == state_hash(clean_state)
    print("PASS resumed state hash exact")

    # Reverse compensation: ship fails permanently, charge then
    # reserve compensated in exact reverse order.
    comp_path = fresh()
    comp = WorkflowEngine(comp_path)
    comp.start("order-3", 100, "key-3", permanent_fail="ship")
    comp_state = comp.run("order-3")
    assert comp_state["status"] == "compensated"
    assert comp_state["compensation_order"] == ["charge", "reserve"]
    print("PASS reverse compensation order exact")

    # Ledger balanced after success and after compensation; all
    # account balances return to zero once compensated.
    assert engine.ledger.is_balanced()
    assert comp.ledger.is_balanced()
    for account in ("holds", "inventory", "cash", "revenue", "cogs"):
        assert comp.ledger.balance(account) == 0, account
    print("PASS ledger balanced after success and compensation")

    # Duplicate step execution idempotent at the ledger level.
    before = len(engine.ledger.entries())
    engine.ledger.post("order-1:charge", "cash", "revenue", 100)
    assert len(engine.ledger.entries()) == before
    print("PASS duplicate step execution idempotent")

    print("ALL TESTS RAN CLEAN")


if __name__ == "__main__":
    main()
