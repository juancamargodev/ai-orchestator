import os
from llm.claude import ClaudeClient
from llm.openai import OpenAIClient
from llm.gemini import GeminiClient


def get_llm():
    provider = os.getenv("LLM_PROVIDER", "claude")

    if provider == "claude":
        import anthropic
        client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        return ClaudeClient(client)

    if provider == "openai":
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        return OpenAIClient(client)

    if provider == "gemini":
        return GeminiClient(
            api_key=os.getenv("GEMINI_API_KEY"),
            model=os.getenv("GEMINI_MODEL", "gemini-2.0-flash"),
        )

    raise ValueError(f"Proveedor LLM no soportado: '{provider}'. Opciones: claude, openai, gemini")