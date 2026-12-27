
from core.llm import DEFAULT_MODEL, as_bool, as_list, chat_json


class ValidatorAgent:

    def __init__(self, model=None):
        self.name = "Validation Agent"
        self.model = model or DEFAULT_MODEL

    def process(self, execution_result, user_task):

        output = execution_result.get("output", "")
        attempt = execution_result.get("attempt", 1)

        prompt = f"""
You are a fair Quality Assurance Agent.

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

Return at most 5 checks, one per major requirement.
Set passed to false ONLY if a major requested deliverable
is completely missing, or a number/total is clearly wrong.
Minor gaps or brevity: still pass, and list them under
missing_requirements as improvement notes.
A markdown heading for a requested item, with content
under it, means that item IS present - do not mark it
missing. Do not fail the output for writing style,
formatting, or for not being detailed enough. For a
budget, fail only if the stated total exceeds the budget
or no budget figures are given at all.

When validation fails, feedback MUST contain
a numbered list of exact corrections.

EXECUTION ATTEMPT:
{attempt}
"""

        result = chat_json(prompt, model=self.model, max_tokens=650)

        passed = as_bool(result.get("passed", False))

        return {
            "agent": self.name,
            "status": "passed" if passed else "failed",
            "message": (
                "Validation passed successfully."
                if passed
                else "Validation failed. Improvements required."
            ),
            "checks": [c for c in result.get("checks", []) if isinstance(c, dict)]
            if isinstance(result.get("checks"), list) else [],
            "missing_requirements": as_list(
                result.get("missing_requirements")
            ),
            "errors": as_list(result.get("errors")),
            "feedback": str(result.get("feedback", "") or ""),
            "attempt": attempt
        }
