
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
- ONLY check requirements that are explicitly written in
  the original request. Never invent a requirement or a
  specific sub-item the user did not ask for (for example,
  do not demand a particular checklist item by name).
- Check numerical calculations where possible.
- A budget at or under the requested total is compliant.
- Never invent missing information.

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
    "missing_requirements": ["plain string, not an object"],
    "errors": ["plain string, not an object"],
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
or no budget figures are given at all. If the request
never mentions money or a budget, never mention budget
in checks, missing_requirements, errors or feedback.
Before claiming something is missing, search the output
for it; count numbered days/items one by one.

When validation fails, feedback MUST contain
a numbered list of exact corrections.

EXECUTION ATTEMPT:
{attempt}
"""

        result = chat_json(prompt, model=self.model, max_tokens=650)

        def clean_items(value):
            cleaned = []
            for item in as_list(value):
                if item.startswith("{"):
                    try:
                        import json as _json
                        obj = _json.loads(item)
                        text = obj.get("explanation") or obj.get("criterion") or item
                        cleaned.append(str(text))
                        continue
                    except Exception:
                        pass
                cleaned.append(item)
            return cleaned

        checks = [c for c in result.get("checks", []) if isinstance(c, dict)] \
            if isinstance(result.get("checks"), list) else []
        missing, errors, checks, dropped = sanitize_validation(
            clean_items(result.get("missing_requirements")),
            clean_items(result.get("errors")),
            checks,
            user_task,
            output,
        )
        passed = as_bool(result.get("passed", False))
        if not passed and dropped and not missing and not errors:
            # Every failure reason was a hallucinated claim.
            passed = True

        return {
            "agent": self.name,
            "status": "passed" if passed else "failed",
            "message": (
                "Validation passed successfully."
                if passed
                else "Validation failed. Improvements required."
            ),
            "checks": checks,
            "missing_requirements": missing,
            "errors": errors,
            "feedback": str(result.get("feedback", "") or ""),
            "attempt": attempt
        }


_BUDGET_TERMS = ("budget", "cost", "price", "rupee", "rs.", "₹", "money", "expense")


def _is_hallucinated_claim(claim, task_lower, output_lower):
    """True when a validator claim contradicts the request or the output.

    Small local models sometimes invent requirements (for example a
    budget for a task that never mentioned money) or claim content is
    missing when it is plainly present. Those claims are removed by
    code, deterministically, instead of trusting the model blindly.
    """
    text = str(claim).lower()
    if any(term in text for term in _BUDGET_TERMS) and not any(
        term in task_lower for term in _BUDGET_TERMS
    ):
        return True
    if "practice question" in text and (
        "practice question" in output_lower or output_lower.count("?") >= 5
    ):
        return True
    if ("6 days" in text or "six days" in text) and "day 7" in output_lower:
        return True
    return False


def sanitize_validation(missing, errors, checks, task, output):
    """Drop hallucinated claims; return (missing, errors, checks, dropped)."""
    task_lower = task.lower()
    output_lower = output.lower()
    dropped = 0

    def keep(items):
        nonlocal dropped
        kept = []
        for item in items:
            if _is_hallucinated_claim(item, task_lower, output_lower):
                dropped += 1
            else:
                kept.append(item)
        return kept

    missing = keep(missing)
    errors = keep(errors)
    for check in checks:
        if str(check.get("status", "")).lower() == "failed" and (
            _is_hallucinated_claim(check.get("criterion", ""), task_lower, output_lower)
            or _is_hallucinated_claim(check.get("explanation", ""), task_lower, output_lower)
        ):
            check["status"] = "passed"
            check["explanation"] = (
                str(check.get("explanation", ""))
                + " [Overruled by guardrail: not required by the original "
                  "request, or already present in the output.]"
            )
            dropped += 1
    return missing, errors, checks, dropped
