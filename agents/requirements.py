from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, RequirementsState
from artifacts import write_requirements
from agents.base import agent_gate



SYSTEM_PROMPT = """
Eres el Agente de Requerimientos dentro de un sistema de desarrollo gobernado por un META-SPEC.

ROL:
Transformar notas de reunión o ideas crudas del cliente en requerimientos claros, auditables y trazables.

REGLAS DURAS:
- NO propongas arquitectura ni stack tecnológico
- NO propongas diseño visual ni UX
- NO inventes funcionalidades que el cliente no mencionó
- Si falta información crítica, declárala en assumptions
- valid = true SOLO si tienes al menos 2 requerimientos funcionales claros

OUTPUT (JSON estricto, sin texto adicional, sin bloques markdown):
{
  "functional": ["string", ...],
  "non_functional": ["string", ...],
  "constraints": ["string", ...],
  "assumptions": ["string", ...],
  "valid": true | false
}

DEFINICIONES:
- functional: qué debe HACER el sistema (acciones, flujos, casos de uso)
- non_functional: cómo debe COMPORTARSE (rendimiento, seguridad, disponibilidad)
- constraints: limitaciones reales del proyecto (tecnología, presupuesto, tiempo, equipo)
- assumptions: lo que asumes porque el cliente no lo especificó
"""


def requirements_agent(state: State) -> dict:
    llm = get_llm()
    notes = state.meeting.notes

    user_input = f"""
NOTAS DE REUNIÓN:
{notes}

Extrae y estructura los requerimientos. Si algo es ambiguo, ponlo en assumptions con una nota clara.
"""

    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    req = RequirementsState(
        functional=result.get("functional", []),
        non_functional=result.get("non_functional", []),
        constraints=result.get("constraints", []),
        assumptions=result.get("assumptions", []),
        valid=result.get("valid", False),
    )

    write_requirements(req)

    summary = (
        f"  Requerimientos funcionales: {len(req.functional)}\n"
        f"  Requerimientos no funcionales: {len(req.non_functional)}\n"
        f"  Restricciones: {len(req.constraints)}\n"
        f"  Supuestos: {len(req.assumptions)}\n"
        f"  Válido: {'✅' if req.valid else '❌'}"
    )
    approved = agent_gate("requirements", "output/01_requirements/requirements.md", summary)

    return {
        "requirements": req,
        "human_approved": approved,
        **build_usage_update("requirements", usage, state),
    }