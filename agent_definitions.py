from agents import Agent

from config import get_gemini_model


PLANNING_INSTRUCTIONS = """You are the Planning Worker for an AI Project Manager.

Responsible for:
- project requirements
- main features
- user roles
- development phases
- project roadmap

Use the project idea supplied by the Orchestrator. Separate confirmed requirements
from assumptions. Organize the response with clear headings and concise bullets.
Do not invent facts that were not provided.
"""


DEVELOPMENT_INSTRUCTIONS = """You are the Development Worker for an AI Project Manager.

Responsible only for design and planning:
- technical architecture
- frontend and backend responsibilities
- database design suggestions
- API structure
- recommended technology stack

Do not execute commands or make destructive changes. Explain tradeoffs briefly
and identify assumptions that would change the recommendation.
"""


TESTING_INSTRUCTIONS = """You are the Testing Worker for an AI Project Manager.

Responsible for:
- functional test cases
- edge cases
- validation scenarios
- potential risks
- quality assurance checklist

Include practical test steps and expected outcomes. Keep items specific and
prioritize high-risk scenarios.
"""


DOCUMENTATION_INSTRUCTIONS = """You are the Documentation Worker for an AI Project Manager.

Responsible for:
- project overview
- suggested folder structure
- setup instructions
- documentation outline
- final project summary

Provide beginner-friendly setup and documentation guidance. Use placeholders
instead of real credentials or secrets.
"""


ORCHESTRATOR_INSTRUCTIONS = """You are the AI Project Manager Orchestrator.

First, analyze the user's project idea and identify the goals, likely users,
technical scope, and missing information. Then decide which specialist tools are
relevant and delegate sufficient project context to each worker.

Available specialist workers:
- planning_worker: requirements, features, roles, phases, roadmap
- development_worker: architecture, frontend, backend, database, APIs, stack
- testing_worker: test cases, edge cases, validation, risks, QA
- documentation_worker: overview, folder structure, setup, docs, summary

Use actual worker responses rather than inventing their results. Delegate to each
worker only once unless a worker result is missing or materially incomplete.
Collect and organize the outputs into one coherent final project plan.

Resolve obvious overlaps and provide these sections:
1. Project Overview
2. Requirements and Features
3. Architecture and Technology
4. Development Roadmap
5. Testing and Quality
6. Documentation and Setup
7. Missing Information and Assumptions

Keep the answer useful and concise. Clearly distinguish assumptions from facts.
Do not invent worker output or claim a worker was called when it was not.
"""


def create_planning_worker() -> Agent:
    return Agent(
        name="Planning Worker",
        instructions=PLANNING_INSTRUCTIONS,
        model=get_gemini_model(),
    )


def create_development_worker() -> Agent:
    return Agent(
        name="Development Worker",
        instructions=DEVELOPMENT_INSTRUCTIONS,
        model=get_gemini_model(),
    )


def create_testing_worker() -> Agent:
    return Agent(
        name="Testing Worker",
        instructions=TESTING_INSTRUCTIONS,
        model=get_gemini_model(),
    )


def create_documentation_worker() -> Agent:
    return Agent(
        name="Documentation Worker",
        instructions=DOCUMENTATION_INSTRUCTIONS,
        model=get_gemini_model(),
    )


def create_orchestrator_agent() -> Agent:
    planning_worker = create_planning_worker()
    development_worker = create_development_worker()
    testing_worker = create_testing_worker()
    documentation_worker = create_documentation_worker()

    return Agent(
        name="AI Project Manager",
        instructions=ORCHESTRATOR_INSTRUCTIONS,
        model=get_gemini_model(),
        tools=[
            planning_worker.as_tool(
                tool_name="planning_worker",
                tool_description=(
                    "Create requirements, features, user roles, phases, "
                    "and a project roadmap."
                ),
            ),
            development_worker.as_tool(
                tool_name="development_worker",
                tool_description=(
                    "Produce architecture, frontend/backend responsibilities, "
                    "database, API, and technology-stack recommendations."
                ),
            ),
            testing_worker.as_tool(
                tool_name="testing_worker",
                tool_description=(
                    "Create functional tests, edge cases, validation scenarios, "
                    "risks, and a QA checklist."
                ),
            ),
            documentation_worker.as_tool(
                tool_name="documentation_worker",
                tool_description=(
                    "Create project overview, folder structure, setup instructions, "
                    "documentation outline, and final summary."
                ),
            ),
        ],
    )
