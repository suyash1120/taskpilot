from nodes import analyze_goal

state = {
    "goal": "Learn FastAPI from scratch",
    "days": 7,
    "hours_per_day": 3
}

result = analyze_goal(state)

print("\n--- GOAL ANALYSIS ---\n")
print(result["analysis"])