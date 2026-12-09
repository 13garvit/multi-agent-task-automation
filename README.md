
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
│   └── workflow.py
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
- Interactive Streamlit dashboard.
- Local LLM inference using Ollama.

## Testing

The project includes test files for evaluating the workflow:

- `test_workflow.py` – Tests the multi-agent workflow.
- `test_llm_workflow.py` – Tests the LLM-powered workflow.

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
