"""Offline unit tests for the multi-agent workflow (LLM is mocked).

Run from the project root:
    python -m unittest discover -s tests -v
"""

import json
import unittest

from core.workflow import MultiAgentWorkflow

try:
    from tests.fake_llm import install, uninstall
except ImportError:  # when discovered with tests/ as the top-level directory
    from fake_llm import install, uninstall


COORDINATOR = json.dumps({
    "objective": "Plan a hackathon",
    "task_type": "event planning",
    "deliverables": ["schedule", "budget"],
    "constraints": ["Rs. 20000 budget"],
    "technologies": [],
})
PLANNER = json.dumps({
    "task_type": "event planning",
    "objective": "Plan a hackathon",
    "steps": ["Book venue", "Plan schedule", "Allocate budget"],
    "required_resources": ["venue", "volunteers"],
    "expected_output": "A complete hackathon plan",
})
EXECUTOR = "## Hackathon plan\nDay 1: registration. Budget totals Rs. 20000."
VALIDATOR_PASS = json.dumps({
    "passed": True,
    "checks": [{"criterion": "Budget", "status": "passed",
                "explanation": "Totals match"}],
    "missing_requirements": [],
    "errors": [],
    "feedback": "",
})
VALIDATOR_FAIL = json.dumps({
    "passed": False,
    "checks": [{"criterion": "Budget", "status": "failed",
                "explanation": "No budget table"}],
    "missing_requirements": ["budget allocation"],
    "errors": [],
    "feedback": "1. Add a budget table totalling Rs. 20000.",
})
REPORTER = "# Final report\nThe hackathon plan is ready."


class WorkflowTest(unittest.TestCase):
    def run_workflow(self, replies, task="Plan a hackathon"):
        fake = install(replies)
        try:
            events = []
            result = MultiAgentWorkflow().run(
                task, progress_callback=events.append
            )
            return result, fake, events
        finally:
            uninstall(fake)

    def test_passes_on_first_attempt(self):
        result, fake, events = self.run_workflow(
            [COORDINATOR, PLANNER, EXECUTOR, VALIDATOR_PASS, REPORTER]
        )
        self.assertEqual(result["final_status"], "passed")
        self.assertEqual(result["total_attempts"], 1)
        self.assertEqual(result["plan"]["steps"][0], "Book venue")
        self.assertIn("Final report", result["report"]["report"])
        agents = [e["agent"] for e in result["trace"]]
        self.assertEqual(agents, [
            "Coordinator Agent", "Planning Agent", "Execution Agent",
            "Validation Agent", "Reporting Agent",
        ])
        self.assertTrue(any(e["status"] == "running" for e in events))

    def test_retries_with_validation_feedback(self):
        result, fake, _ = self.run_workflow([
            COORDINATOR, PLANNER,
            EXECUTOR, VALIDATOR_FAIL,      # attempt 1 fails
            EXECUTOR, VALIDATOR_PASS,      # attempt 2 passes
            REPORTER,
        ])
        self.assertEqual(result["final_status"], "passed")
        self.assertEqual(result["total_attempts"], 2)
        # The retry prompt must carry the validator's feedback.
        retry_prompt = fake.prompts[4]
        self.assertIn("budget allocation", retry_prompt)
        statuses = [e["status"] for e in result["trace"]]
        self.assertIn("retrying", statuses)

    def test_stops_after_max_attempts(self):
        result, _, _ = self.run_workflow([
            COORDINATOR, PLANNER,
            EXECUTOR, VALIDATOR_FAIL,
            EXECUTOR, VALIDATOR_FAIL,
            REPORTER,
        ])
        self.assertEqual(result["final_status"], "failed")
        self.assertEqual(result["total_attempts"], 2)

    def test_empty_task_is_rejected(self):
        with self.assertRaises(ValueError):
            MultiAgentWorkflow().run("   ")


if __name__ == "__main__":
    unittest.main()
