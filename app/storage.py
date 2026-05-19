from copy import deepcopy

from app.schemas import TaskCreate, TaskStatus


class TaskStorage:
    def __init__(self) -> None:
        self._tasks: dict[int, dict] = {}
        self._next_id = 1

    def clear(self) -> None:
        self._tasks.clear()
        self._next_id = 1

    def create(self, task: TaskCreate, owner_id: int) -> dict:
        task_id = self._next_id
        self._next_id += 1
        data = task.model_dump()
        data["status"] = data["status"].value if isinstance(data["status"], TaskStatus) else data["status"]
        data.update({"id": task_id, "owner_id": owner_id})
        self._tasks[task_id] = data
        return deepcopy(data)

    def list_for_owner(
        self,
        owner_id: int,
        status: TaskStatus | None = None,
        min_priority: int | None = None,
    ) -> list[dict]:
        tasks = [task for task in self._tasks.values() if task["owner_id"] == owner_id]
        if status is not None:
            tasks = [task for task in tasks if task["status"] == status.value]
        if min_priority is not None:
            tasks = [task for task in tasks if task["priority"] >= min_priority]
        return deepcopy(tasks)

    def get(self, task_id: int) -> dict | None:
        task = self._tasks.get(task_id)
        return deepcopy(task) if task else None

    def get_for_owner(self, task_id: int, owner_id: int) -> dict | None:
        task = self._tasks.get(task_id)
        if task is None or task["owner_id"] != owner_id:
            return None
        return deepcopy(task)

    def update_status(self, task_id: int, owner_id: int, status: TaskStatus) -> dict | None:
        task = self._tasks.get(task_id)
        if task is None or task["owner_id"] != owner_id:
            return None
        task["status"] = status.value
        return deepcopy(task)

    def delete_for_owner(self, task_id: int, owner_id: int) -> bool:
        task = self._tasks.get(task_id)
        if task is None or task["owner_id"] != owner_id:
            return False
        del self._tasks[task_id]
        return True

    def delete_any(self, task_id: int) -> bool:
        if task_id not in self._tasks:
            return False
        del self._tasks[task_id]
        return True

    def stats(self) -> dict:
        by_status = {status.value: 0 for status in TaskStatus}
        for task in self._tasks.values():
            by_status[task["status"]] += 1
        return {"total_tasks": len(self._tasks), "by_status": by_status}


storage = TaskStorage()
