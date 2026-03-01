"""
checkpoint.py — Persiste el estado del grafo en disco para reanudar desde donde quedó.
Guarda un JSON por cada agente aprobado en .checkpoints/
"""
import json
import os
from datetime import datetime
from contracts.state_contract import State

CHECKPOINT_DIR = ".checkpoints"
CHECKPOINT_FILE = os.path.join(CHECKPOINT_DIR, "state.json")
CHECKPOINT_LOG  = os.path.join(CHECKPOINT_DIR, "history.jsonl")

# Orden del flujo para saber desde dónde continuar
AGENT_ORDER = [
    "requirements",
    "design",
    "architecture",
    "scrum",
    "spec",
    "dev",
    "review",
    "sdlc",
]


def save_checkpoint(state: State, completed_agent: str):
    """Guarda el estado actual después de que un agente fue aprobado."""
    os.makedirs(CHECKPOINT_DIR, exist_ok=True)

    data = state.model_dump()
    data["_completed_agent"] = completed_agent
    data["_saved_at"] = datetime.now().isoformat()

    # Estado principal (sobreescribe)
    with open(CHECKPOINT_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)

    # Historial (append)
    with open(CHECKPOINT_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "agent": completed_agent,
            "saved_at": data["_saved_at"],
            "total_cost_usd": state.total_cost_usd,
        }) + "\n")

    print(f"   💾 Checkpoint guardado: {completed_agent} → {CHECKPOINT_FILE}")


def load_checkpoint() -> tuple[State | None, str | None]:
    """
    Carga el último checkpoint guardado.
    Retorna (state, next_agent) o (None, None) si no hay checkpoint.
    """
    if not os.path.exists(CHECKPOINT_FILE):
        return None, None

    with open(CHECKPOINT_FILE, encoding="utf-8") as f:
        data = json.load(f)

    completed_agent = data.pop("_completed_agent", None)
    data.pop("_saved_at", None)

    try:
        state = State(**data)
    except Exception as e:
        print(f"⚠️  Error al cargar checkpoint: {e}")
        return None, None

    # Determinar el siguiente agente en el flujo
    if completed_agent in AGENT_ORDER:
        idx = AGENT_ORDER.index(completed_agent)
        next_agent = AGENT_ORDER[idx + 1] if idx + 1 < len(AGENT_ORDER) else None
    else:
        next_agent = AGENT_ORDER[0]

    return state, next_agent


def clear_checkpoint():
    """Borra el checkpoint actual (al terminar el flujo completo)."""
    if os.path.exists(CHECKPOINT_FILE):
        os.remove(CHECKPOINT_FILE)
        print("   🗑️  Checkpoint borrado (flujo completado).")


def checkpoint_status():
    """Muestra el estado del checkpoint actual si existe."""
    if not os.path.exists(CHECKPOINT_FILE):
        return None

    with open(CHECKPOINT_FILE, encoding="utf-8") as f:
        data = json.load(f)

    return {
        "completed_agent": data.get("_completed_agent"),
        "saved_at": data.get("_saved_at"),
        "total_cost_usd": data.get("total_cost_usd", 0),
    }