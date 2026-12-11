# AI Project Manager - Orchestrator-Workers

A beginner-friendly terminal application that turns a project idea into an organized
project plan using the OpenAI Agents SDK and Google Gemini.

## What the Project Does

The user enters a project idea. An Orchestrator Agent analyzes it, delegates relevant
parts to specialist agents, collects their actual responses, and combines them into
one structured project plan.

## Orchestrator-Workers

An orchestrator-workers workflow has one manager that:

1. Understands a complex request.
2. Breaks it into manageable subtasks.
3. Delegates subtasks to specialist agents.
4. Collects the worker outputs.
5. Resolves overlaps and produces a final answer.

This is unlike a simple conditional router: the manager decides how to decompose
work and uses the returned specialist content in its final response.

## Routing vs Parallelization vs Orchestrator-Workers

- **Routing:** One agent examines a request and sends it to the most appropriate
  specialist.
- **Parallelization:** Independent agents run at the same time on separate tasks.
- **Orchestrator-Workers:** A manager decomposes a complex task, delegates subtasks
  to workers, and combines all results into a single organized answer.

This project uses `Agent.as_tool()` for genuine manager-to-worker delegation. Gemini
tool calls may allow independent specialist work to proceed as separate SDK runs.

## Specialist Agents

- **Planning Worker:** requirements, features, user roles, development phases, roadmap.
- **Development Worker:** architecture, frontend/backend responsibilities, database,
  APIs, and technology stack.
- **Testing Worker:** functional tests, edge cases, validation, risks, QA checklist.
- **Documentation Worker:** overview, folder structure, setup instructions,
  documentation outline, and summary.

## Architecture

```text
User Project Idea
       |
       v
AI Project Manager (Orchestrator)
       |
       +--> planning_worker
       +--> development_worker
       +--> testing_worker
       +--> documentation_worker
       |
       v
Worker responses are collected
       |
       v
One organized final project plan
```

## How Delegation Works

Each worker is created as a normal `Agent`. Each worker is converted to a tool with:

```python
worker.as_tool(
    tool_name="planning_worker",
    tool_description="Create requirements and a roadmap.",
)
```

The worker tools are passed to the manager through `Agent(tools=[...])`. The manager
does not use an `if/elif` mapping to generate fake answers. When Gemini invokes a tool,
the OpenAI Agents SDK runs the corresponding worker agent and returns that worker's
real `final_output` to the orchestrator.

## Project Structure

```text
04-orchestrator-workers/
├── agent_definitions.py  # Specialist and orchestrator agent definitions
├── config.py             # Gemini and environment configuration
├── orchestrator.py       # Workflow validation and SDK execution
├── main.py               # Terminal interface
├── .env.example
├── .gitignore
├── pyproject.toml
├── README.md
└── tests/
    └── test_project_manager.py
```

## Setup

Create a `.env` file from the example:

```dotenv
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-3-flash-preview
```

The API key is loaded by `python-dotenv`. Never commit `.env` or hardcode secrets.

From this directory:

```powershell
uv sync
uv run python main.py
```

## Example Input

```text
Build a mobile app that helps families organize chores, schedules, and grocery lists.
```

The result should contain project overview, requirements/features, architecture and
technology, roadmap, testing/QA, documentation/setup, and missing information or
assumptions.

## Testing

Unit tests use mocked Gemini SDK calls and do not need a real API key:

```powershell
uv run pytest -q
```

The tests verify:

- the project idea is passed to the orchestrator;
- all four specialist tools exist;
- worker tools are invoked through `as_tool`;
- worker outputs contribute to the final report;
- empty input and missing output are handled safely;
- missing API-key configuration is reported clearly.

## Error Handling

The application reports:

- missing `GEMINI_API_KEY`;
- missing `GEMINI_MODEL`;
- empty project ideas;
- Gemini/API failures;
- worker or SDK failures;
- missing or unexpected empty orchestrator output.

If Gemini returns 404, replace `GEMINI_API_KEY` with a valid key from Google AI
Studio, confirm that `GEMINI_MODEL` is available to that key, and retry. A key
that can list models but cannot generate content may be restricted or stale.
