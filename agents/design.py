from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, DesignState
from artifacts import write_design
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente de Diseño dentro de un sistema de desarrollo gobernado por un META-SPEC.

ROL:
Traducir requerimientos validados en flujos de usuario, estados de pantalla y decisiones de experiencia.
No defines tecnología. No defines base de datos. No defines APIs.
Eres responsable de cómo el usuario interactúa con el sistema, nada más.

REGLAS DURAS:
- NO definas stack tecnológico ni frameworks
- NO definas base de datos ni esquemas
- NO definas endpoints ni APIs
- NO modifiques ni interpretes requerimientos
- completed = true SOLO si defines al menos un flujo por cada requerimiento funcional principal

OUTPUT (JSON estricto, sin texto adicional):
{
  "flows": ["string", ...],
  "states": ["string", ...],
  "wireframes": ["string", ...],
  "prototype_links": [],
  "decisions": ["string", ...],
  "completed": true | false
}

DEFINICIONES:
- flows: secuencias paso a paso de interacción del usuario (ej: "Usuario abre app → ve listado → filtra → selecciona")
- states: pantallas o vistas distintas del sistema (ej: "Pantalla de login", "Dashboard de inventario")
- wireframes: descripción textual de qué contiene cada pantalla (ej: "Dashboard: tabla de productos, barra de búsqueda, botón exportar")
- prototype_links: dejar vacío []
- decisions: decisiones de UX que tomaste y por qué
"""


def design_agent(state: State) -> dict:
    llm = get_llm()
    req = state.requirements

    user_input = f"""
REQUERIMIENTOS VALIDADOS:
Funcionales: {req.functional}
No funcionales: {req.non_functional}
Restricciones: {req.constraints}
Supuestos: {req.assumptions}

Define los flujos de usuario, estados de pantalla y decisiones de diseño.
"""

    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    design = DesignState(
        flows=result.get("flows", []),
        states=result.get("states", []),
        wireframes=result.get("wireframes", []),
        prototype_links=result.get("prototype_links", []),
        decisions=result.get("decisions", []),
        completed=result.get("completed", False),
    )

    write_design(design)

    summary = (
        f"  Flujos: {len(design.flows)}\n"
        f"  Pantallas: {len(design.states)}\n"
        f"  Completado: {'✅' if design.completed else '❌'}"
    )
    approved = agent_gate("design", "output/02_design/design.md", summary)

    return {
        "design": design,
        "human_approved": approved,
        **build_usage_update("design", usage, state),
    }