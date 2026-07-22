from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, SpecState, BootstrapState, BootstrapStatus
from artifacts import write_spec
from agents.base import agent_gate

# ─── PROMPTS ESPECIALIZADOS ────────────────────────────

PROMPT_PROJECT_MD = """
Eres el Agente SPEC. Genera ÚNICAMENTE el archivo openspec/project.md.

Este archivo es el contexto global que leerá cualquier AI coding assistant
(Claude Code, Cursor, Copilot) antes de tocar el código.

Debe incluir:
- Descripción del proyecto y propósito
- Stack tecnológico completo con versiones
- Estructura de carpetas del proyecto
- Convenciones de código (naming, formato, idioma)
- Patrones prohibidos explícitos
- Cómo correr el proyecto localmente
- Variables de entorno requeridas

OUTPUT: Devuelve ÚNICAMENTE el contenido markdown del archivo.
Sin wrapper JSON, sin bloques de código envolventes, sin texto adicional.
Empieza directamente con "# [Nombre del Proyecto]".
"""

PROMPT_OPENSPEC_DOMAINS = """
Eres el Agente SPEC. Genera las especificaciones OpenSpec por dominio funcional.

FORMATO OBLIGATORIO para cada spec.md:
```
# {Dominio} Specification

## Purpose
{propósito del dominio en 2-3 líneas}

## Requirements

### Requirement: {nombre}
The system SHALL/MUST {comportamiento}.

#### Scenario: {happy path}
- WHEN {condición}
- THEN {resultado esperado}

#### Scenario: {error path}
- WHEN {condición de error}
- THEN {resultado de error con código HTTP si aplica}
```

REGLAS:
- SHALL para obligatorios, MUST para críticos de seguridad
- Identificar dominios desde los RF (auth, productos, alertas, exportación, etc.)
- Máximo 6 dominios
- Cada dominio: todos los requirements necesarios, sin límite artificial
- Cada requirement: mínimo 2 scenarios (happy + error)
- Ser específico: incluir valores, códigos HTTP, campos concretos

OUTPUT (JSON estricto). Usa "content_lines" (array de strings, una por línea)
en lugar de "content" (un solo string), para evitar problemas de escape:
{
  "specs": [
    {
      "domain": "auth",
      "path": "openspec/specs/auth/spec.md",
      "content_lines": ["# Auth Specification", "", "## Purpose", "...", ""]
    }
  ]
}
"""

PROMPT_CODING_RULES = """
Eres el Agente SPEC. Genera las reglas de desarrollo y límites de archivos.

CODING RULES — deben ser:
- Específicas y verificables (no genéricas)
- Formato: "SPEC-CODE-XX: [qué][cómo][por qué si no es obvio]"
- Cubrir: estructura de código, seguridad, patrones prohibidos, manejo de errores

FILE BOUNDARIES — deben ser:
- Rutas reales según el stack definido
- "allowed: ruta/patrón — descripción"
- "forbidden: ruta/patrón — razón"

BOOTSTRAP — repo_name en kebab-case, scripts reales para inicializar el proyecto.

OUTPUT (JSON estricto):
{
  "coding_rules": ["SPEC-CODE-01: regla completa", ...],
  "file_boundaries": ["allowed: src/backend/ — código Python", "forbidden: .env — nunca en repo", ...],
  "bootstrap": {
    "repo_name": "nombre-proyecto",
    "stack_proposal": {"backend": "string", "frontend": "string", "database": "string"},
    "scripts": ["scripts/bootstrap.sh", "scripts/seed_db.py"]
  }
}
"""

PROMPT_TEST_EXPECTATIONS = """
Eres el Agente SPEC. Genera las expectativas de testing y acciones prohibidas.

TEST EXPECTATIONS — deben ser:
- Formato: "SPEC-TEST-XX: [método] [endpoint/componente] [condición] → [resultado esperado]"
- Cubrir: autenticación, CRUD, casos borde, seguridad, frontend
- Incluir código HTTP esperado cuando aplique
- Un test por escenario relevante, sin límite artificial

FORBIDDEN ACTIONS — acciones que NUNCA debe hacer el código:
- Específicas, no genéricas
- Con razón de seguridad o arquitectura

OUTPUT (JSON estricto):
{
  "test_expectations": ["SPEC-TEST-01: descripción completa", ...],
  "forbidden_actions": ["acción prohibida específica — razón", ...],
  "open_spec_files": ["openspec/project.md", "openspec/specs/auth/spec.md", ...]
}
"""


# ─── AGENTE PRINCIPAL ──────────────────────────────────

