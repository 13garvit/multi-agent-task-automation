
import ollama
import json


class ExecutorAgent:

    def __init__(self):
        self.name = "Execution Agent"
        self.model = "qwen2.5:7b"

    def process(self, plan, user_task, attempt=1, feedback=None):

        prompt = f"""
You are the Execution Agent in a multi-agent
task automation system.

Your responsibility is to execute the plan prepared
by the Planning Agent and generate a useful,
detailed and realistic deliverable.

IMPORTANT INSTRUCTIONS:

1. Follow the original user's request carefully.
2. Follow the execution plan provided.
3. Generate actual content, not just suggestions.
4. If code is requested, generate complete,
   relevant and properly formatted code.
5. If a schedule is requested, provide a realistic
   schedule.
6. If a budget is requested, include calculations.
7. Respect all quantities, deadlines and constraints.
8. Do not invent dataset results or claim code
   has been executed when it has not.
9. Explain important technical decisions.
10. Make the output directly useful to the user.

ORIGINAL USER REQUEST:
{user_task}

PLANNING AGENT OUTPUT:
{json.dumps(plan, indent=2)}

EXECUTION ATTEMPT:
{attempt}

VALIDATION FEEDBACK FROM PREVIOUS ATTEMPT:

{json.dumps(feedback, indent=2) if feedback else "No previous validation feedback."}

IMPORTANT:
If this is a retry, carefully address EVERY item
in the validation feedback.

- Add all missing requirements.
- Correct all identified errors.
- Respect every failed validation check.
- Do not remove parts of the previous output that
  were already correct.
- Do not claim an issue is fixed unless the revised
  output actually fixes it.

Now execute the plan and produce the actual deliverable.
"""

        response = ollama.chat(
            model=self.model,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        output = response["message"]["content"]

        return {
            "agent": self.name,
            "status": "completed",
            "attempt": attempt,
            "results": [
                {
                    "step": "Task execution",
                    "status": "completed"
                }
            ],
            "output": output,
            "message": (
                f"Task output generated on "
                f"attempt {attempt}."
            )
        }
