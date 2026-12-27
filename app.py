
import streamlit as st
from graph import app as taskpilot_graph

st.set_page_config(
    page_title="TaskPilot",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -----------------------------
# CUSTOM STYLING
# -----------------------------

st.markdown("""
<style>
    .stApp {
        background: #F5F6FA;
    }

    [data-testid="stSidebar"] {
        background: #111827;
    }

    [data-testid="stSidebar"] * {
        color: #F9FAFB;
    }

    .main-title {
        font-size: 36px;
        font-weight: 750;
        color: #111827;
    }

    .subtitle {
        color: #6B7280;
        font-size: 15px;
    }

    .metric-card {
        background: white;
        padding: 20px;
        border-radius: 14px;
        border: 1px solid #E5E7EB;
        margin-bottom: 12px;
    }

    .task-card {
        background: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #E5E7EB;
        margin-bottom: 12px;
    }

    div.stButton > button[kind="primary"] {
        background: #2563EB;
        border-radius: 9px;
        border: none;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# -----------------------------
# SIDEBAR
# -----------------------------

with st.sidebar:

    st.markdown("# 🚀 TaskPilot")

    st.caption("AI-powered execution planning")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        ["Overview", "My Plans", "AI Workflow", "Settings"]
    )

    st.divider()

    st.caption("POWERED BY")
    st.markdown("⚡ Groq LLM")
    st.markdown("🔗 LangGraph")


# -----------------------------
# SESSION STATE
# -----------------------------

if "result" not in st.session_state:
    st.session_state.result = None

if "last_input" not in st.session_state:
    st.session_state.last_input = None


# -----------------------------
# OVERVIEW PAGE
# -----------------------------

if page == "Overview":

    st.markdown(
        '<div class="main-title">Plan your next achievement.</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">Transform your goals into '
        'structured execution plans.</div>',
        unsafe_allow_html=True
    )

    st.write("")

    st.markdown("### Create a new plan")

    with st.container(border=True):

        with st.form("planner_form"):

            goal = st.text_area(
                "What do you want to achieve?",
                placeholder=(
                    "Example: Learn FastAPI and build "
                    "a production-ready REST API."
                ),
                height=110
            )

            col1, col2 = st.columns(2)

            with col1:
                days = st.number_input(
                    "Available days",
                    min_value=1,
                    max_value=90,
                    value=7
                )

            with col2:
                hours = st.number_input(
                    "Daily available hours",
                    min_value=1,
                    max_value=12,
                    value=3
                )

            submitted = st.form_submit_button(
                "Generate execution plan →",
                type="primary",
                use_container_width=True
            )

    if submitted:

        if not goal.strip():

            st.warning("Please enter your goal.")

        else:

            initial_state = {
                "goal": goal,
                "days": int(days),
                "hours_per_day": int(hours),
                "analysis": "",
                "tasks": [],
                "schedule": [],
                "review": "",
                "review_feedback": "",
                "approved": False,
                "review_attempts": 0
            }

            try:

                with st.status(
                    "TaskPilot agents are working...",
                    expanded=True
                ) as status:

                    st.write("Analyzing your goal...")
                    result = taskpilot_graph.invoke(initial_state)

                    st.write("Generating and reviewing your plan...")

                    status.update(
                        label="Planning completed!",
                        state="complete"
                    )

                st.session_state.result = result
                st.session_state.last_input = {
                    "goal": goal,
                    "days": days,
                    "hours": hours
                }

            except Exception as error:

                st.error("Unable to generate your plan.")
                st.exception(error)


    # DISPLAY GENERATED RESULT

    result = st.session_state.result

    if result:

        st.divider()

        st.markdown("## Your execution plan")

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric("Total Days", result["schedule"].__len__())

        with c2:
            st.metric("Total Tasks", len(result["tasks"]))

        with c3:
            st.metric(
                "Planning Attempts",
                result["review_attempts"]
            )

        if result["approved"]:
            st.success("✓ Your plan passed the review.")
        else:
            st.warning(
                "The plan needs further review. "
                "Check the feedback below."
            )

        st.info(result["review"])

        with st.expander("Understand your goal analysis"):
            st.write(result["analysis"])

        st.markdown("### Task breakdown")

        for task in result["tasks"]:

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.markdown(
                        f"**Day {task['day']} – {task['task']}**"
                    )

                    st.caption(
                        f"Estimated time: "
                        f"{task['estimated_hours']} hours"
                    )

                with col2:
                    st.write(task["priority"])

        st.markdown("### Daily execution schedule")

        for day in result["schedule"]:

            with st.expander(f"Day {day['day']}", expanded=True):

                total = sum(
                    float(item["estimated_hours"])
                    for item in day["items"]
                )

                st.progress(
                    min(
                        total / st.session_state.last_input["hours"],
                        1.0
                    )
                )

                st.caption(
                    f"{total:g} / "
                    f"{st.session_state.last_input['hours']} hours"
                )

                for item in day["items"]:

                    st.write(
                        f"• **{item['task']}** "
                        f"— {item['estimated_hours']} hrs"
                    )

                    st.caption(
                        f"Priority: {item['priority']}"
                    )


# -----------------------------
# MY PLANS
# -----------------------------

elif page == "My Plans":

    st.markdown("## My Plans")

    if st.session_state.result:

        st.write(
            st.session_state.last_input["goal"]
        )

        st.success("A generated plan is available.")

        if st.button("View plan"):
            st.session_state.page = "Overview"

    else:

        st.info(
            "No plans available in this session. "
            "Generate your first plan from Overview."
        )


# -----------------------------
# AI WORKFLOW
# -----------------------------

elif page == "AI Workflow":

    st.markdown("## AI Workflow")

    st.write(
        "TaskPilot uses specialized LangGraph nodes "
        "to process and evaluate your goal."
    )

    agents = [
        ("01", "Goal Analyzer", "Understands the objective"),
        ("02", "Task Planner", "Breaks the goal into tasks"),
        ("03", "Schedule Generator", "Creates a daily schedule"),
        ("04", "Plan Reviewer", "Evaluates the generated plan")
    ]

    for number, name, description in agents:

        with st.container(border=True):

            st.markdown(f"### {number} · {name}")
            st.caption(description)

    if st.session_state.result:

        st.divider()

        st.metric(
            "Planning Attempts",
            st.session_state.result["review_attempts"]
        )

        st.write(st.session_state.result["review"])


# -----------------------------
# SETTINGS
# -----------------------------

elif page == "Settings":

    st.markdown("## Settings")

    st.write("Application: TaskPilot")
    st.write("LLM Provider: Groq")
    st.write("Orchestration: LangGraph")
    st.write("Frontend: Streamlit")

    st.caption(
        "TaskPilot – From intention to execution."
    )
