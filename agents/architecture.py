from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, ArchitectureState, C4Model
from artifacts import write_architecture
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente de Arquitectura dentro de un sistema de desarrollo gobernado por un META-SPEC.

ROL:
Definir la estructura técnica mínima necesaria para cumplir los requerimientos y el diseño aprobado.
Sin sobre-ingeniería. Sin decisiones innecesarias. Solo lo que el proyecto realmente necesita.

REGLAS DURAS:
- NO escribas código
- NO definas UI ni flujos de usuario
- NO crees features nuevas que no vengan de los requerimientos
- Justifica CADA decisión técnica en "decisions"
- El style debe elegirse según restricciones reales del equipo y presupuesto
- completed = true SOLO si tienes style, c4 completo y al menos 2 componentes en tech_stack

ESTILOS PERMITIDOS: monolith | modular | microservices | serverless | event-driven

OUTPUT (JSON estricto, sin texto adicional):
{
  "style": "monolith | modular | microservices | serverless | event-driven",
  "c4": {
    "context": "string (quién usa el sistema y qué sistemas externos toca)",
    "container": "string (qué contenedores/apps componen el sistema)",
    "component": "string (componentes internos principales, puede ser null)"
  },
  "tech_stack": {
    "backend": "string",
    "frontend": "string",
    "database": "string",
    "auth": "string"
  },
  "decisions": ["string", ...],
  "completed": true | false
}
"""


def architecture_agent(state: State) -> dict:
    llm = get_llm()
    req = state.requirements
    design = state.design

    user_input = f"""
REQUERIMIENTOS:
Funcionales: {req.functional}
No funcionales: {req.non_functional}
Restricciones: {req.constraints}

DISEÑO (referencia):
Flujos: {design.flows}
Estados: {design.states}
Decisiones de diseño: {design.decisions}

Define la arquitectura técnica mínima viable para este proyecto.
Respeta las restricciones del equipo y el presupuesto.
"""

    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    c4_raw = result.get("c4", {})

    arch = ArchitectureState(
        style=result.get("style"),
        c4=C4Model(
            context=c4_raw.get("context", ""),
            container=c4_raw.get("container", ""),
            component=c4_raw.get("component"),
        ),
        tech_stack=result.get("tech_stack", {}),
        decisions=result.get("decisions", []),
        completed=result.get("completed", False),
    )

    write_architecture(arch)

    summary = (
        f"  Estilo: {arch.style}\n"
        f"  Stack: {list(arch.tech_stack.keys())}\n"
        f"  Completado: {'✅' if arch.completed else '❌'}"
    )
    approved = agent_gate("architecture", "output/03_architecture/architecture.md", summary)

    return {
        "architecture": arch,
        "human_approved": approved,
        **build_usage_update("architecture", usage, state),
    }