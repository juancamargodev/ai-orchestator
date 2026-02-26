import json
from llm.base import LLMClient

class GeminiClient(LLMClient):
    def __init__(self, model):
        self.model = model

    def invoke(self, *, system: str, user: str) -> dict:
        resp = self.model.generate_content(
            f"SYSTEM:\n{system}\n\nINPUT:\n{user}"
        )
        return json.loads(resp.text)