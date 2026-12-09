
import ollama
import json


class ReporterAgent:

    def __init__(self):
        self.name = "Reporting Agent"
        self.model = "qwen2.5:7b"

    def process(self, task, validation, execution_result):

        prompt = f"""
You are the Reporting Agent in a multi-agent
task automation system.

Your responsibility is to prepare the final response
for the user using the Execution Agent's output
and the Validation Agent's assessment.

INSTRUCTIONS:

1. Address the original user request.
2. Present the actual execution output.
3. Organize the response using clear headings.
4. Preserve important technical details and code.
5. Include relevant recommendations.
6. Mention limitations or missing information.
7. Do not invent results or claim unperformed actions.
8. Do not hide validation failures.

VALIDATION STATUS:
{validation["status"]}

VALIDATION DETAILS:
{json.dumps(validation, indent=2)}

ORIGINAL USER REQUEST:
{task}

EXECUTION RESULT:
{execution_result["output"]}

Prepare a clear, professional final response.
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

        report = response["message"]["content"]

        return {
            "agent": self.name,
            "status": "completed",
            "report": report,
            "message": "Final report generated successfully."
        }
