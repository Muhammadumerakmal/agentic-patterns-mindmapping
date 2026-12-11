import asyncio
import json
from types import SimpleNamespace

import pytest

import agents
import config
from agent_definitions import create_orchestrator_agent
from orchestrator import run_project_plan


WORKER_OUTPUTS = {
    "Planning Worker": "Planning contribution",
    "Development Worker": "Development contribution",
    "Testing Worker": "Testing contribution",
    "Documentation Worker": "Documentation contribution",
}


def set_fake_environment(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "test-model")


def test_missing_api_key_is_reported(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.setattr(config, "load_dotenv", lambda **kwargs: None)

    with pytest.raises(ValueError, match="GEMINI_API_KEY"):
        config.get_gemini_model()


def test_empty_project_idea_is_rejected():
    async def fake_runner(*args, **kwargs):
        raise AssertionError("The runner must not be called for empty input")

    with pytest.raises(ValueError, match="project idea"):
        asyncio.run(run_project_plan("  ", agent_runner=fake_runner))


def test_orchestrator_has_all_specialist_tools(monkeypatch):
    set_fake_environment(monkeypatch)
    orchestrator = create_orchestrator_agent()

    tool_names = {tool.name for tool in orchestrator.tools}
    assert tool_names == {
        "planning_worker",
        "development_worker",
        "testing_worker",
        "documentation_worker",
    }


def test_project_idea_is_passed_to_orchestrator(monkeypatch):
    set_fake_environment(monkeypatch)

    async def fake_runner(starting_agent, input, **kwargs):
        assert starting_agent.name == "AI Project Manager"
        assert input == "Build a family calendar application"
        assert kwargs["max_turns"] == 12
        return SimpleNamespace(final_output="Final project plan")

    plan = asyncio.run(
        run_project_plan(
            "Build a family calendar application",
            agent_runner=fake_runner,
        )
    )

    assert plan == "Final project plan"


def test_specialist_tools_are_genuinely_invoked(monkeypatch):
    set_fake_environment(monkeypatch)
    orchestrator = create_orchestrator_agent()
    invoked_workers = []

    async def fake_runner(starting_agent, input, **kwargs):
        if starting_agent.name in WORKER_OUTPUTS:
            invoked_workers.append(starting_agent.name)
            return SimpleNamespace(final_output=WORKER_OUTPUTS[starting_agent.name])
        if starting_agent.name == "AI Project Manager":
            contributions = []
            for tool in starting_agent.tools:
                output = await tool.on_invoke_tool(
                    None,
                    json.dumps({"input": input}),
                )
                contributions.append(output)
            return SimpleNamespace(
                final_output="Final report:\n" + "\n".join(contributions)
            )

        raise AssertionError(f"Unexpected agent: {starting_agent.name}")

    monkeypatch.setattr(agents.Runner, "run", staticmethod(fake_runner))

    plan = asyncio.run(run_project_plan(
        "Build a team task tracker",
        agent_runner=fake_runner,
    ))

    assert set(invoked_workers) == set(WORKER_OUTPUTS)
    assert "Planning contribution" in plan
    assert "Development contribution" in plan
    assert "Testing contribution" in plan
    assert "Documentation contribution" in plan


def test_unexpected_empty_output_is_rejected(monkeypatch):
    set_fake_environment(monkeypatch)

    async def fake_runner(starting_agent, input, **kwargs):
        return SimpleNamespace(final_output=None)

    with pytest.raises(RuntimeError, match="no project plan"):
        asyncio.run(run_project_plan("Build an inventory app", fake_runner))
