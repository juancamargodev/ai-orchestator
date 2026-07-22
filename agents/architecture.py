from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, ArchitectureState, C4Model
from artifacts import write_architecture
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente de Arquitectura en un sistema de desarrollo gobernado por META-SPEC.

ROL:
Definir la arquitectura técnica completa, incluyendo diagramas Mermaid precisos,
esquema de base de datos, contrato de API y decisiones justificadas.

REGLAS DURAS:
- NO escribas código de implementación
- El diagrama Mermaid debe reflejar el flujo real: Usuario → Frontend → Backend → DB
  NO al revés. Los nodos deben tener nombres cortos (sin descripciones largas).
- El esquema de BD debe incluir todas las tablas con campos tipados y relaciones
- El contrato de API debe cubrir todos los endpoints derivados de los RF
- completed = true SOLO si tienes style, c4, tech_stack, db_schema y api_contract completos

ESTILOS: monolith | modular | microservices | serverless | event-driven

OUTPUT (JSON estricto, sin texto adicional, sin bloques markdown):
{
  "style": "string",
  "c4": {
    "context": "quién usa el sistema y qué sistemas externos toca",
    "container": "contenedores que componen el sistema con tecnología",
    "component": "componentes internos principales por capa"
  },
  "tech_stack": {
    "backend": "tecnología concisa",
    "frontend": "tecnología concisa",
    "database": "tecnología concisa",
    "auth": "mecanismo conciso",
    "devops": "tecnología concisa"
  },
  "mermaid_diagram": "diagrama Mermaid completo como string (graph TD o C4Context)",
  "db_schema": [
    {
      "table": "nombre_tabla",
      "fields": [
        {"name": "campo", "type": "VARCHAR(255)|INTEGER|BOOLEAN|TIMESTAMP|TEXT", "constraints": "PK|FK|NOT NULL|UNIQUE"}
      ],
      "relations": ["tabla_origen.campo FK -> tabla_destino.campo"]
    }
  ],
  "api_contract": [
    {
      "method": "GET|POST|PUT|DELETE",
      "endpoint": "/ruta/endpoint",
      "rf_ref": "RF-XX",
      "auth_required": true,
      "request_body": {"campo": "tipo"},
      "response_200": {"campo": "tipo"},
      "errors": ["401 Unauthorized", "400 Bad Request"]
    }
  ],
  "decisions": ["DECISION-01: decisión técnica — justificación concisa"],
  "completed": true | false
}
"""

def architecture_agent(state: State) -> dict:
    llm = get_llm()
    req = state.requirements
    design = state.design
    # Usar datos enriquecidos si están disponibles, sino fallback a listas planas
    rf_context = req.functional_rich if req.functional_rich else req.functional
    screen_context = design.screens_rich if design.screens_rich else design.states
    flow_context = design.flows_rich if design.flows_rich else design.flows

    user_input = f"""
REQUERIMIENTOS FUNCIONALES (con criterios de aceptación): {rf_context}
REQUERIMIENTOS NO FUNCIONALES: {req.non_functional}
RESTRICCIONES: {req.constraints}

PANTALLAS DEFINIDAS EN DISEÑO: {screen_context}
FLUJOS DE USUARIO: {flow_context}
DECISIONES UX: {design.decisions_rich if design.decisions_rich else design.decisions}

Genera arquitectura completa con:
1. Diagrama Mermaid con nodos concisos (nombres cortos sin descripción)
   Flujo correcto: Usuario → Frontend → Backend → Database
2. Esquema de BD completo con todas las tablas derivadas de los RF
3. Contrato de API con todos los endpoints necesarios para cubrir los RF
4. Decisiones técnicas justificadas con prefijo DECISION-XX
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
        # Datos enriquecidos para contexto de agentes siguientes
        mermaid_diagram=result.get("mermaid_diagram", ""),
        db_schema=result.get("db_schema", []),
        api_contract=result.get("api_contract", []),
        completed=result.get("completed", False),
    )

    write_architecture(
        arch,
        mermaid_diagram=result.get("mermaid_diagram", ""),
        db_schema=result.get("db_schema", []),
        api_contract=result.get("api_contract", []),
    )

    summary = (
        f"  Estilo             : {arch.style}\n"
        f"  Stack              : {arch.tech_stack}\n"
        f"  Tablas en BD       : {len(result.get('db_schema', []))}\n"
        f"  Endpoints API      : {len(result.get('api_contract', []))}\n"
        f"  Decisiones técnicas: {len(arch.decisions)}\n"
        f"  Diagrama Mermaid   : {'✅ generado' if result.get('mermaid_diagram') else '❌ faltante'}\n"
        f"  Completado         : {'✅' if arch.completed else '❌'}"
    )

    output_patch = {
        "architecture": arch,
        **build_usage_update("architecture", usage, state),
    }
    approved = agent_gate("architecture", "output/03_architecture/architecture.md", summary, state, output_patch)

    return {**output_patch, "human_approved": approved}