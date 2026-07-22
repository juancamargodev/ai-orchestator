from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, ScrumState
from artifacts import write_scrum
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente SCRUM dentro de un sistema de desarrollo gobernado por un META-SPEC.

ROL: Convertir requerimientos en trabajo ejecutable y trazable.

REGLAS DE CONCISIÓN (críticas para no exceder tokens):
- Épicas: máximo 5, una línea cada una
- User stories: máximo 8, formato corto "Como X, quiero Y, para Z"
- Backlog: máximo 10 items, una línea cada uno
- Tasks: máximo 10, una línea cada una
- Criterios de aceptación: máximo 8, formato "Dado X, Cuando Y, Entonces Z"
- approved = true si tienes al menos 1 épica, 3 user stories y criterios

OUTPUT (JSON estricto, sin texto adicional, sin bloques markdown):
{
  "epics": ["string", ...],
  "user_stories": ["Como [rol], quiero [acción], para [beneficio]", ...],
  "backlog": ["string", ...],
  "tasks": ["string", ...],
  "acceptance_criteria": ["Dado... Cuando... Entonces...", ...],
  "approved": true | false
}
"""

def scrum_agent(state: State) -> dict:
    llm = get_llm()
    req = state.requirements
    arch = state.architecture
    user_input = f"""
REQUERIMIENTOS FUNCIONALES: {req.functional}
STACK: {arch.tech_stack}

Genera el backlog priorizado. Sé conciso: máximo 5 épicas, 8 user stories, 10 backlog items.
"""
    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    scrum = ScrumState(
        epics=result.get("epics", []),
        user_stories=result.get("user_stories", []),
        backlog=result.get("backlog", []),
        tasks=result.get("tasks", []),
        acceptance_criteria=result.get("acceptance_criteria", []),
        approved=result.get("approved", False),
    )

    write_scrum(scrum)

    summary = (
        f"  Épicas: {len(scrum.epics)}\n"
        f"  User Stories: {len(scrum.user_stories)}\n"
        f"  Items en backlog: {len(scrum.backlog)}\n"
        f"  Tareas: {len(scrum.tasks)}\n"
        f"  Criterios de aceptación: {len(scrum.acceptance_criteria)}\n"
        f"  Aprobado: {'✅' if scrum.approved else '❌'}"
    )

    output_patch = {
        "scrum": scrum,
        **build_usage_update("scrum", usage, state),
    }
    approved = agent_gate("scrum", "output/04_scrum/backlog.md", summary, state, output_patch)

    return {**output_patch, "human_approved": approved}