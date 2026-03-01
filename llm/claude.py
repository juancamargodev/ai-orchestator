import json
from llm.base import LLMClient

# Precios claude-sonnet-4-5 (USD por token)
INPUT_COST_PER_TOKEN  = 3.00  / 1_000_000
OUTPUT_COST_PER_TOKEN = 15.00 / 1_000_000


class ClaudeClient(LLMClient):
    def __init__(self, client):
        self.client = client

    def invoke(self, *, system: str, user: str) -> tuple[dict, dict]:
        resp = self.client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=8192,
            system=system,
            messages=[{"role": "user", "content": user}],
            temperature=0,
        )

        raw = resp.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
            raw = raw.strip()
        # Limpiar posible bloque de cierre al final
        if raw.endswith("```"):
            raw = raw[:-3].strip()

        data = json.loads(raw)

        input_tokens  = resp.usage.input_tokens
        output_tokens = resp.usage.output_tokens
        cost = (input_tokens * INPUT_COST_PER_TOKEN) + (output_tokens * OUTPUT_COST_PER_TOKEN)

        usage = {
            "input_tokens":  input_tokens,
            "output_tokens": output_tokens,
            "cost_usd":      round(cost, 6),
        }

        return data, usage