"""Manual end-to-end check against a real Ollama model.

Run from the project root:  python scripts/manual_llm_test.py
Requires Ollama running with qwen2.5:7b downloaded. Not part of the
unit-test suite (tests/), which runs offline with a mocked LLM.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


def main():
    from core.workflow import MultiAgentWorkflow


    workflow = MultiAgentWorkflow()

    task = """
    Plan a 3-day college hackathon for 50 students
    with a total budget of Rs. 20000.

    Include:
    1. A detailed schedule for all three days
    2. Food and refreshments
    3. Prize distribution
    4. Volunteer responsibilities
    5. Budget allocation
    6. Final event checklist
    """

    print("\n====================================")
    print("LLM MULTI-AGENT WORKFLOW TEST")
    print("====================================")

    result = workflow.run(task)

    print("\nUSER TASK:")
    print(result["task"])

    print("\nAGENT EXECUTION TRACE:")

    for event in result["trace"]:

        print("\n------------------------------------")
        print("AGENT:", event.get("agent"))
        print("STATUS:", event.get("status"))
        print("MESSAGE:", event.get("message", ""))

        if event.get("agent") == "Coordinator Agent":
            if "analysis" in event:
                print("\nCOORDINATOR ANALYSIS:")
                print(event["analysis"])

        if event.get("agent") == "Planning Agent":
            print("\nGENERATED PLAN:")

            for number, step in enumerate(
                event.get("steps", []), start=1
            ):
                print(f"{number}. {step}")

        if event.get("agent") == "Validation Agent":
            print("\nVALIDATION CHECKS:")

            for check in event.get("checks", []):
                print(check)

            print("\nFEEDBACK:")
            print(event.get("feedback", ""))

    print("\n====================================")
    print("FINAL RESULT")
    print("====================================")

    print("\nTOTAL ATTEMPTS:")
    print(result["total_attempts"])

    print("\nFINAL VALIDATION STATUS:")
    print(result["final_status"])

    print("\nFINAL REPORT:")
    print(result["report"]["report"])

    print("\n====================================")
    print("TEST COMPLETED")
    print("====================================")


if __name__ == "__main__":
    main()
