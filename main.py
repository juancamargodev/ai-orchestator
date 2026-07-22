import time
from dotenv import load_dotenv
load_dotenv()

from graph import workflow
from state import initial_state
from checkpoint import load_checkpoint, clear_checkpoint, checkpoint_status, AGENT_ORDER

AGENT_ICONS = {
    "requirements": "📋",
    "design":       "🎨",
    "architecture": "🏗 ",
    "scrum":        "📌",
    "spec":         "📄",
    "dev":          "💻",
    "review":       "🔍",
    "sdlc":         "🛡 ",
}


def print_cost_report(cost_tracker: dict, total: float):
    print(f"\n{'─'*60}")
    print(f"  💰 REPORTE DE CONSUMO")
    print(f"{'─'*60}")
    print(f"  {'Agente':<16} {'Input':>8} {'Output':>8} {'Costo USD':>12}")
    print(f"  {'─'*16} {'─'*8} {'─'*8} {'─'*12}")
    for agent, usage in cost_tracker.items():
        icon = AGENT_ICONS.get(agent, "🤖")
        u = usage.model_dump() if hasattr(usage, "model_dump") else usage
        print(f"  {icon} {agent:<14} {u['input_tokens']:>7}t {u['output_tokens']:>7}t  ${u['cost_usd']:>10.5f}")
    print(f"  {'─'*16} {'─'*8} {'─'*8} {'─'*12}")
    print(f"  {'TOTAL':<16} {'':>8} {'':>8}  ${total:>10.5f}")
    print(f"{'─'*60}\n")


# ── Detectar checkpoint ──────────────────────────────────
status = checkpoint_status()
start_state = initial_state

if status:
    print(f"\n{'='*60}")
    print(f"  💾 CHECKPOINT ENCONTRADO")
    print(f"{'='*60}")
    print(f"  Último agente completado : {status['completed_agent']}")
    print(f"  Guardado en              : {status['saved_at']}")
    print(f"  Costo acumulado          : ${status['total_cost_usd']:.5f}")

    idx = AGENT_ORDER.index(status['completed_agent']) if status['completed_agent'] in AGENT_ORDER else -1
    next_agent = AGENT_ORDER[idx + 1] if idx + 1 < len(AGENT_ORDER) else None

    print(f"  Agentes completados      : {AGENT_ORDER[:idx+1]}")
    print(f"  Siguiente agente         : {next_agent or 'ninguno (flujo completo)'}")
    print(f"{'='*60}")

    choice = input("\n  ¿Reanudar desde el checkpoint? [S/n]: ").strip().lower()
    if choice != "n":
        loaded_state, next_agent = load_checkpoint()
        if loaded_state:
            start_state = loaded_state
            print(f"\n  ✅ Reanudando desde '{next_agent}'...\n")
        else:
            print(f"\n  ⚠️  No se pudo cargar el checkpoint. Iniciando desde cero.\n")
    else:
        print(f"\n  🔄 Iniciando flujo desde cero...\n")
else:
    print(f"\n  ℹ️  No hay checkpoint. Iniciando flujo completo.\n")


# ── Inicio ───────────────────────────────────────────────
print(f"\n🚀 Iniciando orquestación de agentes IA...\n")
print(f"📋 Input: {start_state.meeting.notes[:100].strip()}...\n")
print("-" * 60)

start_total = time.time()
last_cost_tracker = {}
last_total_cost = 0.0
last_sdlc_status = None

for step in workflow.stream(start_state, stream_mode="updates"):
    for node_name, node_output in step.items():
        icon = AGENT_ICONS.get(node_name, "🤖")
        elapsed = time.time() - start_total

        cost_now = node_output.get("cost_tracker", {})
        total_now = node_output.get("total_cost_usd", 0)
        agent_cost = cost_now.get(node_name)
        cost_str = ""
        if agent_cost:
            u = agent_cost.model_dump() if hasattr(agent_cost, "model_dump") else agent_cost
            cost_str = f" | tokens {u['input_tokens']}→{u['output_tokens']} | ${u['cost_usd']:.5f}"

        if cost_now:
            last_cost_tracker = cost_now
        if total_now:
            last_total_cost = total_now
        sdlc_out = node_output.get("sdlc")
        if sdlc_out and hasattr(sdlc_out, "status"):
            last_sdlc_status = sdlc_out.status

        print(f"{icon} [{elapsed:5.1f}s] '{node_name}' completado{cost_str}")
        print(f"   Total acumulado: ${total_now:.5f}")

        for key, value in node_output.items():
            if key in ("cost_tracker", "total_cost_usd", "iteration_count", "human_approved"):
                continue
            if hasattr(value, "model_dump"):
                data = value.model_dump()
                flags = {k: v for k, v in data.items()
                         if isinstance(v, bool) or k in ("status", "valid", "approved", "ready", "completed")}
                if flags:
                    print(f"   {flags}")
        print()

print("-" * 60)
print(f"Tiempo total: {time.time() - start_total:.1f}s")

if last_cost_tracker:
    print_cost_report(last_cost_tracker, last_total_cost)

if last_sdlc_status is not None:
    clear_checkpoint()

print(f"\n{'='*60}")
status_str = str(last_sdlc_status).replace("ComplianceStatus.", "") if last_sdlc_status else "EN PROGRESO (Fase 1)"
print(f"  RESULTADO: {status_str} | COSTO TOTAL: ${last_total_cost:.5f}")
print(f"{'='*60}\n")