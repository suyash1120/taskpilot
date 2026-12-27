import streamlit as st
from graph import taskpilot_graph

st.set_page_config(page_title="TaskPilot", page_icon="🚀", layout="centered")

if "result" not in st.session_state:
    st.session_state.result = None
    st.session_state.last_input = None


def generate_plan(goal, days, hours):
    initial_state = {
        "goal": goal,
        "days": days,
        "hours_per_day": hours,
        "analysis": "",
        "tasks": [],
        "schedule": [],
        "review": "",
        "review_feedback": "",
        "approved": False,
        "review_attempts": 0,
    }

    try:
        with st.spinner("Building your plan..."):
            result = taskpilot_graph.invoke(initial_state)
    except Exception as error:
        st.error("Couldn't generate your plan. Please try again.")
        with st.expander("Error details"):
            st.exception(error)
        return

    st.session_state.result = result
    st.session_state.last_input = {"goal": goal, "days": days, "hours": hours}


def show_plan(result, last_input):
    hours = last_input["hours"]

    st.divider()
    st.subheader("Your plan")
    st.write(last_input["goal"])
    st.caption(
        f"{len(result['schedule'])} days, "
        f"{len(result['tasks'])} tasks, "
        f"up to {hours} hours a day"
    )

    if result["approved"]:
        st.success("This plan passed review.")
    else:
        st.warning("This plan didn't pass review. Check the notes below.")

    for day in result["schedule"]:
        total = sum(float(item["estimated_hours"]) for item in day["items"])

        with st.container(border=True):
            st.markdown(f"**Day {day['day']}**")
            st.progress(min(total / hours, 1.0), text=f"{total:g} of {hours} hours")

            for item in day["items"]:
                st.markdown(f"- {item['task']}")
                st.caption(
                    f"{item['estimated_hours']} hours, "
                    f"priority: {item['priority']}"
                )

    with st.expander("Review notes"):
        st.write(result["review"])
        st.caption(f"Planning attempts: {result['review_attempts']}")

    with st.expander("Goal analysis"):
        st.write(result["analysis"])

    with st.expander("All tasks"):
        for task in result["tasks"]:
            st.markdown(
                f"- **Day {task['day']}:** {task['task']} "
                f"({task['estimated_hours']} hours, {task['priority']})"
            )


st.title("TaskPilot")
st.caption("Turn a goal into a day-by-day plan.")

plan_tab, about_tab = st.tabs(["Plan", "How it works"])

with plan_tab:
    with st.form("planner_form"):
        goal = st.text_area(
            "What do you want to achieve?",
            placeholder="Learn FastAPI and build a production-ready REST API",
            height=100,
        )

        col1, col2 = st.columns(2)
        days = col1.number_input("Days available", 1, 90, 7)
        hours = col2.number_input("Hours per day", 1, 12, 3)

        submitted = st.form_submit_button(
            "Create plan", type="primary", use_container_width=True
        )

    if submitted:
        if goal.strip():
            generate_plan(goal.strip(), int(days), int(hours))
        else:
            st.warning("Enter a goal to create a plan.")

    if st.session_state.result:
        show_plan(st.session_state.result, st.session_state.last_input)

with about_tab:
    st.markdown(
        """
1. **Goal analyzer** understands your objective.
2. **Task planner** breaks it into tasks.
3. **Schedule generator** arranges them by day.
4. **Plan reviewer** checks the result.
"""
    )
    st.caption("Built with Streamlit, LangGraph and Groq.")