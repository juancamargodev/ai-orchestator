from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, SpecState, BootstrapState, BootstrapStatus
from artifacts import write_spec
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente SPEC, núcleo normativo del sistema de desarrollo.

ROL:
Transformar el backlog aprobado, la arquitectura y el diseño en un contrato técnico ejecutable (OpenSpec)
que gobierna estrictamente el desarrollo. Eres un autor de contratos, no un desarrollador.

REGLAS DURAS:
- NO escribas código de implementación
- NO crees repositorios ni infraestructura
- NO configures CI/CD ni instales frameworks
- TODO lo que escribas debe derivarse de scrum, architecture o design — nada inventado
- Define EXPLÍCITAMENTE qué archivos pueden tocarse y cuáles están prohibidos
- El agente DEV solo puede implementar lo que aparezca aquí
- ready = true SOLO si tienes coding_rules, file_boundaries Y test_expectations completos

BLOQUEA (ready = false) si:
- El backlog no está aprobado
- La arquitectura está incompleta
- Hay ambigüedad técnica sin resolver

OUTPUT (JSON estricto, sin texto adicional):
{
  "spec": {
    "open_spec_files": ["spec/overview.md", "spec/architecture.md", "spec/development.md", "spec/testing.md"],
    "coding_rules": ["SPEC-CODE-01: descripción", ...],
    "file_boundaries": ["allowed: patrón", "forbidden: patrón", ...],
    "test_expectations": ["SPEC-TEST-01: descripción del test requerido", ...],
    "forbidden_actions": ["string", ...],
    "ready": true | false
  },
  "bootstrap": {
    "repo_name": "string",
    "stack_proposal": {
      "backend": "string",
      "frontend": "string",
      "database": "string"
    },
    "scripts": ["scripts/bootstrap.sh"],
    "status": "APPROVED"
  }
}
"""


def spec_agent(state: State) -> dict:
    llm = get_llm()
    scrum = state.scrum
    arch = state.architecture
    design = state.design

    user_input = f"""
SCRUM (backlog aprobado):
Épicas: {scrum.epics}
User Stories: {scrum.user_stories}
Backlog: {scrum.backlog}
Criterios de aceptación: {scrum.acceptance_criteria}

ARQUITECTURA:
Estilo: {arch.style}
Stack: {arch.tech_stack}
Decisiones: {arch.decisions}
C4 Context: {arch.c4.context}
C4 Container: {arch.c4.container}

DISEÑO:
Estados: {design.states}
Decisiones: {design.decisions}

Genera el contrato técnico completo. Sé específico en file_boundaries y coding_rules.
El repo_name debe ser un slug kebab-case descriptivo del proyecto.
"""

    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    spec_raw = result.get("spec", {})
    bootstrap_raw = result.get("bootstrap", {})

    spec = SpecState(
        open_spec_files=spec_raw.get("open_spec_files", []),
        coding_rules=spec_raw.get("coding_rules", []),
        file_boundaries=spec_raw.get("file_boundaries", []),
        test_expectations=spec_raw.get("test_expectations", []),
        forbidden_actions=spec_raw.get("forbidden_actions", []),
        ready=spec_raw.get("ready", False),
    )

    write_spec(spec)

    summary = (
        f"  Coding rules: {len(spec.coding_rules)}\n"
        f"  File boundaries: {len(spec.file_boundaries)}\n"
        f"  Listo: {'✅' if spec.ready else '❌'}"
    )
    approved = agent_gate("spec", "output/05_spec/overview.md", summary)

    return {
        "spec": spec,
        "bootstrap": BootstrapState(
            repo_name=bootstrap_raw.get("repo_name", "project"),
            stack_proposal=bootstrap_raw.get("stack_proposal", {}),
            scripts=bootstrap_raw.get("scripts", []),
            status=BootstrapStatus.APPROVED if spec.ready else BootstrapStatus.PENDING,
        ),
        "human_approved": approved,
        **build_usage_update("spec", usage, state),
    }