"""
human_review.py — Pausa el flujo y pide aprobación humana antes de continuar.
Muestra el artefacto generado y espera input del usuario.
"""
import os


def ask_human(agent_name: str, artifact_path: str, summary: str) -> bool:
    """
    Muestra el resumen del artefacto y pregunta si aprobar.
    Retorna True si aprueba, False si rechaza.
    """
    width = 60
    print(f"\n{'█'*width}")
    print(f"  👤 REVISIÓN HUMANA REQUERIDA — Agente: {agent_name.upper()}")
    print(f"{'█'*width}")
    print(f"\n{summary}\n")

    if os.path.exists(artifact_path):
        print(f"  📁 Artefacto disponible en: {artifact_path}")
        show = input("\n  ¿Ver contenido del artefacto? [s/N]: ").strip().lower()
        if show == "s":
            print(f"\n{'─'*width}")
            with open(artifact_path, encoding="utf-8") as f:
                content = f.read()
            # Mostrar máximo 80 líneas para no saturar la consola
            lines = content.splitlines()
            if len(lines) > 80:
                print("\n".join(lines[:80]))
                print(f"\n  ... ({len(lines) - 80} líneas más en el archivo)")
            else:
                print(content)
            print(f"{'─'*width}")

    print(f"\n  Opciones:")
    print(f"  [A] Aprobar y continuar al siguiente agente")
    print(f"  [R] Rechazar — el agente deberá reintentar")
    print(f"  [E] Editar el artefacto manualmente y luego aprobar")

    while True:
        choice = input("\n  Tu decisión [A/R/E]: ").strip().upper()
        if choice == "A":
            print(f"\n  ✅ Aprobado. Continuando...\n")
            return True
        elif choice == "R":
            reason = input("  Motivo del rechazo (opcional): ").strip()
            print(f"\n  ❌ Rechazado. El agente reintentará.\n")
            return False
        elif choice == "E":
            print(f"\n  📝 Edita el archivo en: {artifact_path}")
            input("  Presiona ENTER cuando hayas terminado de editar...")
            print(f"\n  ✅ Cambios guardados. Aprobando con tus modificaciones...\n")
            return True
        else:
            print("  Opción inválida. Escribe A, R o E.")


def human_gate(agent_name: str, artifact_path: str, summary: str, state: dict) -> dict:
    """
    Wrapper para usar en LangGraph como nodo de interrupción.
    Retorna el estado con human_approved = True/False.
    """
    approved = ask_human(agent_name, artifact_path, summary)
    return {"human_approved": approved, "last_reviewed_agent": agent_name}