import json
import re
from llm.base import LLMClient

# Precios claude-sonnet-4-5 (USD por token)
INPUT_COST_PER_TOKEN  = 3.00  / 1_000_000
OUTPUT_COST_PER_TOKEN = 15.00 / 1_000_000


def _extract_json(raw: str) -> str:
    """Extrae el JSON del response limpiando markdown y texto extra."""
    raw = raw.strip()

    # Caso 1: está envuelto en ```json ... ```
    if "```json" in raw:
        match = re.search(r"```json\s*(.*?)\s*```", raw, re.DOTALL)
        if match:
            return match.group(1).strip()

    # Caso 2: está envuelto en ``` ... ```
    if raw.startswith("```"):
        parts = raw.split("```")
        for part in parts:
            part = part.strip()
            if part.startswith("json"):
                part = part[4:].strip()
            if part.startswith("{"):
                return part

    # Caso 3: buscar el primer { hasta el último } balanceado
    start = raw.find("{")
    if start == -1:
        return raw

    depth = 0
    in_string = False
    escape_next = False
    end = start

    for i, ch in enumerate(raw[start:], start):
        if escape_next:
            escape_next = False
            continue
        if ch == "\\" and in_string:
            escape_next = True
            continue
        if ch == '"' and not escape_next:
            in_string = not in_string
            continue
        if in_string:
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                end = i
                break

    return raw[start:end + 1]


class ClaudeClient(LLMClient):
    def __init__(self, client):
        self.client = client

    def _call(self, system: str, user: str):
        """Llama a la API y valida truncamiento."""
        resp = self.client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=16000,
            system=system,
            messages=[{"role": "user", "content": user}],
            temperature=0,
        )
        if resp.stop_reason == "max_tokens":
            raise ValueError(
                f"Respuesta truncada por max_tokens. "
                f"Output tokens: {resp.usage.output_tokens}. "
                f"Reducir prompt o límites de concisión."
            )
        return resp

    def _usage(self, resp) -> dict:
        input_tokens = resp.usage.input_tokens
        output_tokens = resp.usage.output_tokens
        cost = (input_tokens * INPUT_COST_PER_TOKEN) + (output_tokens * OUTPUT_COST_PER_TOKEN)
        return {"input_tokens": input_tokens, "output_tokens": output_tokens, "cost_usd": round(cost, 6)}

    def invoke_text(self, key: str, *, system: str, user: str) -> tuple[dict, dict]:
        """
        Invoca el LLM y retorna el texto crudo sin parsear JSON.
        Útil para respuestas con markdown largo que romperían el JSON.
        """
        resp = self._call(system, user)
        raw = resp.content[0].text.strip()
        return {key: raw}, self._usage(resp)

    def invoke(self, *, system: str, user: str) -> tuple[dict, dict]:
        resp = self._call(system, user)
        raw = resp.content[0].text
        clean = _extract_json(raw)

        try:
            data = json.loads(clean)
        except json.JSONDecodeError as e:
            pos = e.pos
            snippet = clean[max(0, pos-100):pos+100]
            raise ValueError(
                f"JSON inválido en posición {pos}.\n"
                f"Contexto: ...{snippet}...\n"
                f"Error original: {e}"
            )

        return data, self._usage(resp)