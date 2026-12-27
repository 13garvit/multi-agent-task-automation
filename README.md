
# Multi-Agent Task Automation System

An LLM-powered multi-agent system designed to automate task understanding, planning, execution, validation, and reporting through five specialized AI agents.

## Overview

The Multi-Agent Task Automation System processes user requests through a structured workflow in which multiple specialized agents collaborate to generate and validate task-specific outputs.

Instead of relying on a single LLM response, the system divides responsibilities across five agents, each handling a different stage of execution.

The project is built using Python, Streamlit, Ollama, and the Qwen 2.5 7B language model.

## System Architecture

### 1. Coordinator Agent
- Analyzes the user's request.
- Identifies objectives and task categories.
- Extracts deliverables and constraints.
- Identifies relevant technologies and resources.

### 2. Planning Agent
- Converts the request into a structured execution plan.
- Generates logical and sequential steps.
- Identifies required resources.
- Defines expected outputs.

### 3. Execution Agent
- Executes the generated plan.
- Produces the requested deliverables.
- Incorporates validation feedback when improvements are required.

### 4. Validation Agent
- Evaluates the generated output.
- Checks relevance, completeness, correctness, and constraint compliance.
- Identifies missing requirements and errors.
- Provides corrective feedback when validation fails.

### 5. Reporting Agent
- Organizes execution results.
- Summarizes the workflow.
- Presents the final output and validation status.

## Workflow

1. User submits a task through the Streamlit interface.
2. Coordinator analyzes the request.
3. Planner generates an execution plan.
4. Executor generates the requested deliverable.
5. Validator evaluates the output.
6. If validation fails, feedback is sent to the Executor for another attempt.
7. Reporter generates the final report.

The system supports up to two execution attempts through its feedback-driven retry mechanism.

## Technology Stack

- **Programming Language:** Python
- **Frontend:** Streamlit
- **LLM Runtime:** Ollama
- **Language Model:** Qwen 2.5 7B
- **Data Format:** JSON
- **Testing:** Python unittest

## Project Structure

```text
multi-agent-task-automation/
│
├── agents/
│   ├── __init__.py
│   ├── coordinator.py
│   ├── planner.py
│   ├── executor.py
│   ├── validator.py
│   └── reporter.py
│
├── core/
│   ├── __init__.py
│   ├── llm.py          # shared Ollama access, JSON parsing, health check
│   └── workflow.py     # orchestrates the five agents + retry loop
│
├── frontend/
│   └── app.py
│
├── tests/
│   ├── __init__.py
│   ├── test_workflow.py
│   └── test_llm_workflow.py
│
├── requirements.txt
├── test_ollama.py
└── .gitignore
```

## Installation and Setup

### Prerequisites
- Python 3
- Git
- Ollama

### 1. Clone the repository

```bash
git clone https://github.com/13garvit/multi-agent-task-automation.git
```

### 2. Navigate to the project directory

```bash
cd multi-agent-task-automation
```

### 3. Create a virtual environment

```bash
python3 -m venv .venv
```

### 4. Activate the virtual environment

```bash
source .venv/bin/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Download the language model

```bash
ollama pull qwen2.5:7b
```

Make sure Ollama is running before starting the application.

### 7. Run the application

```bash
streamlit run frontend/app.py
```

The application will be available at:

http://localhost:8501

## Key Features

- Multi-agent task decomposition.
- LLM-powered task planning and execution.
- Specialized agents with clearly defined responsibilities.
- Automated output validation.
- Feedback-driven execution retries.
- Structured execution traces.
- Interactive Streamlit dashboard with live per-agent progress.
- Real Ollama/model health check in the sidebar.
- Built-in sample tasks, session history, and report + JSON trace export.
- **Demo mode**: a clearly-labelled simulated workflow (sidebar toggle,
  on automatically when Ollama is unavailable) so the interface can be
  opened and explored without the model. Turn it off for real results.
- Robust LLM handling: JSON repair retry, safe defaults for missing
  fields, and clear error messages when Ollama is unavailable.
- Local LLM inference using Ollama.

## Configuration

| Environment variable | Default | Purpose |
| --- | --- | --- |
| `OLLAMA_MODEL` | `qwen2.5:7b` | Model used by every agent |
| `OLLAMA_HOST` | Ollama default | Ollama server address, if not local default |

## Testing

The unit tests run **offline** with a mocked LLM — no Ollama or model
download needed:

```bash
python -m unittest discover -s tests -v
```

They cover the full workflow, the validation retry loop, max-attempt
behaviour, JSON parsing/repair, and agent robustness against missing or
malformed model output.

For a manual end-to-end check against the real model (Ollama must be
running):

```bash
python scripts/manual_llm_test.py
python test_ollama.py
```

## Troubleshooting

- **Sidebar says Ollama is not reachable** — start the Ollama app/service,
  then refresh the page.
- **Model not downloaded** — run `ollama pull qwen2.5:7b`.
- **Runs feel slow** — generation is capped per agent and the context
  window is kept small, but a 7B model on a laptop still takes minutes
  for detailed tasks. For a live demo, select **qwen2.5:3b** in the
  sidebar (download once: `ollama pull qwen2.5:3b`) and use the
  *Quick demo* sample task; keep 7B for detailed offline runs.

## Current Limitations

- Requires a local Ollama installation and a compatible language model.
- Output quality depends on the language model.
- Automated validation may not identify every factual or technical error.
- The execution workflow currently supports a maximum of two attempts.

## Future Enhancements

- Integration with additional LLM providers.
- More advanced validation mechanisms.
- External tool and API integrations.
- Persistent execution history.
- Cloud deployment and remote accessibility.

## Author

**Garvit Anand**

B.Tech – Computer Science and Engineering (AI & ML)

GitHub: [13garvit](https://github.com/13garvit)

---

*Developed as an academic project exploring multi-agent collaboration, LLM-powered task automation, and automated output validation.*
