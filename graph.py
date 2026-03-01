from langgraph.graph import StateGraph, END

from contracts.state_contract import State, BootstrapStatus, ReviewStatus, ComplianceStatus
from agents.requirements import requirements_agent
from agents.design import design_agent
from agents.architecture import architecture_agent
from agents.scrum import scrum_agent
from agents.spec import spec_agent
from agents.dev import dev_agent
from agents.review import review_agent
from agents.sdlc import sdlc_agent


# ─── ROUTING ───────────────────────────────────────────

def route_requirements(state: State) -> str:
    # Si ya fue completado (cargado desde checkpoint), saltar al siguiente
    if state.requirements.valid and state.requirements.functional:
        if not state.human_approved and state.last_reviewed_agent != "requirements":
            pass  # primera vez, dejar pasar
        return "design"
    if not state.human_approved:
        return "requirements"
    if state.requirements.valid:
        return "design"
    return END

def route_design(state: State) -> str:
    if state.design.completed and state.design.flows:
        return "architecture"
    if not state.human_approved:
        return "design"
    return "architecture"

def route_architecture(state: State) -> str:
    if state.architecture.completed and state.architecture.style:
        return "scrum"
    if not state.human_approved:
        return "architecture"
    return "scrum"

def route_scrum(state: State) -> str:
    if state.scrum.approved and state.scrum.epics:
        return "spec"
    if not state.human_approved:
        return "scrum"
    if state.scrum.approved:
        return "spec"
    return END

def route_spec(state: State) -> str:
    if state.spec.ready and state.bootstrap.status == BootstrapStatus.APPROVED:
        return "dev"
    if not state.human_approved:
        return "spec"
    if state.bootstrap.status == BootstrapStatus.APPROVED:
        return "dev"
    return END

def route_dev(state: State) -> str:
    if not state.human_approved:
        return "dev"
    return "review"

def route_review(state: State) -> str:
    if not state.human_approved:
        return "review"
    if state.review.status == ReviewStatus.APPROVED:
        return "sdlc"
    if state.iteration_count >= state.max_iterations:
        print(f"⚠️  Límite de iteraciones ({state.max_iterations}). Terminando.")
        return END
    return "dev"

def route_sdlc(state: State) -> str:
    if not state.human_approved:
        return "sdlc"
    if state.sdlc.status == ComplianceStatus.OK:
        return END
    if state.iteration_count >= state.max_iterations:
        print(f"⚠️  Límite de iteraciones ({state.max_iterations}). Terminando.")
        return END
    return "spec"


# ─── GRAFO ─────────────────────────────────────────────

graph = StateGraph(State)

graph.add_node("requirements", requirements_agent)
graph.add_node("design", design_agent)
graph.add_node("architecture", architecture_agent)
graph.add_node("scrum", scrum_agent)
graph.add_node("spec", spec_agent)
graph.add_node("dev", dev_agent)
graph.add_node("review", review_agent)
graph.add_node("sdlc", sdlc_agent)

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
    {"dev": "dev", "spec": "spec", END: END})

graph.add_conditional_edges("dev", route_dev,
    {"review": "review", "dev": "dev"})

graph.add_conditional_edges("review", route_review,
    {"sdlc": "sdlc", "dev": "dev", "review": "review", END: END})

graph.add_conditional_edges("sdlc", route_sdlc,
    {END: END, "spec": "spec", "sdlc": "sdlc"})

workflow = graph.compile()