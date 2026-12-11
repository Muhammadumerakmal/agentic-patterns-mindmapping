import os

from agents import OpenAIChatCompletionsModel, set_tracing_disabled
from dotenv import load_dotenv
from openai import AsyncOpenAI


GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/openai/"


def get_gemini_model() -> OpenAIChatCompletionsModel:
    load_dotenv(encoding="utf-8-sig")

    api_key = os.getenv("GEMINI_API_KEY")
    model_id = os.getenv("GEMINI_MODEL")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. Add it to the .env file."
        )
    if not model_id:
        raise ValueError(
            "GEMINI_MODEL is missing. Add it to the .env file."
        )

    client = AsyncOpenAI(
        api_key=api_key,
        base_url=GEMINI_BASE_URL,
    )
    set_tracing_disabled(True)

    return OpenAIChatCompletionsModel(
        model=model_id,
        openai_client=client,
    )
