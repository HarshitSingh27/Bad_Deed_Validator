import os
from dataclasses import dataclass

from dotenv import load_dotenv


load_dotenv()


@dataclass
class LLMConfig:
    """Configuration for the LLM provider used to parse deeds."""

    api_key: str = os.getenv("OPENAI_API_KEY", "")
    model: str = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
    request_timeout_seconds: int = int(os.getenv("LLM_TIMEOUT_SECONDS", "30"))


@dataclass
class AppConfig:
    """Top-level application configuration."""

    llm: LLMConfig = LLMConfig()


def get_config() -> AppConfig:
    """
    Return the current application configuration.

    In a larger system this could be expanded to support multiple profiles
    or configuration sources.
    """

    return AppConfig()


