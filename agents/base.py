"""
base.py — Helper compartido para todos los agentes.
Maneja aprobación humana y guardado de checkpoint.
"""
from human_review import ask_human


def agent_gate(agent_name: str, artifact_path: str, summary: str,
               state=None, output_patch: dict = None) -> bool:
    """
    Pausa para aprobación humana. Si se aprueba, guarda checkpoint.
    output_patch: dict con el output del agente (sin 'human_approved').
                  Se mergea en el estado antes de guardar el checkpoint,
                  para que el checkpoint incluya los datos del agente actual.
    Retorna True si aprobado, False si rechazado.
    """
    approved = ask_human(agent_name, artifact_path, summary)

    if approved and state is not None:
        from checkpoint import save_checkpoint
        if output_patch:
            patch = {k: v for k, v in output_patch.items() if k != "human_approved"}
            try:
                updated_state = state.model_copy(update=patch)
            except Exception:
                updated_state = state
        else:
            updated_state = state
        save_checkpoint(updated_state, agent_name)

    return approved