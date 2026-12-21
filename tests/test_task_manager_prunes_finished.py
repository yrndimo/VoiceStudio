"""Finished tasks leave memory; running ones never do (unbounded growth in long batches)."""
import asyncio

from core import tasks as tasks_module
from core.tasks import TaskManager


def _stub_persistence(monkeypatch):
    # Patch the modules actually held by TaskManager despite suite reloads.
    job_store = TaskManager.worker.__globals__["job_store"]
    run_sentinel = TaskManager.worker.__globals__["run_sentinel"]
    for name in ["create", "mark_running", "append_event", "mark_failed", "mark_done", "mark_cancelled"]:
        monkeypatch.setattr(job_store, name, lambda *a, **kw: None)
    monkeypatch.setattr(run_sentinel, "touch_activity", lambda *a: None)


def _finished(manager, task_id, at):
    manager.active_tasks[task_id] = {"status": "done", "history": ["x"], "finished_at": at}


def _running(manager, task_id):
    manager.active_tasks[task_id] = {"status": "running", "history": [], "cancelled": False}


def test_finished_tasks_expire_after_the_ttl_but_running_ones_stay():
    manager = TaskManager()
    ttl = TaskManager._prune_finished.__globals__["FINISHED_TASK_TTL_S"]
    _finished(manager, "old", at=0.0)
    _finished(manager, "recent", at=ttl)
    _running(manager, "live")
    manager._prune_finished(now=ttl + 1)
    assert set(manager.active_tasks) == {"recent", "live"}


def test_the_cap_drops_the_oldest_finished_tasks_first(monkeypatch):
    monkeypatch.setattr(tasks_module, "MAX_FINISHED_TASKS", 2)
    monkeypatch.setitem(TaskManager._prune_finished.__globals__, "MAX_FINISHED_TASKS", 2)
    manager = TaskManager()
    for index in range(5):
        _finished(manager, f"t{index}", at=float(index))
    _running(manager, "live")
    manager._prune_finished(now=5.0)
    assert set(manager.active_tasks) == {"t3", "t4", "live"}


def test_a_long_run_of_tasks_does_not_accumulate(monkeypatch):
    _stub_persistence(monkeypatch)
    monkeypatch.setitem(TaskManager._prune_finished.__globals__, "MAX_FINISHED_TASKS", 3)

    async def job():
        yield 'data: {"type":"progress"}\n\n'
        yield 'data: {"type":"done"}\n\n'

    async def run():
        manager = TaskManager()
        worker = asyncio.create_task(manager.worker())
        try:
            for index in range(20):
                await manager.add_task(f"job{index}", "dub_generate", job)
            await asyncio.wait_for(manager.queue.join(), 5)
            # The most recent tasks are still there for an immediate reconnect.
            assert set(manager.active_tasks) == {"job17", "job18", "job19"}
            assert all(t["status"] == "done" for t in manager.active_tasks.values())
        finally:
            worker.cancel()
            try:
                await worker
            except asyncio.CancelledError:
                pass

    asyncio.run(run())


def test_a_task_requeued_under_the_same_id_is_not_dropped_with_the_old_one(monkeypatch):
    _stub_persistence(monkeypatch)

    async def run():
        manager = TaskManager()
        release = asyncio.Event()

        async def first():
            # Re-queue the same id while this run is still going.
            await manager.add_task("same", "dub_generate", second)
            yield 'data: {"type":"done"}\n\n'

        async def second():
            await release.wait()
            yield 'data: {"type":"done"}\n\n'

        await manager.add_task("same", "dub_generate", first)
        worker = asyncio.create_task(manager.worker())
        try:
            for _ in range(50):
                await asyncio.sleep(0)
            current = manager.active_tasks["same"]
            assert current.get("finished_at") is None
            release.set()
            await asyncio.wait_for(manager.queue.join(), 5)
        finally:
            worker.cancel()
            try:
                await worker
            except asyncio.CancelledError:
                pass

    asyncio.run(run())
