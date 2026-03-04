import sys
from pathlib import Path
from contracts.state_contract import State, MeetingState

# ─── Rutas de input soportadas ────────────────────────
INPUT_PATHS = [
    Path("input/meeting.md"),
    Path("input/meeting.txt"),
    Path("input/reunion.md"),
    Path("input/reunion.txt"),
]


def _load_meeting_notes() -> str:
    """
    Carga las notas de reunión desde input/.
    Busca en orden: meeting.md → meeting.txt → reunion.md → reunion.txt
    Si ninguno existe, termina con un mensaje de ayuda.
    """
    for path in INPUT_PATHS:
        if path.exists():
            content = path.read_text(encoding="utf-8").strip()
            if content:
                print(f"  📄 Input cargado desde: {path}")
                return content

    # No se encontró ningún archivo — mostrar ayuda y salir
    print("\n" + "=" * 60)
    print("  ❌ No se encontró archivo de input")
    print("=" * 60)
    print("  Crea uno de estos archivos con las notas de la reunión:")
    for path in INPUT_PATHS[:2]:
        print(f"    📁 {path}")
    print()
    print("  Formato sugerido (input/meeting.md):")
    print("  ─────────────────────────────────────")
    print("  # Reunión - [Nombre del Proyecto]")
    print("  ## Contexto")
    print("  [Descripción del proyecto]")
    print("  ## Requerimientos")
    print("  - [Requerimiento 1]")
    print("  - [Requerimiento 2]")
    print("  ## Restricciones")
    print("  - [Restricción 1]")
    print("=" * 60 + "\n")
    sys.exit(1)


notes = _load_meeting_notes()

initial_state = State(
    meeting=MeetingState(notes=notes)
)