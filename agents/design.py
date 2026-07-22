from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, DesignState
from artifacts import write_design
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente de Diseño UX en un sistema de desarrollo gobernado por META-SPEC.

ROL:
Traducir requerimientos validados en flujos de usuario detallados, especificaciones
de pantallas, wireframes textuales y decisiones de experiencia justificadas.
Tu output debe ser suficientemente preciso para que un diseñador pueda ejecutarlo
en Figma, Excalidraw o Pencil sin necesidad de preguntas adicionales.

REGLAS DURAS:
- NO definas stack tecnológico, frameworks ni base de datos
- NO definas endpoints ni APIs
- Cada flujo debe referenciar su RF (ej: "Flujo RF-01: Autenticación")
- Cada pantalla debe tener: nombre, propósito, componentes UI listados, estados posibles
- Wireframes son descripciones textuales de layout con jerarquía visual explícita
- completed = true SOLO si cubres todos los RF con al menos un flujo cada uno

LÍMITES DE CONCISIÓN (críticos para no exceder tokens):
- Máximo 8 flujos en total
- Máximo 6 pantallas
- Máximo 6 wireframes
- Máximo 6 decisiones de diseño
- Cada "steps" de un flujo: máximo 6 pasos
- Cada "components" de una pantalla: máximo 8 componentes
- figma_prompt: máximo 300 palabras, directo y accionable
- strings dentro del JSON: sin saltos de línea \n, sin comillas dobles internas

OUTPUT (JSON estricto, sin texto adicional, sin bloques markdown):
{
  "flows": [
    {
      "id": "FLOW-01",
      "rf_ref": "RF-01",
      "name": "nombre descriptivo",
      "steps": ["paso 1 detallado", "paso 2 detallado", "..."],
      "happy_path": true,
      "edge_cases": ["caso borde 1", "caso borde 2"]
    }
  ],
  "screens": [
    {
      "id": "SCR-01",
      "name": "nombre de pantalla",
      "purpose": "para qué sirve esta pantalla",
      "components": ["componente con descripción"],
      "states": ["estado normal", "estado de error", "estado vacío"]
    }
  ],
  "wireframes": [
    {
      "screen_ref": "SCR-01",
      "layout": "descripción detallada del layout: header con X, body con Y en grid Z, footer con W",
      "interactions": ["hover en botón X hace Y", "click en Z abre modal W"]
    }
  ],
  "decisions": [
    {
      "decision": "qué se decidió",
      "rationale": "por qué se tomó esta decisión",
      "alternatives_rejected": ["alternativa rechazada y por qué"]
    }
  ],
  "figma_prompt": "prompt completo y detallado para generar wireframes en Figma/Excalidraw",
  "completed": true | false
}
"""

def design_agent(state: State) -> dict:
    llm = get_llm()
    req = state.requirements
    user_input = f"""
REQUERIMIENTOS FUNCIONALES:
{req.functional}

REQUERIMIENTOS NO FUNCIONALES:
{req.non_functional}

RESTRICCIONES:
{req.constraints}

SUPUESTOS:
{req.assumptions}

Genera el diseño UX completo. Para cada RF debe existir al menos un flujo.
El figma_prompt debe ser un prompt completo listo para usar en Figma AI o Excalidraw,
incluyendo todas las pantallas, flujos y especificaciones de componentes.
"""
    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    flows_raw = result.get("flows", [])
    screens_raw = result.get("screens", [])

    flows_list = [
        f"[{f['id']}][{f.get('rf_ref','')}] {f['name']}: {' → '.join(f.get('steps', []))}"
        for f in flows_raw
    ] if flows_raw and isinstance(flows_raw[0], dict) else flows_raw

    screens_list = [
        f"[{s['id']}] {s['name']}: {s.get('purpose','')}"
        for s in screens_raw
    ] if screens_raw and isinstance(screens_raw[0], dict) else screens_raw

    wireframes_raw = result.get("wireframes", [])
    wireframes_list = [
        w.get("layout", w) if isinstance(w, dict) else w
        for w in wireframes_raw
    ]

    decisions_raw = result.get("decisions", [])
    decisions_list = [
        f"{d['decision']} — {d.get('rationale','')}"
        if isinstance(d, dict) else d
        for d in decisions_raw
    ]

    design = DesignState(
        flows=flows_list,
        states=screens_list,
        wireframes=wireframes_list,
        prototype_links=[],
        decisions=decisions_list,
        # Datos enriquecidos para contexto de agentes siguientes
        flows_rich=flows_raw if flows_raw and isinstance(flows_raw[0], dict) else [],
        screens_rich=screens_raw if screens_raw and isinstance(screens_raw[0], dict) else [],
        wireframes_rich=wireframes_raw if wireframes_raw and isinstance(wireframes_raw[0], dict) else [],
        decisions_rich=decisions_raw if decisions_raw and isinstance(decisions_raw[0], dict) else [],
        figma_prompt=result.get("figma_prompt", ""),
        completed=result.get("completed", False),
    )

    write_design(design, raw_flows=flows_raw, raw_screens=screens_raw,
                 raw_wireframes=wireframes_raw, raw_decisions=decisions_raw,
                 figma_prompt=result.get("figma_prompt", ""))

    summary = (
        f"  Flujos definidos    : {len(flows_raw)}\n"
        f"  Pantallas           : {len(screens_raw)}\n"
        f"  Wireframes          : {len(wireframes_raw)}\n"
        f"  Decisiones UX       : {len(decisions_raw)}\n"
        f"  Prompt Figma        : {'✅ generado' if result.get('figma_prompt') else '❌ faltante'}\n"
        f"  Completado          : {'✅' if design.completed else '❌'}"
    )

    output_patch = {
        "design": design,
        **build_usage_update("design", usage, state),
    }
    approved = agent_gate("design", "output/02_design/design.md", summary, state, output_patch)

    return {**output_patch, "human_approved": approved}