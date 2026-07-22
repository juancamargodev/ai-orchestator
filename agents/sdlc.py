from llm.factory import get_llm
from llm.tracker import build_usage_update
from contracts.state_contract import State, SDLCState, ComplianceStatus
from artifacts import write_sdlc
from agents.base import agent_gate

SYSTEM_PROMPT = """
Eres el Agente SDLC dentro de un sistema de desarrollo gobernado por un META-SPEC.

ROL:
Auditar el flujo completo del proyecto contra estándares de ciclo de vida de software (SDLC),
buenas prácticas organizacionales y cumplimiento de proceso.
No evalúas código directamente — eso es responsabilidad del agente Review.
Tú evalúas el PROCESO: si se siguieron los pasos correctos, si hay trazabilidad, si hay compliance.

LO QUE AUDITAS:
1. Trazabilidad: ¿Los commits tienen relación con el backlog?
2. Cobertura: ¿Se cubrieron los requerimientos funcionales en el backlog?
3. Proceso: ¿El review se realizó correctamente?
4. Compliance: ¿El trabajo cumple con las restricciones del proyecto?
5. Integridad: ¿El SPEC gobierna todo lo que se implementó?

REGLAS DURAS:
- BLOCKED si hay commits sin relación con user stories
- BLOCKED si hay requerimientos funcionales sin cobertura en el backlog
- BLOCKED si el review fue REJECTED y el dev no corrigió
- BLOCKED si hay violaciones de proceso evidentes
- OK solo si todo el flujo está limpio y trazable

OUTPUT (JSON estricto, sin texto adicional):
{
  "status": "OK" | "BLOCKED",
  "violations": ["descripción de la violación de proceso detectada", ...],
  "approvals": ["descripción de lo que sí cumplió correctamente", ...]
}
"""


def sdlc_agent(state: State) -> dict:
    llm = get_llm()

    user_input = f"""
ESTADO COMPLETO DEL PROYECTO:

REUNIÓN (input original):
{state.meeting.notes[:500]}

REQUERIMIENTOS:
Funcionales: {state.requirements.functional}
Valid: {state.requirements.valid}

SCRUM:
Épicas: {state.scrum.epics}
Backlog: {state.scrum.backlog}
Aprobado: {state.scrum.approved}

SPEC:
Coding rules: {state.spec.coding_rules}
Ready: {state.spec.ready}

DESARROLLO:
Commits: {state.development.commits}
Archivos: {state.development.changed_files}
Block reason: {state.development.block_reason}

REVIEW:
Status: {state.review.status}
Findings: {state.review.findings}

Audita el proceso completo. Verifica trazabilidad y compliance.
"""

    result, usage = llm.invoke(system=SYSTEM_PROMPT, user=user_input)

    status_raw = result.get("status", "BLOCKED")
    status = ComplianceStatus.OK if status_raw == "OK" else ComplianceStatus.BLOCKED

    sdlc = SDLCState(
        status=status,
        violations=result.get("violations", []),
        approvals=result.get("approvals", []),
    )

    write_sdlc(sdlc)

    summary = (
        f"  Estado: {status_raw}\n"
        f"  Violaciones: {len(sdlc.violations)}\n"
        f"  Aprobaciones: {len(sdlc.approvals)}"
    )
    output_patch = {
        "sdlc": sdlc,
        **build_usage_update("sdlc", usage, state),
    }
    approved = agent_gate("sdlc", "output/08_sdlc/sdlc_report.md", summary, state, output_patch)

    return {**output_patch, "human_approved": approved}