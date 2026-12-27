
import json
import streamlit as st
import sys
import os

# --------------------------------------------------
# PROJECT IMPORTS
# --------------------------------------------------

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

from core.demo import run_demo_workflow
from core.llm import DEFAULT_MODEL, check_ollama
from core.workflow import MultiAgentWorkflow


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="NEXUS AI | Multi-Agent Automation",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

* {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: #0b1020;
    color: #eef2ff;
}

header[data-testid="stHeader"] {
    background: transparent;
}

.block-container {
    max-width: 1450px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

section[data-testid="stSidebar"] {
    background: #101729;
    border-right: 1px solid #263451;
}

section[data-testid="stSidebar"] * {
    color: #e2e8f0;
}

.main-title {
    font-size: 36px;
    font-weight: 800;
    letter-spacing: -1.2px;
    background: linear-gradient(90deg, #ffffff, #91aaff, #b99aff);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

.subtitle {
    color: #9aa9c6;
    font-size: 15px;
    margin-top: 5px;
}

.section-label {
    color: #91aaff;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1.5px;
    margin-bottom: 10px;
}

.agent-card {
    background: #151f35;
    border: 1px solid #2c3b5c;
    border-radius: 14px;
    padding: 17px;
    min-height: 105px;
    margin-bottom: 10px;
}

.agent-name {
    font-size: 15px;
    font-weight: 700;
    color: #ffffff;
}

.agent-description {
    font-size: 12px;
    color: #9aa9c6;
    margin-top: 6px;
}

div[data-testid="stTextArea"] textarea {
    background: #151f35;
    color: white;
    border: 1px solid #354566;
    border-radius: 12px;
}

div[data-testid="stButton"] button {
    background: linear-gradient(100deg, #526ff5, #875cf6);
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 600;
    min-height: 43px;
}

div[data-testid="stButton"] button:hover {
    border: 1px solid #a8b9ff;
    box-shadow: 0 0 20px #526ff555;
}

div[data-testid="stDownloadButton"] button {
    background: #202d49;
    color: white;
    border: 1px solid #405477;
    border-radius: 10px;
}

div[data-testid="stMetric"] {
    background: #151f35;
    border: 1px solid #2c3b5c;
    padding: 17px;
    border-radius: 14px;
}

div[data-testid="stMetricValue"] {
    color: #a9baff;
}

div[data-testid="stTabs"] button {
    color: #aab8d2;
    font-weight: 600;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #9db4ff;
    border-bottom-color: #829bff;
}

div[data-testid="stExpander"] {
    background: #151f35;
    border: 1px solid #2c3b5c;
    border-radius: 12px;
}

div[data-testid="stAlert"] {
    border-radius: 12px;
}

.stCodeBlock {
    border-radius: 12px;
}

hr {
    border-color: #293652;
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🤖 NEXUS AI")

    st.caption("MULTI-AGENT AUTOMATION SYSTEM")

    st.divider()

    st.markdown("### AI Configuration")

    selected_model = st.selectbox(
        "Model",
        ["qwen2.5:7b", "qwen2.5:3b"],
        index=0 if DEFAULT_MODEL == "qwen2.5:7b" else 1,
        help="7B = better quality, slower. 3B = much faster, "
             "recommended for a live demo on a laptop. "
             "Download it once with: ollama pull qwen2.5:3b",
    )

    st.markdown("### System Status")

    ollama_ok, ollama_message = check_ollama(model=selected_model)

    if ollama_ok:
        st.success(ollama_message)
    else:
        st.error(ollama_message)
        st.caption("Start Ollama, then refresh this page.")
    st.write("**Runtime:** Ollama")
    st.write("**Processing:** Local LLM")

    st.divider()

    st.markdown("### Agent Architecture")

    sidebar_agents = [
        ("01", "Coordinator"),
        ("02", "Planner"),
        ("03", "Executor"),
        ("04", "Validator"),
        ("05", "Reporter")
    ]

    for number, name in sidebar_agents:

        st.markdown(
            f"**{number}**  {name} Agent"
        )

    st.divider()

    st.markdown("### Workflow Settings")

    st.write("Maximum execution attempts: **2**")

    demo_mode = st.toggle(
        "Demo mode (no Ollama needed)",
        value=not ollama_ok,
        help="Simulated agent outputs so the interface can be explored "
             "without Ollama. Turn off for the real LLM pipeline.",
    )

    if demo_mode:
        st.info("Demo mode ON: outputs are simulated and labelled. "
                "Turn it off (with Ollama running) for real results.")

    st.caption("Powered by Python, Streamlit and Ollama")

    history = st.session_state.get("history", [])

    if history:

        st.divider()
        st.markdown("### Session History")

        for item in reversed(history):
            st.caption(
                f"{item['final_status'].upper()} · "
                f"{item['total_attempts']} attempt(s) · {item['task'][:60]}"
            )

    if st.button("Clear Session", use_container_width=True):

        st.session_state.pop("result", None)
        st.session_state.pop("history", None)
        st.rerun()


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">Intelligence, orchestrated.</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">An intelligent multi-agent system '
    'for task analysis, planning, execution and validation.</div>',
    unsafe_allow_html=True
)

st.write("")
st.divider()


# --------------------------------------------------
# TASK INPUT
# --------------------------------------------------

st.markdown(
    '<div class="section-label">TASK WORKSPACE</div>',
    unsafe_allow_html=True
)

st.markdown("### What would you like to accomplish?")

SAMPLE_TASKS = {
    "Choose a sample task...": "",
    "Quick demo - 7-day study plan (fastest)": (
        "Create a 7-day study plan for Data Structures, 1 hour per day. "
        "Present a table with exactly 7 rows labelled Day 1 to Day 7, "
        "with columns: Day, Topic, Practice Questions. In the Practice "
        "Questions column write 2 actual questions per day, each ending "
        "with a question mark. Keep it concise."
    ),
    "1-day workshop with budget": (
        "Plan a 1-day college tech workshop for 40 students with a "
        "budget of Rs. 5000. Include the schedule, topics, budget "
        "allocation and a final checklist. Keep it concise."
    ),
    "Hackathon plan (detailed, slower)": (
        "Plan a 3-day college hackathon for 50 students with a total "
        "budget of Rs. 20000. Include a detailed schedule for all three "
        "days, food and refreshments, prize distribution, volunteer "
        "responsibilities, budget allocation and a final event checklist."
    ),
    "Machine learning project": (
        "Develop a machine learning project for insurance fraud "
        "detection using Python and Random Forest. Include the dataset, "
        "preprocessing, model training, evaluation metrics and deployment."
    ),
    "Exam study plan": (
        "Create a 14-day study plan for Data Structures and Algorithms, "
        "2 hours per day, covering arrays, linked lists, trees, graphs "
        "and dynamic programming, with daily practice questions."
    ),
}

sample = st.selectbox("Sample tasks", list(SAMPLE_TASKS))

if sample != "Choose a sample task..." and \
        st.session_state.get("loaded_sample") != sample:
    st.session_state["task_text"] = SAMPLE_TASKS[sample]
    st.session_state["loaded_sample"] = sample

user_task = st.text_area(
    "Task description",
    key="task_text",
    height=145,
    placeholder=(
        "Describe your task here...\n\n"
        "Example: Develop a machine learning project "
        "for insurance fraud detection using Python "
        "and Random Forest."
    ),
    label_visibility="collapsed"
)

col1, col2 = st.columns([1, 4])

with col1:

    run_button = st.button(
        "✦ Execute Workflow",
        type="primary",
        use_container_width=True
    )

with col2:

    st.caption(
        "Your request will be processed by five specialized AI agents."
    )


# --------------------------------------------------
# WORKFLOW EXECUTION
# --------------------------------------------------

if run_button:

    if not user_task.strip():

        st.warning("Please enter a task before executing.")

    else:

        try:

            progress = st.progress(0)
            status_text = st.empty()

            stage_progress = {
                "Coordinator Agent": 15,
                "Planning Agent": 35,
                "Execution Agent": 60,
                "Validation Agent": 80,
                "Reporting Agent": 95,
            }

            def on_progress(event):
                percent = stage_progress.get(event["agent"], 50)
                if event["status"] == "running":
                    progress.progress(percent)
                    status_text.info(
                        f"{event['agent']}: {event['message']}"
                    )
                elif event["status"] == "retrying":
                    status_text.warning(event["message"])

            if demo_mode:
                result = run_demo_workflow(
                    user_task, progress_callback=on_progress
                )
            else:
                workflow = MultiAgentWorkflow(model=selected_model)
                result = workflow.run(
                    user_task, progress_callback=on_progress
                )

            progress.progress(100)
            status_text.success("Workflow execution completed.")

            st.session_state["result"] = result
            st.session_state.setdefault("history", []).append({
                "task": result["task"],
                "final_status": result["final_status"],
                "total_attempts": result["total_attempts"],
            })

        except Exception as e:

            st.error(f"Workflow execution failed: {e}")
            with st.expander("Troubleshooting"):
                st.markdown(
                    "1. Make sure **Ollama** is running on this machine.\n"
                    f"2. Download the model: `ollama pull {selected_model}`\n"
                    "3. Check the sidebar status shows Ollama as ready, "
                    "then run the workflow again."
                )


# --------------------------------------------------
# RESULTS DASHBOARD
# --------------------------------------------------

if "result" in st.session_state:

    result = st.session_state["result"]

    st.write("")
    st.divider()

    st.markdown(
        '<div class="section-label">WORKFLOW ANALYTICS</div>',
        unsafe_allow_html=True
    )

    st.markdown("### Execution Overview")

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        st.metric(
            "AI Agents",
            "05",
            "Specialized agents"
        )

    with c2:

        st.metric(
            "Execution Attempts",
            result["total_attempts"],
            "Maximum 2 attempts"
        )

    with c3:

        status = result["final_status"].upper()

        st.metric(
            "Validation Status",
            status
        )

    with c4:

        st.metric(
            "Time Taken",
            f"{result.get('duration_seconds', '-')}s",
            result.get("model", "")
        )

    st.write("")
    st.markdown("### Agent Pipeline")

    agent_info = [
        ("🎯", "Coordinator", "Task analysis"),
        ("📋", "Planner", "Execution strategy"),
        ("⚡", "Executor", "Task generation"),
        ("🛡️", "Validator", "Quality assurance"),
        ("📄", "Reporter", "Final reporting")
    ]

    for start in range(0, 5, 3):

        cols = st.columns(3)

        for col, agent in zip(
            cols,
            agent_info[start:start + 3]
        ):

            with col:

                icon, name, description = agent

                st.markdown(
                    f"""
                    <div class="agent-card">
                        <div style="font-size:23px">{icon}</div>
                        <div class="agent-name">{name} Agent</div>
                        <div class="agent-description">{description}</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

    st.divider()

    # --------------------------------------------------
    # RESULT TABS
    # --------------------------------------------------

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "🎯 Coordinator",
        "📋 Planner",
        "⚡ Executor",
        "🛡️ Validator",
        "📄 Final Report",
        "🔄 Execution Trace"
    ])

    # COORDINATOR

    with tab1:

        st.markdown("### Coordinator Analysis")

        st.caption(
            "Understanding the user's objective and requirements."
        )

        st.json(result["coordinator"]["analysis"])


    # PLANNER

    with tab2:

        st.markdown("### Execution Plan")

        plan = result["plan"]

        st.markdown("**Objective**")

        st.write(plan["objective"])

        st.markdown("**Task Category**")

        st.write(plan["task_type"])

        st.markdown("**Execution Steps**")

        for i, step in enumerate(plan["steps"], 1):

            with st.container(border=True):

                st.markdown(f"**Step {i}**")

                st.write(step)

        st.markdown("**Required Resources**")

        st.write(plan["required_resources"])

        st.markdown("**Expected Output**")

        st.write(plan["expected_output"])


    # EXECUTOR

    with tab3:

        st.markdown("### Generated Output")

        execution = result["execution"]

        st.caption(
            f"Execution attempt: {execution['attempt']}"
        )

        st.markdown(execution["output"])


    # VALIDATOR

    with tab4:

        st.markdown("### Quality Assurance")

        validation = result["validation"]

        if validation["status"] == "passed":

            st.success("Validation Passed")

        else:

            st.error("Validation Failed")

        st.markdown("#### Validation Checks")

        for check in validation["checks"]:

            with st.expander(
                check.get("criterion", "Validation Check")
            ):

                if check.get("status") == "passed":

                    st.success("PASSED")

                else:

                    st.error("FAILED")

                st.write(
                    check.get("explanation", "")
                )

        st.markdown("#### Missing Requirements")

        if validation["missing_requirements"]:

            for item in validation["missing_requirements"]:

                st.write("❌", item)

        else:

            st.write("No missing requirements reported.")

        st.markdown("#### Identified Errors")

        if validation["errors"]:

            for error in validation["errors"]:

                st.write("⚠️", error)

        else:

            st.write("No errors reported.")

        st.markdown("#### Feedback")

        st.info(validation["feedback"])


    # REPORTER

    with tab5:

        st.markdown("### Final Project Report")

        if validation["status"] == "passed":

            st.success("Output passed validation.")

        else:

            st.warning(
                "Output did not pass validation. "
                "Review the validation findings below."
            )

        st.markdown(
            result["report"]["report"]
        )


    # EXECUTION TRACE

    with tab6:

        st.markdown("### Agent Activity Log")

        for i, event in enumerate(result["trace"], 1):

            agent = event.get("agent", "System")

            status = event.get("status", "unknown")

            with st.expander(
                f"{i}. {agent} — {status.upper()}"
            ):

                st.write(
                    event.get(
                        "message",
                        "No message available."
                    )
                )

                st.json(event)


    # --------------------------------------------------
    # DOWNLOAD
    # --------------------------------------------------

    st.divider()

    st.markdown("### Export Results")

    report_text = result["report"]["report"]

    export_col1, export_col2 = st.columns(2)

    with export_col1:
        st.download_button(
            label="⬇ Download Final Report",
            data=report_text,
            file_name="NEXUS_AI_Final_Report.md",
            mime="text/markdown",
            use_container_width=True
        )

    with export_col2:
        st.download_button(
            label="⬇ Download Full Trace (JSON)",
            data=json.dumps(result, indent=2, default=str),
            file_name="NEXUS_AI_Execution_Trace.json",
            mime="application/json",
            use_container_width=True
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.write("")
st.divider()

st.markdown(
    """
    <div style="text-align:center; color:#71809e; font-size:12px;">
        NEXUS AI · MULTI-AGENT TASK AUTOMATION SYSTEM<br>
        Built with Python · Streamlit · Ollama · Qwen 2.5 7B
    </div>
    """,
    unsafe_allow_html=True
)
