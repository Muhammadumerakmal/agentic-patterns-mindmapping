import asyncio
import sys

from openai import APIError

from orchestrator import run_project_plan


async def main() -> None:
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    print("AI Project Manager")
    print("Type 'exit' or 'quit' to leave.\n")

    while True:
        try:
            project_idea = input("Enter your project idea:\n").strip()
        except EOFError:
            break

        if project_idea.lower() in {"exit", "quit"}:
            print("Goodbye.")
            break
        if not project_idea:
            print("Error: Please enter a project idea.\n")
            continue

        try:
            print("\n[ORCHESTRATION START]")
            print("Analyzing the idea and delegating work to specialist agents...")
            plan = await run_project_plan(project_idea)

            print("\n[ORCHESTRATION COMPLETE]")
            print("\n=== Final Project Plan ===")
            print(plan)
            print("\n==========================\n")
        except ValueError as error:
            print(f"Configuration error: {error}\n")
        except APIError as error:
            status_code = getattr(error, "status_code", None)
            if status_code == 404:
                print(
                    "Gemini API error (404): The endpoint or model was not "
                    "found. Verify that GEMINI_API_KEY is a valid Google AI "
                    "Studio API key and GEMINI_MODEL is enabled for that key.\n"
                )
            else:
                print(f"Gemini API error: {error}\n")
        except Exception as error:
            print(f"Unexpected orchestration error: {error}\n")


if __name__ == "__main__":
    asyncio.run(main())
