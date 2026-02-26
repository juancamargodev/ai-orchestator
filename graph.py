from langgraph.graph import StateGraph, END

from state import initial_state
from contracts.state_contract import GlobalState

from agents.requirements import requirements_agent
from agents.design import design_agent
from agents.architecture import architecture_agent
from agents.scrum import scrum_agent
from agents.spec import spec_agent
from agents.dev import dev_agent
from agents.review import review_agent
from agents.sdlc import sdlc_agent


graph = StateGraph(GlobalState)

# ─── NODOS ─────────────────────────────────────────────
graph.add_node("requirements", requirements_agent)
graph.add_node("design", design_agent)
graph.add_node("architecture", architecture_agent)
graph.add_node("scrum", scrum_agent)
graph.add_node("spec", spec_agent)
graph.add_node("dev", dev_agent)
graph.add_node("review", review_agent)
graph.add_node("sdlc", sdlc_agent)

# ─── TRANSICIONES (META-SPEC) ──────────────────────────
graph.set_entry_point("requirements")

graph.add_conditional_edges(
    "requirements",
    lambda s: s["requirements"]["valid"],
    {True: ["design", "architecture"]}
)

graph.add_edge("design", "scrum")
graph.add_edge("architecture", "scrum")

graph.add_conditional_edges(
    "scrum",
    lambda s: s["scrum"]["approved"],
    {True: "spec"}
)

graph.add_conditional_edges(
    "spec",
    lambda s: s["bootstrap"],
    {True: "dev"}
)

graph.add_edge("dev", "review")

graph.add_conditional_edges(
    "review",
    lambda s: s["review"]["status"],
    {
        "REJECTED": "dev",
        "APPROVED": "sdlc"
    }
)

graph.add_conditional_edges(
    "sdlc",
    lambda s: s["sdlc"]["complianceStatus"],
    {
        "OK": END,
        "BLOCKED": "spec"
    }
)

workflow = graph.compile()