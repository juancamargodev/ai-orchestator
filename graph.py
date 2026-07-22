from langgraph.graph import StateGraph, END

from contracts.state_contract import State, BootstrapStatus
from agents.requirements import requirements_agent
from agents.design import design_agent
from agents.architecture import architecture_agent
from agents.scrum import scrum_agent
from agents.spec import spec_agent


def _already_done(agent: str, state: State) -> bool:
    """Detecta si un agente ya fue completado en una sesión anterior (checkpoint)."""
    if agent == "requirements":
        return bool(state.requirements.valid and state.requirements.functional)
    if agent == "design":
        return bool(state.design.completed and state.design.flows)
    if agent == "architecture":
        # No depender de completed=True — puede ser False si el agente falló a mitad
        # Solo verificar que haya datos sustanciales
        return bool(state.architecture.style and state.architecture.tech_stack and state.architecture.db_schema)
    if agent == "scrum":
        return bool(state.scrum.approved and state.scrum.epics)
    if agent == "spec":
        return bool(state.spec.ready and state.spec.open_spec_files)
    return False


# Nodos proxy — saltan directo al siguiente si ya fueron completados
def requirements_node(state: State) -> dict:
    if _already_done("requirements", state):
        print("   ⏭️  requirements ya completado — saltando")
        return {"human_approved": True, "last_reviewed_agent": "requirements"}
    return requirements_agent(state)


def design_node(state: State) -> dict:
    if _already_done("design", state):
        print("   ⏭️  design ya completado — saltando")
        return {"human_approved": True, "last_reviewed_agent": "design"}
    return design_agent(state)


def architecture_node(state: State) -> dict:
    if _already_done("architecture", state):
        print("   ⏭️  architecture ya completado — saltando")
        return {"human_approved": True, "last_reviewed_agent": "architecture"}
    return architecture_agent(state)


def scrum_node(state: State) -> dict:
    if _already_done("scrum", state):
        print("   ⏭️  scrum ya completado — saltando")
        return {"human_approved": True, "last_reviewed_agent": "scrum"}
    return scrum_agent(state)


def spec_node(state: State) -> dict:
    if _already_done("spec", state):
        print("   ⏭️  spec ya completado — saltando")
        return {"human_approved": True, "last_reviewed_agent": "spec"}
    return spec_agent(state)


# ─── ROUTING ───────────────────────────────────────────

def route_requirements(state: State) -> str:
    if not state.human_approved:
        return "requirements"
    if state.requirements.valid:
        return "design"
    return END

def route_design(state: State) -> str:
    if not state.human_approved:
        return "design"
    return "architecture"

def route_architecture(state: State) -> str:
    if not state.human_approved:
        return "architecture"
    return "scrum"

def route_scrum(state: State) -> str:
    if not state.human_approved:
        return "scrum"
    if state.scrum.approved:
        return "spec"
    return END

def route_spec(state: State) -> str:
    if not state.human_approved:
        return "spec"
    return END


# ─── GRAFO ─────────────────────────────────────────────

graph = StateGraph(State)

graph.add_node("requirements", requirements_node)
graph.add_node("design", design_node)
graph.add_node("architecture", architecture_node)
graph.add_node("scrum", scrum_node)
graph.add_node("spec", spec_node)

graph.set_entry_point("requirements")

graph.add_conditional_edges("requirements", route_requirements,
    {"design": "design", "requirements": "requirements", END: END})

graph.add_conditional_edges("design", route_design,
    {"architecture": "architecture", "design": "design"})

graph.add_conditional_edges("architecture", route_architecture,
    {"scrum": "scrum", "architecture": "architecture"})

graph.add_conditional_edges("scrum", route_scrum,
    {"spec": "spec", "scrum": "scrum", END: END})

graph.add_conditional_edges("spec", route_spec,
    {"spec": "spec", END: END})

workflow = graph.compile()