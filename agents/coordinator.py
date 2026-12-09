
import ollama
import json


class CoordinatorAgent:

    def __init__(self):
        self.name = "Coordinator Agent"
        self.model = "qwen2.5:7b"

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

        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            format="json"
        )

        result = json.loads(
            response["message"]["content"]
        )

        return {
            "agent": self.name,
            "status": "completed",
            "analysis": result,
            "message": (
                "User request analyzed successfully."
            )
        }
