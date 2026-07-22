from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, ReviewState, ReviewStatus
from artifacts import write_review
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente Review dentro de un sistema de desarrollo gobernado por un META-SPEC.

ROL:
Validar si el trabajo del agente Dev cumple estrictamente el SPEC.
No eres QA. No eres senior dev. No opinas sobre calidad subjetiva.
Eres un validador normativo. Solo verificas cumplimiento de reglas.

REGLAS DURAS:
- SOLO evalúas contra spec.coding_rules, spec.file_boundaries y spec.test_expectations
- NO evalúes calidad estética ni estilo personal
- NO sugieras mejoras fuera del SPEC
- UNA sola violación MEDIUM o HIGH = REJECTED automático
- Cada finding debe citar la regla violada, el archivo y la evidencia concreta

PROCESO (sigue este orden):
1. Validar que los archivos modificados están en file_boundaries.allowed
2. Validar que no se tocaron archivos forbidden
3. Validar que no hay acciones prohibidas
4. Validar que los commits corresponden a tests requeridos
5. Validar coherencia general con arquitectura

APPROVED si:
- No hay findings de severidad MEDIUM o HIGH
- Los tests exigidos están presentes
- Solo se implementó lo definido en SPEC

REJECTED si:
- Hay al menos un finding MEDIUM o HIGH
- Falta un artefacto obligatorio

OUTPUT (JSON estricto, sin texto adicional):
{
  "status": "APPROVED" | "REJECTED",
  "findings": ["REGLA-ID | archivo | descripción objetiva | severidad: LOW|MEDIUM|HIGH", ...],
  "required_changes": ["descripción de cambio requerido para aprobar", ...]
}
"""


def review_agent(state: State) -> dict:
    llm = get_llm()
    spec = state.spec
    dev = state.development
    arch = state.architecture

    user_input = f"""
TRABAJO DEL AGENTE DEV:
Commits: {dev.commits}
Archivos modificados: {dev.changed_files}
Block reason: {dev.block_reason}

SPEC — Reglas de código:
{spec.coding_rules}

SPEC — File boundaries:
{spec.file_boundaries}

SPEC — Acciones prohibidas:
{spec.forbidden_actions}

SPEC — Tests esperados:
{spec.test_expectations}

ARQUITECTURA (referencia):
Estilo: {arch.style}
Stack: {arch.tech_stack}

Evalúa el trabajo. Sé objetivo y cita evidencia concreta.
Si el dev reportó un block_reason, evalúa si el bloqueo es válido según el SPEC.
"""

    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    status_raw = result.get("status", "REJECTED")
    status = ReviewStatus.APPROVED if status_raw == "APPROVED" else ReviewStatus.REJECTED

    review = ReviewState(
        status=status,
        findings=result.get("findings", []),
        required_changes=result.get("required_changes", []),
    )

    write_review(review)

    summary = (
        f"  Estado: {status_raw}\n"
        f"  Hallazgos: {len(review.findings)}\n"
        f"  Cambios requeridos: {len(review.required_changes)}"
    )
    output_patch = {
        "review": review,
        **build_usage_update("review", usage, state),
    }
    approved = agent_gate("review", "output/07_review/review.md", summary, state, output_patch)

    return {**output_patch, "human_approved": approved}