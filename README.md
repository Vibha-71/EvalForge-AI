# EvalForge AI — Agent Evaluation Studio

A local-first AI engineering portfolio application for testing tool-enabled agents, inspecting their traces, measuring benchmark outcomes, and comparing agent implementations.

## Run on Windows (recommended)

1. Extract the ZIP to a normal folder, not inside the archive.
2. Install Python 3.11 or 3.12 if it is not already installed.
3. Open the extracted `EvalForge_AI` folder in VS Code.
4. Double-click `start_windows.bat` in File Explorer, or run it from the VS Code terminal:

```powershell
.\start_windows.bat
```

5. Wait for the terminal to display `Uvicorn running on http://127.0.0.1:8000`.
6. Open **http://127.0.0.1:8000** in your browser. Keep the terminal running.

The script creates a virtual environment and installs the four Python dependencies. On the first launch, an SQLite database is created, the twelve authored test cases are initialized and both offline agent variants are benchmarked using actual executions.

### Manual setup (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

You do not need to activate your virtual environment, change PowerShell execution policy, install Node.js, set up a database server, obtain an LLM API key or install Docker.

To stop: Ctrl+C in the terminal. To restart: run the final command again.

### macOS / Linux

```bash
chmod +x start.sh
./start.sh
```

Or manually:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python run.py
```

If port 8000 is already in use, set `PORT=8001` in a local `.env` file and open http://127.0.0.1:8001.

## What you can do

- **Overview:** actual benchmark history, pass rates, test count, latency and quality breakdown.
- **Agent playground:** execute real registered search, job detail and skill-gap tools; inspect structured JSON and conversation context.
- **Test suites:** create, edit, delete and select independent test cases with expected tool, required and forbidden job IDs, work mode, experience level and missing skills.
- **Evaluation runs:** run a chosen agent against the benchmark, explore per-case check outcomes, inspect traces, export the full immutable run to JSON.
- **Compare agents:** execute both offline variants on the same suite and compare measured quality.
- **Prompt versions:** store immutable reusable prompt instructions for optional LLM runs.
- **Tool registry:** inspect the allowlisted tool schemas and ten clearly fictional job records.
- **Conversation history:** reopen saved local conversations.
- **API:** Swagger documentation at http://127.0.0.1:8000/docs.

## Three agent modes

| Mode | Implementation |
| --- | --- |
| Keyword baseline | Deterministic keyword retrieval and limited tool routing; intentionally weak comparison baseline. |
| Guarded agent | Deterministic intent extraction, structured tool arguments, explicit search filters, context memory and tool allowlist. |
| LLM provider | Actual OpenAI-compatible chat-completion function calling, Pydantic structured outputs, provider-reported token usage and a bounded tool loop. Requires a compatible API key. |

The offline modes are **not LLMs**, and they do not claim to perform embedding-based semantic search. They provide a genuinely runnable test target without paid inference.

All job records and the sample candidate profile are fictional. Benchmark outputs are computed by the code on every run, not prefilled results. The 12 small authored cases validate specific behavior and are **not a scientifically representative dataset** or proof of production-level agent quality.

### Enable real LLM mode (optional)

Copy `.env.example` to `.env` and fill in:

```env
OPENAI_API_KEY=your_key_here
OPENAI_MODEL=gpt-4.1-mini
OPENAI_BASE_URL=https://api.openai.com/v1
```

The configured model must support chat completions, function calling and JSON output. Model availability depends on your provider/account. Restart the application; LLM provider becomes selectable. Sending an LLM-mode message or executing an LLM benchmark sends the prompt, context and permitted tool data to the configured provider. External API charges may apply. Never commit `.env` or enter confidential personal information in this demonstration. Provider mode is implemented but was not live-tested with a real API key.

## Architecture

```mermaid
flowchart LR
  UI[Browser dashboard] --> API[FastAPI REST API]
  API --> DB[(SQLite persistence)]
  API --> RUN[Evaluation runner]
  API --> AG[Agent runtime]
  RUN --> AG
  AG --> TOOLS[Validated tool registry]
  TOOLS --> DATA[Fictional job fixture]
  AG -. optional .-> LLM[OpenAI-compatible provider]
  RUN --> CHECKS[Independent checks]
  CHECKS --> DB
```

- Frontend: responsive HTML, CSS and JavaScript; served by the same Python process.
- Backend: FastAPI and Pydantic.
- Persistence: SQLite, parameterized statements, automatically initialized.
- AI: registered tools, constrained agent execution, optional provider integration.
- Quality: deterministic benchmark with execution, tool selection, retrieved-record grounding, expected job IDs, filters and missing skill checks.
- Deployment: Dockerfile and Compose configuration for local container runs; GitHub Actions for automated tests.

SQLite and a dependency-free frontend are intentional decisions for simple VS Code setup. This version is single-user/local-only, with no authentication. Do not expose it to the public internet as-is.

## Verification commands

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe benchmark.py
```

The benchmark command executes the same benchmark logic independently of the browser and prints measured results as JSON.

### Browser smoke test

1. Dashboard opens with two initial runs. Values are measured on your computer.
2. Click **Run agent comparison**; wait for both variants to finish.
3. Go to **Agent playground**; send "Tell me details about J102".
4. Send "What skills are missing?" and verify the returned skill gap contains llm and rag.
5. View the trace and structured output.
6. Create a test in **Test suites**, select it and run the selected case.
7. Open the result and export its JSON.
8. Reload the page, then open conversation history and verify persistence.

## Docker (optional)

Install Docker Desktop and run:

```bash
docker compose up --build
```

Open http://127.0.0.1:8000. The service is published on loopback only. The database is persisted in a named Docker volume.

## Project structure

```
EvalForge_AI/
  app/
    engine.py          # agents, tools, fixtures and evaluation logic
    db.py              # persistent repository
    main.py            # application REST API
    static/            # frontend HTML, CSS, JavaScript
  tests/               # engine and API tests
  docs/                # architecture and interview notes
  .vscode/             # VS Code launch configuration
  .github/workflows/   # continuous integration
  benchmark.py         # standalone evaluation command
  run.py               # local startup and environment loading
  requirements.txt
  start_windows.bat
  start.sh
  Dockerfile
  compose.yaml
```

## Important limitations and next steps

- The test fixture is small and synthetic; expand it with human-labelled scenarios.
- The offline agent intentionally uses rules, not an LLM or LangGraph.
- Prompt versions affect the optional LLM mode only.
- Grounding checks verify referenced job IDs against actual retrieved tool records; they do not establish the factual accuracy of every sentence.
- The latency measures the actual local agent runtime, not network or large-scale production serving.
- No PostgreSQL, Redis, RAGAS, vector indexing or OpenTelemetry dependency is needed or implemented in this local version.
- No authentication, background distributed workers or public deployment is provided. Add them before multi-user deployment.
- Live browser layout could not be verified in the build environment; use the smoke-test checklist.
- Docker configuration is included but was not built and run in the build environment.

## Portfolio description (only after reviewing and running)

**EvalForge AI – Agent Evaluation and Reliability Studio**

Implemented a FastAPI-based tool-calling agent evaluation platform with structured validation, persistent conversation context, configurable benchmark cases, trace inspection, agent comparison and reproducible quality metrics. Built a responsive web dashboard and optional OpenAI-compatible function-calling integration, with automated tests and local deployment configuration.
