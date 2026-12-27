
import json

from core.llm import DEFAULT_MODEL, as_list, chat_json


class PlannerAgent:

    def __init__(self, model=None):
        self.name = "Planning Agent"
        self.model = model or DEFAULT_MODEL

    def process(self, user_task, coordinator_analysis):

        prompt = f"""
You are the Planning Agent in a multi-agent
task automation system.

Your responsibility is to create a detailed,
practical and task-specific execution plan.

Use the Coordinator's analysis and original
user request.

REQUIREMENTS:
1. Understand the actual objective.
2. Create logical, sequential execution steps.
3. Include the technologies and resources required.
4. Respect all user constraints.
5. Avoid generic or repetitive steps.
6. Make every step specific to the requested task.
7. Do not execute the task. Only create its plan.
8. Maximum 6 steps, each a single short sentence.

Return valid JSON with these keys:

task_type: string
objective: string
steps: array of detailed execution steps
required_resources: array
expected_output: string

ORIGINAL USER REQUEST:
{user_task}

COORDINATOR ANALYSIS:
{json.dumps(coordinator_analysis, indent=2)}
"""

        result = chat_json(prompt, model=self.model, max_tokens=600)

        steps = as_list(result.get("steps"))
        if not steps:
            steps = ["Execute the task as described in the objective."]

        return {
            "agent": self.name,
            "status": "completed",
            "task_type": result.get("task_type", "general"),
            "objective": result.get("objective", user_task),
            "steps": steps,
            "required_resources": as_list(result.get("required_resources")),
            "expected_output": result.get("expected_output", ""),
            "message": (
                f"Generated {len(steps)} "
                "task-specific execution steps."
            )
        }

