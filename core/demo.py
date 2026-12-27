"""Offline demo mode.

Produces a clearly-labelled simulated workflow result with the exact same
structure as MultiAgentWorkflow.run(), so the frontend can be opened and
explored even when Ollama or the model is unavailable (for example during
a presentation on a machine without the model downloaded).

This is NOT the real LLM pipeline and says so in every output it makes.
"""

import time


def run_demo_workflow(user_task, progress_callback=None, delay=0.4):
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
        if delay:
            time.sleep(delay)
        trace.append(result)
        notify(result["agent"], result["status"], result.get("message", ""))
        return result

    notify("Coordinator Agent", "running", "Analysing your request (demo)...")
    coordinator = record({
        "agent": "Coordinator Agent",
        "status": "completed",
        "analysis": {
            "objective": user_task,
            "task_type": "demo",
            "deliverables": ["structured plan", "generated output",
                             "validation report"],
            "constraints": ["demo mode - simulated output"],
            "technologies": ["Python", "Streamlit", "Ollama (real mode)"],
        },
        "message": "User request analysed (demo mode).",
    })

    notify("Planning Agent", "running", "Building the execution plan (demo)...")
    plan = record({
        "agent": "Planning Agent",
        "status": "completed",
        "task_type": "demo",
        "objective": user_task,
        "steps": [
            "Understand the objective and constraints",
            "Break the task into sequential steps",
            "Generate the requested deliverable",
            "Validate the output against the requirements",
            "Present the final report",
        ],
        "required_resources": ["Ollama + Qwen 2.5 7B for real mode"],
        "expected_output": "A validated, structured deliverable",
        "message": "Generated 5 execution steps (demo mode).",
    })

    notify("Execution Agent", "running", "Generating the deliverable (demo)...")
    execution = record({
        "agent": "Execution Agent",
        "status": "completed",
        "attempt": 1,
        "results": [{"step": "Task execution", "status": "completed"}],
        "output": (
            "## Demo output\n\n"
            f"This is a **simulated** result for: *{user_task}*\n\n"
            "In real mode, the Execution Agent sends the plan to "
            "Qwen 2.5 7B via Ollama and generates the actual deliverable "
            "here. Turn off Demo Mode in the sidebar (with Ollama "
            "running) to run the real multi-agent pipeline."
        ),
        "message": "Demo output generated.",
    })

    notify("Validation Agent", "running", "Checking the output (demo)...")
    validation = record({
        "agent": "Validation Agent",
        "status": "passed",
        "message": "Validation passed (demo mode).",
        "checks": [{
            "criterion": "Demo structure",
            "status": "passed",
            "explanation": "All five agent stages produced output.",
        }],
        "missing_requirements": [],
        "errors": [],
        "feedback": "",
        "attempt": 1,
    })

    notify("Reporting Agent", "running", "Preparing the final report (demo)...")
    report = record({
        "agent": "Reporting Agent",
        "status": "completed",
        "report": (
            "# Final Report (Demo Mode)\n\n"
            f"**Task:** {user_task}\n\n"
            "The five-agent workflow completed successfully in demo "
            "mode. This report is simulated; disable Demo Mode with "
            "Ollama running for a real LLM-generated report."
        ),
        "message": "Final demo report generated.",
    })

    return {
        "task": user_task,
        "model": "demo-mode (simulated)",
        "trace": trace,
        "coordinator": coordinator,
        "plan": plan,
        "execution": execution,
        "validation": validation,
        "report": report,
        "total_attempts": 1,
        "final_status": validation["status"],
        "duration_seconds": round(time.time() - started, 1),
    }