def spec_agent(state: State) -> dict:
    llm = get_llm()
    req = state.requirements
    arch = state.architecture
    scrum = state.scrum
    design = state.design

    # Contexto compartido para todas las llamadas
    rf_ids = [
        r.get("id", "") + ": " + r.get("description", "")
        for r in req.functional_rich
    ] if req.functional_rich else req.functional

    rf_with_criteria = req.functional_rich if req.functional_rich else req.functional
    table_names = [t.get("table", "") for t in arch.db_schema] if arch.db_schema else []
    endpoints = [f"{e.get('method','')} {e.get('endpoint','')}" for e in arch.api_contract] if arch.api_contract else []
    screen_names = [s.get("name", "") if isinstance(s, dict) else s for s in (design.screens_rich or design.states)]

    context_base = f"""
PROYECTO:
- Stack: {arch.tech_stack}
- Estilo arquitectónico: {arch.style}
- Tablas BD: {table_names}
- Endpoints: {endpoints}

REQUERIMIENTOS FUNCIONALES: {rf_ids}
REQUERIMIENTOS NO FUNCIONALES: {req.non_functional}
RESTRICCIONES: {req.constraints}
"""

    context_rich = f"""
{context_base}
REQUERIMIENTOS CON CRITERIOS GHERKIN: {rf_with_criteria}
PANTALLAS: {screen_names}
ÉPICAS: {scrum.epics}
USER STORIES: {scrum.user_stories}
DECISIONES ARQUITECTURA: {arch.decisions}
"""

    total_usage = {"input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0}

    def accumulate(usage):
        total_usage["input_tokens"] += usage["input_tokens"]
        total_usage["output_tokens"] += usage["output_tokens"]
        total_usage["cost_usd"] = round(total_usage["cost_usd"] + usage["cost_usd"], 6)

    # ── Llamada 1: project.md ──────────────────────────
    print("   🔧 Spec [1/4]: Generando project.md...")
    if hasattr(llm, "invoke_text"):
        r1, u1 = llm.invoke_text("project_md", system=PROMPT_PROJECT_MD, user=context_base)
    else:
        r1, u1 = llm.invoke(system=PROMPT_PROJECT_MD, user=context_base)
    accumulate(u1)
    project_md = r1.get("project_md", "")

    # ── Llamada 2: OpenSpec por dominio ────────────────
    print("   🔧 Spec [2/4]: Generando specs por dominio...")
    r2, u2 = llm.invoke(system=PROMPT_OPENSPEC_DOMAINS, user=context_rich)
    accumulate(u2)
    openspec_specs = r2.get("specs", [])

    # ── Llamada 3: Coding rules + file boundaries ──────
    print("   🔧 Spec [3/4]: Generando coding rules y file boundaries...")
    r3, u3 = llm.invoke(system=PROMPT_CODING_RULES, user=context_base)
    accumulate(u3)

    # ── Llamada 4: Tests + forbidden actions ───────────
    print("   🔧 Spec [4/4]: Generando test expectations...")
    r4, u4 = llm.invoke(
        system=PROMPT_TEST_EXPECTATIONS,
        user=context_rich + f"\nDOMINIOS GENERADOS: {[s['domain'] for s in openspec_specs]}"
    )
    accumulate(u4)

    # Construir lista de archivos openspec
    open_spec_files = r4.get("open_spec_files", [
        "openspec/project.md",
        *[s["path"] for s in openspec_specs]
    ])

    bootstrap_raw = r3.get("bootstrap", {})
    bootstrap = BootstrapState(
        repo_name=bootstrap_raw.get("repo_name", "project"),
        stack_proposal=bootstrap_raw.get("stack_proposal", {}),
        scripts=bootstrap_raw.get("scripts", []),
        status=BootstrapStatus.APPROVED,
    )

    spec = SpecState(
        open_spec_files=open_spec_files,
        coding_rules=r3.get("coding_rules", []),
        file_boundaries=r3.get("file_boundaries", []),
        test_expectations=r4.get("test_expectations", []),
        forbidden_actions=r4.get("forbidden_actions", []),
        project_md=project_md,
        openspec_specs=openspec_specs,
        ready=bool(project_md and openspec_specs and r3.get("coding_rules")),
    )

    write_spec(spec, project_md=project_md, openspec_specs=openspec_specs, bootstrap=bootstrap)

    summary = (
        f"  project.md         : {'✅' if project_md else '❌'}\n"
        f"  Dominios OpenSpec  : {len(openspec_specs)} ({', '.join(s['domain'] for s in openspec_specs)})\n"
        f"  Coding rules       : {len(spec.coding_rules)}\n"
        f"  File boundaries    : {len(spec.file_boundaries)}\n"
        f"  Test expectations  : {len(spec.test_expectations)}\n"
        f"  Forbidden actions  : {len(spec.forbidden_actions)}\n"
        f"  Repo               : {bootstrap.repo_name}\n"
        f"  Tokens totales     : {total_usage['input_tokens']}→{total_usage['output_tokens']}\n"
        f"  Costo llamadas     : ${total_usage['cost_usd']:.5f}\n"
        f"  Ready              : {'✅' if spec.ready else '❌'}"
    )

    output_patch = {
        "spec": spec,
        "bootstrap": bootstrap,
        **build_usage_update("spec", total_usage, state),
    }
    approved = agent_gate("spec", "output/05_spec/overview.md", summary, state, output_patch)

    return {**output_patch, "human_approved": approved}