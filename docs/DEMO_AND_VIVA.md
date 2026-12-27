# Demo & Viva Notes

## Before the demo (5 minutes)

1. Start Ollama and confirm the model is present: `ollama list`
   (pull it if needed: `ollama pull qwen2.5:7b`).
2. Activate the virtual environment and start the app:
   `streamlit run frontend/app.py`
3. Check the sidebar shows **Ollama ready**. If it shows an error, the
   message tells you exactly what to fix.
4. Run one sample task end-to-end before presenting, so the model is
   loaded in memory and the live run is faster.

## Suggested demo flow (about 5 minutes)

1. **Problem**: a single LLM reply is unplanned and unchecked. This system
   splits the work across five specialised agents.
2. For a live demo, select **qwen2.5:3b** in the sidebar (much faster
   on a laptop; download it beforehand) and pick the **Quick demo**
   sample task. The detailed hackathon task on 7B can take 20+ minutes
   and is better shown as a pre-run result. Click *Execute Workflow*.
3. Point at the live status as each agent runs: Coordinator → Planner →
   Executor → Validator → Reporter.
4. Walk the tabs: Coordinator analysis (JSON), Planner steps, Executor
   output, Validator checks, Final Report, and the full Execution Trace.
5. If validation failed on attempt 1, show the retry event in the trace —
   the Executor received the Validator's feedback and revised its output.
6. Download the final report and the JSON trace as the export feature.
7. Optionally run the offline tests live: `python -m unittest discover -s tests -v`

## Likely viva questions

**Why five agents instead of one prompt?**
Separation of concerns: analysis, planning, execution, quality assurance
and reporting are different jobs. Each agent has a focused prompt, its
output is structured, and the Validator can reject the Executor's work —
something a single response cannot do to itself.

**How do the agents communicate?**
Through structured Python dictionaries (JSON from the LLM for the
Coordinator, Planner and Validator). The workflow orchestrator in
`core/workflow.py` passes each agent's output to the next and records
every step in an execution trace.

**What happens when validation fails?**
The Validator returns checks, missing requirements, errors and specific
corrections. The workflow sends that feedback back to the Executor for a
second attempt (maximum two attempts), then the Reporter presents the
result honestly, including a failed validation status.

**What if the LLM returns invalid JSON or Ollama is down?**
All LLM access goes through `core/llm.py`. It tolerates code fences and
surrounding prose, retries once with a repair prompt, fills safe defaults
for missing fields, and raises a clear, user-readable error if Ollama or
the model is unavailable. The sidebar health check surfaces this before
a run starts.

**Why Ollama + Qwen 2.5 7B?**
Fully local inference: no API cost, no data leaving the machine, and it
works offline once the model is downloaded. The model is configurable via
the `OLLAMA_MODEL` environment variable.

**How is it tested?**
13 unit tests run offline with a mocked LLM (`tests/`), covering the
happy path, the retry loop, max-attempt behaviour, empty-task rejection,
JSON repair and agent robustness. `scripts/manual_llm_test.py` is the
manual end-to-end check against a real model.

**Limitations / future work**
Output quality depends on the local model; validation is LLM-based, so it
can miss subtle errors; execution is text generation, not real tool use.
Future work: tool/API integrations, persistent history, more LLM
providers, and cloud deployment.
