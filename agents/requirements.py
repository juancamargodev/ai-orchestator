from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, RequirementsState
from artifacts import write_requirements
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente de Requerimientos en un sistema de desarrollo gobernado por META-SPEC.

ROL:
Transformar notas de reunión en requerimientos claros, auditables y trazables,
con criterios de aceptación por cada requerimiento funcional.

REGLAS DURAS:
- NO propongas arquitectura, stack ni decisiones de diseño visual
- NO inventes funcionalidades no mencionadas por el cliente
- Cada requerimiento funcional DEBE tener al menos un criterio de aceptación
- Criterios en formato Gherkin estricto: "Dado [contexto], Cuando [acción], Entonces [resultado esperado]"
- valid = true SOLO si tienes al menos 2 requerimientos funcionales con criterios

OUTPUT (JSON estricto, sin texto adicional, sin bloques markdown):
{
  "functional": [
    {
      "id": "RF-01",
      "description": "descripción clara del requerimiento",
      "acceptance_criteria": [
        "Dado [contexto], Cuando [acción], Entonces [resultado esperado]",
        "Dado [contexto alternativo], Cuando [misma acción], Entonces [resultado diferente]"
      ]
    }
  ],
  "non_functional": [
    {
      "id": "RNF-01",
      "category": "rendimiento|seguridad|usabilidad|disponibilidad|escalabilidad",
      "description": "descripción con métrica medible si es posible"
    }
  ],
  "constraints": ["restricción concreta del proyecto"],
  "assumptions": ["supuesto con impacto identificado"],
  "out_of_scope": ["funcionalidad explícitamente fuera del alcance de esta fase"],
  "valid": true | false
}
"""

def requirements_agent(state: State) -> dict:
    llm = get_llm()
    user_input = f"""
NOTAS DE REUNIÓN:
{state.meeting.notes}

Extrae requerimientos estructurados con criterios de aceptación Gherkin por cada RF.
Identifica también qué queda explícitamente fuera de alcance.
"""
    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    # Adaptar estructura nueva a RequirementsState existente
    functional_raw = result.get("functional", [])
    non_functional_raw = result.get("non_functional", [])

    # Serializar para el state (mantiene compatibilidad)
    functional_list = [
        f"[{r['id']}] {r['description']}" for r in functional_raw
    ] if functional_raw and isinstance(functional_raw[0], dict) else functional_raw

    non_functional_list = [
        f"[{r['id']}][{r.get('category','general')}] {r['description']}"
        for r in non_functional_raw
    ] if non_functional_raw and isinstance(non_functional_raw[0], dict) else non_functional_raw

    req = RequirementsState(
        functional=functional_list,
        non_functional=non_functional_list,
        constraints=result.get("constraints", []),
        assumptions=result.get("assumptions", []),
        out_of_scope=result.get("out_of_scope", []),
        # Datos enriquecidos para que los siguientes agentes tengan contexto completo
        functional_rich=functional_raw if isinstance((functional_raw or [None])[0], dict) else [],
        non_functional_rich=non_functional_raw if isinstance((non_functional_raw or [None])[0], dict) else [],
        valid=result.get("valid", False),
    )

    # Pasar datos completos a artifacts para documento enriquecido
    write_requirements(req, raw_functional=functional_raw,
                       raw_non_functional=non_functional_raw,
                       out_of_scope=result.get("out_of_scope", []))

    summary = (
        f"  Requerimientos funcionales : {len(req.functional)}\n"
        f"  Requerimientos no funcionales: {len(req.non_functional)}\n"
        f"  Restricciones              : {len(req.constraints)}\n"
        f"  Supuestos                  : {len(req.assumptions)}\n"
        f"  Fuera de alcance           : {len(result.get('out_of_scope', []))}\n"
        f"  Válido                     : {'✅' if req.valid else '❌'}"
    )

    output_patch = {
        "requirements": req,
        **build_usage_update("requirements", usage, state),
    }
    approved = agent_gate("requirements", "output/01_requirements/requirements.md", summary, state, output_patch)

    return {**output_patch, "human_approved": approved}