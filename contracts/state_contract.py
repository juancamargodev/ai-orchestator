from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Any, Literal


class ReviewStatus(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ComplianceStatus(str, Enum):
    OK = "OK"
    BLOCKED = "BLOCKED"


class BootstrapStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"


# ─── Sub-modelos para Requirements ────────────────────
class AcceptanceCriterion(BaseModel):
    """Criterio de aceptación Gherkin para un RF."""
    scenario: str
    given: str = ""
    when: str = ""
    then: str = ""
    raw: str = ""  # texto completo "Dado... Cuando... Entonces..."


class FunctionalRequirement(BaseModel):
    id: str                              # RF-01
    description: str
    acceptance_criteria: List[str] = []  # textos Gherkin


class NonFunctionalRequirement(BaseModel):
    id: str                              # RNF-01
    category: str = "general"           # rendimiento|seguridad|usabilidad|disponibilidad
    description: str


class RequirementsState(BaseModel):
    # Listas planas (compatibilidad con prompts de agentes siguientes)
    functional: List[str] = []
    non_functional: List[str] = []
    constraints: List[str] = []
    assumptions: List[str] = []
    out_of_scope: List[str] = []
    # Datos enriquecidos (para artifacts y contexto profundo)
    functional_rich: List[Dict[str, Any]] = []   # lista de FunctionalRequirement como dict
    non_functional_rich: List[Dict[str, Any]] = []
    valid: bool = False


# ─── Sub-modelos para Design ──────────────────────────
class UserFlow(BaseModel):
    id: str           # FLOW-01
    rf_ref: str = ""  # RF-01
    name: str
    steps: List[str] = []
    happy_path: bool = True
    edge_cases: List[str] = []


class Screen(BaseModel):
    id: str           # SCR-01
    name: str
    purpose: str = ""
    components: List[str] = []
    states: List[str] = []


class DesignState(BaseModel):
    # Listas planas (compatibilidad)
    flows: List[str] = []
    states: List[str] = []       # nombres de pantallas
    wireframes: Optional[List[str]] = []
    prototype_links: Optional[List[str]] = []
    decisions: List[str] = []
    # Datos enriquecidos
    flows_rich: List[Dict[str, Any]] = []    # UserFlow como dict
    screens_rich: List[Dict[str, Any]] = []  # Screen como dict
    wireframes_rich: List[Dict[str, Any]] = []
    decisions_rich: List[Dict[str, Any]] = []
    figma_prompt: str = ""
    completed: bool = False


# ─── Sub-modelos para Architecture ───────────────────
class C4Model(BaseModel):
    context: str = ""
    container: str = ""
    component: Optional[str] = None


class DbTable(BaseModel):
    table: str
    fields: List[Dict[str, str]] = []   # {name, type, constraints}
    relations: List[str] = []


class ApiEndpoint(BaseModel):
    method: str         # GET|POST|PUT|DELETE
    endpoint: str       # /ruta
    rf_ref: str = ""
    auth_required: bool = True
    request_body: Dict[str, Any] = {}
    response_200: Dict[str, Any] = {}
    errors: List[str] = []


class ArchitectureState(BaseModel):
    style: Optional[Literal["monolith", "modular", "microservices", "serverless", "event-driven"]] = None
    c4: C4Model = Field(default_factory=C4Model)
    tech_stack: Dict[str, str] = {}
    decisions: List[str] = []
    mermaid_diagram: str = ""           # diagrama generado por el LLM
    db_schema: List[Dict[str, Any]] = []     # DbTable como dict
    api_contract: List[Dict[str, Any]] = []  # ApiEndpoint como dict
    completed: bool = False


# ─── Resto de modelos (sin cambios estructurales) ────
class ScrumState(BaseModel):
    epics: List[str] = []
    user_stories: List[str] = []
    backlog: List[str] = []
    tasks: List[str] = []
    acceptance_criteria: List[str] = []
    approved: bool = False


class SpecState(BaseModel):
    open_spec_files: List[str] = []
    coding_rules: List[str] = []
    file_boundaries: List[str] = []
    test_expectations: List[str] = []
    forbidden_actions: List[str] = []
    project_md: str = ""                    # contenido openspec/project.md
    openspec_specs: List[Dict[str, Any]] = []   # [{domain, path, content|content_lines}]
    ready: bool = False


class DevelopmentState(BaseModel):
    current_task: str = ""
    commits: List[str] = []
    changed_files: List[str] = []
    ready_for_review: bool = False
    block_reason: Optional[str] = None


class ReviewState(BaseModel):
    status: Optional[ReviewStatus] = None
    findings: List[str] = []
    required_changes: List[str] = []


class SDLCState(BaseModel):
    status: Optional[ComplianceStatus] = None
    violations: List[str] = []
    approvals: List[str] = []


class BootstrapState(BaseModel):
    repo_name: str = ""
    stack_proposal: Dict[str, str] = {}
    scripts: List[str] = []
    status: BootstrapStatus = BootstrapStatus.PENDING


class AgentUsage(BaseModel):
    input_tokens:  int   = 0
    output_tokens: int   = 0
    cost_usd:      float = 0.0

class MeetingState(BaseModel):
    notes: str
    attachments: Optional[List[str]] = []

class State(BaseModel):
    meeting: MeetingState
    requirements: RequirementsState = Field(default_factory=RequirementsState)
    design: DesignState = Field(default_factory=DesignState)
    architecture: ArchitectureState = Field(default_factory=ArchitectureState)
    scrum: ScrumState = Field(default_factory=ScrumState)
    spec: SpecState = Field(default_factory=SpecState)
    bootstrap: BootstrapState = Field(default_factory=BootstrapState)
    development: DevelopmentState = Field(default_factory=DevelopmentState)
    review: ReviewState = Field(default_factory=ReviewState)
    sdlc: SDLCState = Field(default_factory=SDLCState)
    # Control de flujo
    iteration_count: int = 0
    max_iterations:  int = 5
    human_approved:      bool = True
    last_reviewed_agent: str  = ""
    # Tracking de costos
    cost_tracker:   Dict[str, AgentUsage] = Field(default_factory=dict)
    total_cost_usd: float = 0.0