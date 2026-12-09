
import ollama
import json


class PlannerAgent:

    def __init__(self):
        self.name = "Planning Agent"
        self.model = "qwen2.5:7b"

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
            "task_type": result["task_type"],
            "objective": result["objective"],
            "steps": result["steps"],
            "required_resources": result["required_resources"],
            "expected_output": result["expected_output"],
            "message": (
                f"Generated {len(result['steps'])} "
                "task-specific execution steps."
            )
        }

