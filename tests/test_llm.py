"""Offline unit tests for the shared LLM helpers and agent robustness."""

import json
import unittest

import core.llm as llm
from agents.coordinator import CoordinatorAgent
from agents.planner import PlannerAgent
from agents.validator import ValidatorAgent

try:
    from tests.fake_llm import install, uninstall
except ImportError:
    from fake_llm import install, uninstall


class ExtractJsonTest(unittest.TestCase):
    def test_plain_json(self):
        self.assertEqual(llm.extract_json('{"a": 1}'), {"a": 1})

    def test_fenced_json(self):
        self.assertEqual(
            llm.extract_json('```json\n{"a": 1}\n```'), {"a": 1}
        )

    def test_json_with_surrounding_prose(self):
        self.assertEqual(
            llm.extract_json('Here you go: {"a": 1} hope it helps'),
            {"a": 1},
        )


class AgentRobustnessTest(unittest.TestCase):
    def with_replies(self, replies, fn):
        fake = install(replies)
        try:
            return fn()
        finally:
            uninstall(fake)

    def test_coordinator_fills_missing_keys(self):
        result = self.with_replies(
            [json.dumps({"objective": "Do X"})],
            lambda: CoordinatorAgent().process("Do X"),
        )
        analysis = result["analysis"]
        self.assertEqual(analysis["objective"], "Do X")
        self.assertEqual(analysis["deliverables"], [])
        self.assertEqual(analysis["constraints"], [])

    def test_planner_survives_missing_keys(self):
        result = self.with_replies(
            [json.dumps({"steps": "Only step"})],
            lambda: PlannerAgent().process("Task", {}),
        )
        self.assertEqual(result["steps"], ["Only step"])
        self.assertEqual(result["task_type"], "general")

    def test_validator_string_false_means_failed(self):
        reply = json.dumps({
            "passed": "false", "checks": "oops",
            "missing_requirements": "schedule", "errors": [],
            "feedback": "Fix it",
        })
        result = self.with_replies(
            [reply],
            lambda: ValidatorAgent().process(
                {"output": "text", "attempt": 1}, "Task"
            ),
        )
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["checks"], [])
        self.assertEqual(result["missing_requirements"], ["schedule"])

    def test_invalid_json_is_repaired_once(self):
        replies = ["not json at all", json.dumps({"objective": "Do X"})]
        result = self.with_replies(
            replies, lambda: CoordinatorAgent().process("Do X")
        )
        self.assertEqual(result["analysis"]["objective"], "Do X")

    def test_ollama_down_gives_friendly_error(self):
        fake = install([ConnectionError("refused")])
        try:
            with self.assertRaises(llm.LLMError) as ctx:
                CoordinatorAgent().process("Do X")
            self.assertIn("ollama pull", str(ctx.exception))
        finally:
            uninstall(fake)

    def test_health_check_with_fake(self):
        fake = install([])
        try:
            ok, message = llm.check_ollama()
            self.assertTrue(ok, message)
        finally:
            uninstall(fake)


if __name__ == "__main__":
    unittest.main()


class DemoModeTest(unittest.TestCase):
    def test_demo_workflow_structure(self):
        from core.demo import run_demo_workflow
        result = run_demo_workflow("Plan a hackathon", delay=0)
        self.assertEqual(result["final_status"], "passed")
        self.assertEqual(len(result["trace"]), 5)
        self.assertIn("simulated", result["execution"]["output"].lower())
        self.assertIn("Demo", result["report"]["report"])

    def test_demo_rejects_empty_task(self):
        from core.demo import run_demo_workflow
        with self.assertRaises(ValueError):
            run_demo_workflow("  ", delay=0)


class ValidatorGuardrailTest(unittest.TestCase):
    def test_hallucinated_budget_claim_is_dropped(self):
        from agents.validator import sanitize_validation
        missing, errors, checks, dropped = sanitize_validation(
            ["Budget allocation for practice questions"],
            ["The schedule only includes 6 days instead of 7"],
            [],
            "Create a 7-day study plan with practice questions",
            "Day 7: Graphs. Practice questions: What is BFS? " + "? " * 6,
        )
        self.assertEqual(missing, [])
        self.assertEqual(errors, [])
        self.assertGreaterEqual(dropped, 2)

    def test_genuine_missing_item_survives(self):
        from agents.validator import sanitize_validation
        missing, _, _, dropped = sanitize_validation(
            ["Event schedule"], [], [], "Plan a workshop with a schedule",
            "Some output without the requested item.",
        )
        self.assertEqual(missing, ["Event schedule"])
        self.assertEqual(dropped, 0)
