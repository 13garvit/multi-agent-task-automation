import time

from agents.coordinator import CoordinatorAgent
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.validator import ValidatorAgent
from agents.reporter import ReporterAgent
from core.llm import DEFAULT_MODEL


class MultiAgentWorkflow:
    """Coordinates the five agents, with a validation-driven retry loop."""

    def __init__(self, max_attempts=2, model=None):
        self.model = model or DEFAULT_MODEL
        self.coordinator = CoordinatorAgent(model=self.model)
        self.planner = PlannerAgent(model=self.model)
        self.executor = ExecutorAgent(model=self.model)
        self.validator = ValidatorAgent(model=self.model)
        self.reporter = ReporterAgent(model=self.model)
        self.max_attempts = max(1, int(max_attempts))

    def run(self, user_task, progress_callback=None):
        """Run the full workflow.

        progress_callback, when given, receives a dict for every stage
        change: {"agent": ..., "status": "running"|"completed"|...,
        "message": ...}. The Streamlit frontend uses it for live status.
        """
        if not isinstance(user_task, str) or not user_task.strip():
            raise ValueError("Please enter a task before executing.")
        user_task = user_task.strip()

        started = time.time()
        trace = []

        def notify(agent, status, message=""):
            if progress_callback is not None:
                progress_callback(
                    {"agent": agent, "status": status, "message": message}
                )

        def record(result):
            trace.append(result)
            notify(result.get("agent", "System"),
                   result.get("status", "completed"),
                   result.get("message", ""))
            return result

        # 1. Coordinator -------------------------------------------------
        notify("Coordinator Agent", "running", "Analysing your request...")
        coordinator_result = record(self.coordinator.process(user_task))

        # 2. Planner -----------------------------------------------------
        notify("Planning Agent", "running", "Building the execution plan...")
        plan = record(
            self.planner.process(user_task, coordinator_result["analysis"])
        )

        # 3. Execution + validation loop ---------------------------------
        execution = None
        validation = None
        feedback = None

        for attempt in range(1, self.max_attempts + 1):
            notify("Execution Agent", "running",
                   f"Generating the deliverable (attempt {attempt})...")
            execution = record(
                self.executor.process(
                    plan, user_task, attempt=attempt, feedback=feedback
                )
            )

            notify("Validation Agent", "running",
                   "Checking the output against your requirements...")
            validation = record(self.validator.process(execution, user_task))

            if validation["status"] == "passed":
                break

            if attempt < self.max_attempts:
                feedback = {
                    "missing_requirements": validation["missing_requirements"],
                    "errors": validation["errors"],
                    "checks": validation["checks"],
                    "corrections": validation["feedback"],
                }
                record({
                    "agent": "Coordinator Agent",
                    "status": "retrying",
                    "attempt": attempt,
                    "message": (
                        "Validation failed. "
                        "Requesting improved execution."
                    ),
                    "feedback": feedback,
                })

        # 4. Reporter ----------------------------------------------------
        notify("Reporting Agent", "running", "Preparing the final report...")
        report = record(self.reporter.process(user_task, validation, execution))

        return {
            "task": user_task,
            "model": self.model,
            "trace": trace,
            "coordinator": coordinator_result,
            "plan": plan,
            "execution": execution,
            "validation": validation,
            "report": report,
            "total_attempts": execution["attempt"],
            "final_status": validation["status"],
            "duration_seconds": round(time.time() - started, 1),
        }
