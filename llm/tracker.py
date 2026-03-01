from contracts.state_contract import AgentUsage


def build_usage_update(agent_name: str, usage: dict, state) -> dict:
    """
    Recibe el dict de usage del LLMClient y construye el patch
    que LangGraph mergeará en el estado global.
    """
    agent_usage = AgentUsage(
        input_tokens=usage["input_tokens"],
        output_tokens=usage["output_tokens"],
        cost_usd=usage["cost_usd"],
    )

    # Acumular si el agente ya tiene registros previos (loops)
    existing = state.cost_tracker.get(agent_name)
    if existing:
        agent_usage = AgentUsage(
            input_tokens=existing.input_tokens + usage["input_tokens"],
            output_tokens=existing.output_tokens + usage["output_tokens"],
            cost_usd=round(existing.cost_usd + usage["cost_usd"], 6),
        )

    new_tracker = {**state.cost_tracker, agent_name: agent_usage}
    new_total = round(sum(u.cost_usd for u in new_tracker.values()), 6)

    return {
        "cost_tracker":   new_tracker,
        "total_cost_usd": new_total,
    }