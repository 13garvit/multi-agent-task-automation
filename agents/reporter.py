
import json

from core.llm import DEFAULT_MODEL, chat


class ReporterAgent:
    """Writes a short executive summary, then assembles the final report.

    The Executor's deliverable is included verbatim by code instead of
    asking the LLM to regenerate it: that regeneration was the single
    slowest step of the workflow and could silently alter correct content.
    """

    def __init__(self, model=None):
        self.name = "Reporting Agent"
        self.model = model or DEFAULT_MODEL

    def process(self, task, validation, execution_result):

        status = validation.get("status", "unknown")
        missing = validation.get("missing_requirements", [])
        errors = validation.get("errors", [])

        prompt = f"""
You are the Reporting Agent in a multi-agent task automation system.

Write ONLY a short executive summary (maximum 120 words) of what was
produced for the user. Do not repeat the full deliverable. Do not invent
results. If validation failed, say so plainly.

ORIGINAL USER REQUEST:
{task}

VALIDATION STATUS: {status}
MISSING REQUIREMENTS: {json.dumps(missing)}
ERRORS: {json.dumps(errors)}
"""

        summary = chat(prompt, model=self.model, max_tokens=260)

        notes = ""
        if missing or errors:
            notes = "\n\n## Validation notes\n"
            for item in missing:
                notes += f"\n- Missing / to improve: {item}"
            for item in errors:
                notes += f"\n- Error: {item}"

        report = (
            "# Final Report\n\n"
            f"**Task:** {task}\n\n"
            f"**Validation status:** {status.upper()}\n\n"
            "## Executive summary\n\n"
            f"{summary}\n\n"
            "## Deliverable\n\n"
            f"{execution_result.get('output', '')}"
            f"{notes}"
        )

        return {
            "agent": self.name,
            "status": "completed",
            "report": report,
            "message": "Final report generated successfully."
        }
