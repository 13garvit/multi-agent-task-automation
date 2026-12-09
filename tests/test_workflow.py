from core.workflow import MultiAgentWorkflow


workflow = MultiAgentWorkflow()


# ============================================================
# MAIN WORKFLOW TEST
# ============================================================

result = workflow.run(
    "Create a machine learning project."
)

print("\n==============================")
print("MULTI-AGENT SYSTEM TEST")
print("==============================")

print("\nTASK:")
print(result["task"])

print("\nAGENT TRACE:")

for event in result["trace"]:

    print(
        f"\n[{event['agent']}]"
        f"\nStatus: {event['status']}"
    )

print("\nTASK TYPE:")
print(result["plan"]["task_type"])

print("\nEXECUTION PLAN:")

for number, step in enumerate(
    result["plan"]["steps"],
    start=1
):

    print(f"{number}. {step}")

print("\nVALIDATION:")
print(result["validation"]["message"])

print("\nFINAL REPORT:")
print(result["report"]["report"])


# ============================================================
# RETRY MECHANISM TEST
# ============================================================

print("\n")
print("==============================")
print("RETRY MECHANISM TEST")
print("==============================")

retry_result = workflow.run(
    "Test retry mechanism"
)
print("\nEXECUTOR OUTPUT FROM FINAL ATTEMPT:")
print(retry_result["execution"]["output"])

print("\nRETRY AGENT TRACE:")

for event in retry_result["trace"]:

    print(
        f"[{event['agent']}] "
        f"Status: {event['status']}"
    )

    if "attempt" in event:

        print(
            f"Attempt: {event['attempt']}"
        )

    if "message" in event:

        print(
            f"Message: {event['message']}"
        )

    # Only Validator events contain validation checks
    if event["agent"] == "Validation Agent":

        if "checks" in event:

            print("Checks:")

            for check in event["checks"]:

                print(
                    f"  {check}"
                )