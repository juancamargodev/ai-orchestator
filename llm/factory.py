import os
from llm.openai import OpenAIClient
from llm.gemini import GeminiClient
from llm.claude import ClaudeClient

def get_llm():
    provider = os.getenv("LLM_PROVIDER")

    if provider == "openai":
        return OpenAIClient(...)
    if provider == "gemini":
        return GeminiClient(...)
    if provider == "claude":
        return ClaudeClient(...)

    raise ValueError("Proveedor LLM no soportado")