from collections import defaultdict, deque


class DAGEngine:

    def __init__(self, tasks):
        self.tasks = tasks

    # Validate task dependencies
    def validate(self):

        task_ids = {task["id"] for task in self.tasks}

        for task in self.tasks:
            for dependency in task.get("depends_on", []):

                if dependency not in task_ids:
                    raise ValueError(
                        f"Unknown dependency: {dependency}"
                    )

    # Find the correct execution order
    def topological_sort(self):

        self.validate()

        graph = defaultdict(list)

        indegree = {
            task["id"]: 0
            for task in self.tasks
        }

        for task in self.tasks:

            task_id = task["id"]

            for dependency in task.get("depends_on", []):

                graph[dependency].append(task_id)
                indegree[task_id] += 1

        queue = deque(
            task_id
            for task_id, degree in indegree.items()
            if degree == 0
        )

        execution_order = []

        while queue:

            current = queue.popleft()

            execution_order.append(current)

            for dependent in graph[current]:

                indegree[dependent] -= 1

                if indegree[dependent] == 0:
                    queue.append(dependent)

        if len(execution_order) != len(self.tasks):
            raise ValueError("Workflow contains a cycle")

        return execution_order