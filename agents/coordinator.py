
from core.llm import DEFAULT_MODEL, as_list, chat_json


class CoordinatorAgent:

    def __init__(self, model=None):
        self.name = "Coordinator Agent"
        self.model = model or DEFAULT_MODEL

    def process(self, user_task):

        prompt = f"""
You are the Coordinator Agent in a multi-agent
task automation system.

Analyze the user's request and identify:

1. Main objective
2. Task category
3. Required deliverables
4. Important constraints
5. Relevant technologies or resources

Keep every list to at most 5 short items.
Do not solve the task yourself.
Your responsibility is to understand the request
and prepare structured instructions for the Planner.

Return your response as valid JSON with these keys:

objective
task_type
deliverables
constraints
technologies

USER REQUEST:
{user_task}
"""

        result = chat_json(prompt, model=self.model, max_tokens=450)

        analysis = {
            "objective": result.get("objective", user_task),
            "task_type": result.get("task_type", "general"),
            "deliverables": as_list(result.get("deliverables")),
            "constraints": as_list(result.get("constraints")),
            "technologies": as_list(result.get("technologies")),
        }

        return {
            "agent": self.name,
            "status": "completed",
            "analysis": analysis,
            "message": (
                "User request analyzed successfully."
            )
        }
