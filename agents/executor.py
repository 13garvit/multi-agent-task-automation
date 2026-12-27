
import json

from core.llm import DEFAULT_MODEL, chat


class ExecutorAgent:

    def __init__(self, model=None):
        self.name = "Execution Agent"
        self.model = model or DEFAULT_MODEL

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
11. Be concise: maximum about 600 words. Use short tables and bullet points instead of long paragraphs. Cover every requested item, but do not pad.
12. Structure the output with a clear markdown heading for EVERY item the user requested, using the user's own words for the heading (for example "## Schedule", "## Budget Allocation", "## Final Checklist"). Never skip a heading.
13. If the user asks for a number of days or items, include EXACTLY that many, numbered one by one (Day 1, Day 2, ...), and count them before finishing. If practice questions are requested, write actual questions ending with "?", not descriptions of questions.
14. If there is a budget, present it as a table whose rows add up EXACTLY to the stated budget, with a final "Total" row showing that exact amount. Add the rows up yourself before answering; adjust a row if needed.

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

        output = chat(prompt, model=self.model, max_tokens=1400)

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
