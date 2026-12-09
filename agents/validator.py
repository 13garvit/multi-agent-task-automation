
import ollama
import json


class ValidatorAgent:

    def __init__(self):
        self.name = "Validation Agent"
        self.model = "qwen2.5:7b"

    def process(self, execution_result, user_task):

        output = execution_result.get("output", "")
        attempt = execution_result.get("attempt", 1)

        prompt = f"""
You are a strict Quality Assurance Agent.

Your task is to verify whether the Execution Agent
has fulfilled EVERY requirement in the original request.

ORIGINAL USER REQUEST:
{user_task}

EXECUTION OUTPUT:
{output}

Evaluate:

1. Relevance
2. Completeness
3. Constraint compliance
4. Technical correctness
5. Practical usefulness
6. Honesty

IMPORTANT VALIDATION RULES:

- Extract every explicit deliverable from the request.
- Check each deliverable individually.
- Do not assume that a heading means its contents
  are complete.
- Check numerical calculations where possible.
- Check whether budget allocations equal the
  requested total budget.
- Never invent missing information.
- Identify unsupported dates, quantities and claims.
- Do not pass an incomplete response just because
  it looks professionally formatted.

Return valid JSON:

{{
    "passed": true,
    "checks": [
        {{
            "criterion": "string",
            "status": "passed or failed",
            "explanation": "string"
        }}
    ],
    "missing_requirements": [],
    "errors": [],
    "feedback": "Specific instructions for the Executor"
}}

Set passed to false if any essential requirement
is missing or a significant error is identified.

When validation fails, feedback MUST contain
a numbered list of exact corrections.

EXECUTION ATTEMPT:
{attempt}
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

        passed = result.get("passed", False)

        return {
            "agent": self.name,
            "status": "passed" if passed else "failed",
            "message": (
                "Validation passed successfully."
                if passed
                else "Validation failed. Improvements required."
            ),
            "checks": result.get("checks", []),
            "missing_requirements": result.get(
                "missing_requirements", []
            ),
            "errors": result.get("errors", []),
            "feedback": result.get("feedback", ""),
            "attempt": attempt
        }
