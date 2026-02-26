import json
from llm.base import LLMClient

class ClaudeClient(LLMClient):
    def __init__(self, client):
        self.client = client

    def invoke(self, *, system: str, user: str) -> dict:
        resp = self.client.messages.create(
            model="claude-3-sonnet",
            system=system,
            messages=[{"role": "user", "content": user}],
            temperature=0
        )
        return json.loads(resp.content[0].text)