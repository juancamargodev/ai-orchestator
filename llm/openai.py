import json
from llm.base import LLMClient

class OpenAIClient(LLMClient):
    def __init__(self, client):
        self.client = client

    def invoke(self, *, system: str, user: str) -> dict:
        resp = self.client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            temperature=0
        )
        content = resp.choices[0].message.content
        return json.loads(content)