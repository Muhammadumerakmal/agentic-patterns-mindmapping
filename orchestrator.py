from collections.abc import Awaitable, Callable
from typing import Any

from agents import Runner

from agent_definitions import create_orchestrator_agent


AgentRunner = Callable[..., Awaitable[Any]]


async def run_project_plan(
    project_idea: str,
    agent_runner: AgentRunner = Runner.run,
) -> str:
    idea = project_idea.strip()
    if not idea:
        raise ValueError("A project idea is required.")

    orchestrator = create_orchestrator_agent()
    result = await agent_runner(orchestrator, input=idea, max_turns=12)
    final_output = getattr(result, "final_output", None)

    if final_output is None:
        raise RuntimeError("The Orchestrator returned no project plan.")
    if not isinstance(final_output, str) or not final_output.strip():
        raise RuntimeError("The Orchestrator returned an unexpected empty result.")

    return final_output
