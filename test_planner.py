from nodes import analyze_goal, plan_tasks

state = {
    "goal": "Learn FastAPI from scratch",
    "days": 7,
    "hours_per_day": 3,
    "analysis": "",
    "tasks": [],
    "schedule": "",
    "review": ""
}

# Agent 1: Analyze goal
analysis_result = analyze_goal(state)
state.update(analysis_result)

# Agent 2: Generate tasks
task_result = plan_tasks(state)
state.update(task_result)

print("\n--- GOAL ANALYSIS ---")
print(state["analysis"])

print("\n--- GENERATED TASKS ---")

for task in state["tasks"]:
    print(
        f"Day {task['day']} | "
        f"{task['task']} | "
        f"Priority: {task['priority']} | "
        f"Hours: {task['estimated_hours']}"
    )