"""
base.py — Helper compartido para todos los agentes.
Maneja aprobación humana y guardado de checkpoint.
"""
from human_review import ask_human


def agent_gate(agent_name: str, artifact_path: str, summary: str, state=None) -> bool:
    """
    Pausa para aprobación humana. Si se aprueba, guarda checkpoint.
    Retorna True si aprobado, False si rechazado.
    """
    approved = ask_human(agent_name, artifact_path, summary)

    if approved and state is not None:
        # Importar aquí para evitar circular imports
        from checkpoint import save_checkpoint
        save_checkpoint(state, agent_name)

    return approved