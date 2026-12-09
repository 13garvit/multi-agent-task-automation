
from agents.coordinator import CoordinatorAgent
from agents.planner import PlannerAgent
from agents.executor import ExecutorAgent
from agents.validator import ValidatorAgent
from agents.reporter import ReporterAgent


class MultiAgentWorkflow:

    def __init__(self):

        self.coordinator = CoordinatorAgent()
        self.planner = PlannerAgent()
        self.executor = ExecutorAgent()
        self.validator = ValidatorAgent()
        self.reporter = ReporterAgent()

        self.max_attempts = 2

    def run(self, user_task):

        trace = []

        # --------------------------------
        # 1. COORDINATOR AGENT
        # --------------------------------

        coordinator_result = self.coordinator.process(
            user_task
        )

        trace.append(coordinator_result)

        coordinator_analysis = coordinator_result["analysis"]

        # --------------------------------
        # 2. PLANNING AGENT
        # --------------------------------

        plan = self.planner.process(
            user_task,
            coordinator_analysis
        )

        trace.append(plan)

        # --------------------------------
        # 3. EXECUTION + VALIDATION LOOP
        # --------------------------------

        execution = None
        validation = None

        feedback = None

        for attempt in range(1, self.max_attempts + 1):

            # EXECUTION

            execution = self.executor.process(
                plan,
                user_task,
                attempt=attempt,
                feedback=feedback
            )

            trace.append(execution)

            # VALIDATION

            validation = self.validator.process(
                execution,
                user_task
            )

            trace.append(validation)

            # STOP IF VALIDATION PASSES

            if validation["status"] == "passed":
                break

            # RETRY IF VALIDATION FAILS

            if attempt < self.max_attempts:

                feedback = {
    "missing_requirements": validation["missing_requirements"],
    "errors": validation["errors"],
    "checks": validation["checks"],
    "corrections": validation["feedback"]
}

                retry_event = {
                    "agent": "Coordinator Agent",
                    "status": "retrying",
                    "attempt": attempt,
                    "message": (
                        "Validation failed. "
                        "Requesting improved execution."
                    ),
                    "feedback": feedback
                }

                trace.append(retry_event)

        # --------------------------------
        # 4. REPORTING AGENT
        # --------------------------------

        report = self.reporter.process(
            user_task,
            validation,
            execution
        )

        trace.append(report)

        # --------------------------------
        # 5. FINAL WORKFLOW RESULT
        # --------------------------------

        return {
            "task": user_task,
            "trace": trace,
            "coordinator": coordinator_result,
            "plan": plan,
            "execution": execution,
            "validation": validation,
            "report": report,
            "total_attempts": execution["attempt"],
            "final_status": validation["status"]
        }
