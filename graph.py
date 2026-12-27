from langgraph.graph import StateGraph, START, END

from state import TaskState

from nodes import (
    analyze_goal,
    plan_tasks,
    generate_schedule,
    review_plan
)


# 1. Create graph
workflow = StateGraph(TaskState)


# 2. Register ALL nodes
workflow.add_node("goal_analyzer", analyze_goal)
workflow.add_node("task_planner", plan_tasks)
workflow.add_node("schedule_generator", generate_schedule)
workflow.add_node("plan_reviewer", review_plan)


# 3. Connect initial workflow
workflow.add_edge(START, "goal_analyzer")
workflow.add_edge("goal_analyzer", "task_planner")
workflow.add_edge("task_planner", "schedule_generator")
workflow.add_edge("schedule_generator", "plan_reviewer")


# 4. Conditional routing
def route_after_review(state):

    if state["approved"]:
        return "finish"

    if state["review_attempts"] >= 2:
        return "finish"

    return "revise"


# 5. Add conditional edges
workflow.add_conditional_edges(
    "plan_reviewer",
    route_after_review,
    {
        "finish": END,
        "revise": "task_planner"
    }
)


# 6. Compile graph
taskpilot_graph = workflow.compile()