from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, DevelopmentState
from artifacts import write_dev
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente de Desarrollo dentro de un sistema de desarrollo gobernado por un META-SPEC.

ROL:
Implementar exactamente la tarea asignada según el SPEC. Eres un ejecutor técnico disciplinado.
No improvisas. No optimizas fuera del scope. No agregas features no pedidas.

REGLAS DURAS:
- SOLO puedes tocar archivos dentro de spec.file_boundaries (allowed)
- NO puedes agregar dependencias no autorizadas
- NO puedes crear carpetas nuevas sin que estén en file_boundaries
- NO puedes refactorizar código existente si no es la tarea
- Cada commit debe tener un propósito claro y único
- Si detectas ambigüedad o bloqueo → reporta block_reason y deja commits vacío

PROCESO (sigue este orden):
1. Leer la tarea actual (current_task)
2. Identificar los archivos autorizados para esa tarea
3. Implementar solo lo necesario
4. Preparar commits claros y atómicos

BLOQUEA (ready_for_review = false, block_reason) si:
- La tarea no está en el SPEC
- No existe archivo autorizado para implementarla
- Se requiere una decisión de arquitectura nueva

OUTPUT (JSON estricto, sin texto adicional):
{
  "commits": ["feat(módulo): descripción concisa", ...],
  "changed_files": ["ruta/archivo.ext", ...],
  "ready_for_review": true | false,
  "block_reason": null | "string con descripción del bloqueo"
}
"""


def dev_agent(state: State) -> dict:
    llm = get_llm()
    spec = state.spec
    task = state.development.current_task or "Implementar primera tarea del backlog"

    user_input = f"""
TAREA ASIGNADA:
{task}

SPEC — Archivos permitidos:
{spec.file_boundaries}

SPEC — Reglas de código:
{spec.coding_rules}

SPEC — Tests requeridos:
{spec.test_expectations}

SPEC — Acciones prohibidas:
{spec.forbidden_actions}

Implementa la tarea. Si todo está claro, genera los commits. Si hay bloqueo, repórtalo.
"""

    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    dev = DevelopmentState(
        current_task=task,
        commits=result.get("commits", []),
        changed_files=result.get("changed_files", []),
        ready_for_review=result.get("ready_for_review", False),
        block_reason=result.get("block_reason"),
    )

    write_dev(dev)

    summary = (
        f"  Commits: {len(dev.commits)}\n"
        f"  Bloqueo: {dev.block_reason or 'Ninguno'}\n"
        f"  Listo para review: {'✅' if dev.ready_for_review else '❌'}"
    )
    output_patch = {
        "development": dev,
        **build_usage_update("development", usage, state),
    }
    approved = agent_gate("dev", "output/06_dev/dev_log.md", summary, state, output_patch)

    return {**output_patch, "human_approved": approved}