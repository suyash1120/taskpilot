from typing import TypedDict


class TaskState(TypedDict):
    goal: str
    days: int
    hours_per_day: int

    analysis: str
    tasks: list
    schedule: list # Stores the generated daily schedule

    review: str # Stores reviewer feedback
    review_feedback: str # Tells the planner what needs fixing
    approved: bool # Tracks whether the plan passed review
    review_attempts: int #Counts how many times we've generated a plan