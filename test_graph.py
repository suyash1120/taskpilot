from graph import app

initial_state = {
    "goal": "Learn FastAPI from scratch",
    "days": 7,
    "hours_per_day": 3,

    "analysis": "",
    "tasks": [],
    "schedule": [],

    "review": "",
    "review_feedback": "",
    "approved": False,
    "review_attempts": 0
}


print("\nStarting TaskPilot...\n")

result = app.invoke(initial_state)


print("\n========== TASKPILOT ==========")

print("\n--- GOAL ANALYSIS ---")
print(result["analysis"])

print("\n--- GENERATED TASKS ---")

for task in result["tasks"]:
    print(
        f"Day {task['day']}: {task['task']} "
        f"| {task['priority']} "
        f"| {task['estimated_hours']} hours"
    )


print("\n--- FINAL SCHEDULE ---")

for day in result["schedule"]:

    print(f"\nDAY {day['day']}")

    for item in day["items"]:
        print(
            f"- {item['task']} "
            f"({item['estimated_hours']} hours)"
        )

    print(f"Total: {day['total_hours']} hours")


print("\n--- REVIEW RESULT ---")
print(result["review"])

print("\nApproved:", result["approved"])
print("Planning attempts:", result["review_attempts"])