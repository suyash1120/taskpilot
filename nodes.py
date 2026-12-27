from langsmith.schemas import Feedback
from json import JSONDecodeError
from logging import error
import json
from langchain_groq import ChatGroq
from dotenv import load_dotenv

load_dotenv()

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature = 0
)

def analyze_goal(state):
    goal = state["goal"]
    days = state["days"]
    hours = state["hours_per_day"]

    prompt = f"""
    You are a goal analysis agent.
    Analyze this user's goal:
    Goal: {goal}
    Available Days: {days}
    Study Hours Per Day: {hours}
    Identify:
    1. What the user wants to achieve.
    2. The difficulty level.
    3. Important skills required.
    4. Whether the deadline is realistic.

    Keep your answer simple and structured.
    """

    response = llm.invoke(prompt)
    return{
        "analysis": response.content
    }
def plan_tasks(state):

    analysis = state["analysis"]
    goal = state["goal"]
    days = state["days"]
    hours = state["hours_per_day"]

    feedback = state.get("review_feedback", "")
    attempt = state.get("review_attempts", 0) + 1
    prompt = f"""
    You are an expert task planning agent.
    User Goal: {goal}
    Available Days: {days}
    Hours Per Day: {hours}

    Goal Analysis:
    {analysis}

    Create a realistic day-wise learning plan.

    Rules:
    1. Create exactly {days} days of tasks.
    2. Each day must have 2-3 actionable tasks.
    3. Assign priority: High, Medium, or Low.
    4. Respect the available daily hours.
    5. Tasks must be practical and achievable.

    Previous Review Feedback:
    {feedback}

    Use this feedback to improve the generated tasks.
    If this is the first attempt, no previous feedback will be available.
    
    Return ONLY valid JSON in this format:

    {{
        "tasks": [
            {{
                "day": 1,
                "task": "Learn HTTP fundamentals",
                "priority": "High",
                "estimated_hours": 2
            }}
        ]
    }}
    
"""
    response = llm.invoke(prompt)
    feedback =  state.get("review_feedback","")
    attempt = state.get("review_attempts")

    try:
        result = json.loads(response.content)
        return {
            "tasks": result["tasks"],
            "review_attempts": attempt
        }

    except(json.DecodeError, KeyError, TypeError) as error:

        raise ValueError(
            "The AI returned an invalid task plan. Please try again."
        ) from error

def generate_schedule(state):
    tasks= state["tasks"]
    days =  state["days"]
    hours = state["hours_per_day"]

    prompt = f"""
    You are a professional schedule planning agent.
    
    Goal: {state["goal"]}
    Available Days: {days}
    Available Hours Per Day: {hours}
    
    Generated Tasks:
    {json.dumps(tasks, indent=2)}

    Create a realistic day-wise execution schedule.

    Rules:
    1. Create exactly {days} days.
    2. Include every generated task exactly once.
    3. Do not exceed {hours} hours on any day.
    4. Preserve the original task names and priorities.
    5. Do not invent additional tasks.
    6. Organize tasks in a logical learning sequence.

    Return ONLY valid JSON:

    {{
        "schedule": [
            {{
                "day": 1,
                "items": [
                    {{
                        "task": "Learn HTTP basics",
                        "priority": "High",
                        "estimated_hours": 2
                    }}
                ],
                "total_hours": 2
            }}
        ]
    }}
    """

    response = llm.invoke (prompt)

    try: 
        result = json.loads(response.content)
        schedule = result["schedule"]
        return {
            "schedule": schedule
        }
    except ( json,JSONDecodeError,KeyError, TypeError) as error:

        raise ValueError(
            "Unable to generate a valid schedule."
        ) from error  


def review_plan(state):
    schedule = state ["schedule"]

    prompt = f"""
    You are a strict AI plan reviewer.
    User Goal: {state["goal"]}
    Available Days: {state["days"]}
    Hours Per Day: {state["hours_per_day"]}

    Generated Schedule:
    {json.dumps(schedule, indent=2)}

    Review the schedule based on:

    1. Does it cover all generated tasks?
    2. Is the task sequence logical?
    3. Is the schedule realistic?
    4. Are the daily time limits respected?
    5. Is the schedule suitable for the user's goal?

    Return ONLY valid JSON:

    {{
        "approved": true,
        "feedback": "The schedule is realistic and complete."
    }}

    If problems exist, set approved to false
    and explain the required corrections.
    """

    response = llm.invoke(prompt)

    try:
        result = json.loads(response.content)

        if not isinstance(result["approved"], bool):
            raise ValueError("Approval must be a boolean")

        feedback = result["feedback"]


        return {
                "approved": result["approved"],
                "review": feedback,
                "review_feedback": feedback
            }

    except (json.JSONDecodeError,KeyError, TypeError) as error:
        return {
            "approved": False,
            "review": "Review failed because the AI returned invalid output.",
            "review_feedback": "Please regenerate and review the schedule."
        }
