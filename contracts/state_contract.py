from enum import Enum
from pydantic import BaseModel, Field
from typing import List, Dict, Optional, Literal


class ReviewStatus(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class ComplianceStatus(str, Enum):
    OK = "OK"
    BLOCKED = "BLOCKED"


class BootstrapStatus(str, Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"


class MeetingState(BaseModel):
    notes: str
    attachments: Optional[List[str]] = []


class RequirementsState(BaseModel):
    functional: List[str] = []
    non_functional: List[str] = []
    constraints: List[str] = []
    assumptions: List[str] = []
    valid: bool = False


class DesignState(BaseModel):
    flows: List[str] = []
    states: List[str] = []
    wireframes: Optional[List[str]] = []
    prototype_links: Optional[List[str]] = []
    decisions: List[str] = []
    completed: bool = False


class C4Model(BaseModel):
    context: str = ""
    container: str = ""
    component: Optional[str] = None


class ArchitectureState(BaseModel):
    style: Optional[Literal["monolith", "modular", "microservices", "serverless", "event-driven"]] = None
    c4: C4Model = Field(default_factory=C4Model)
    tech_stack: Dict[str, str] = {}
    decisions: List[str] = []
    completed: bool = False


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
    # Protección contra loops infinitos
    iteration_count: int = 0
    max_iterations: int = 5
    human_approved:      bool  = True
    last_reviewed_agent: str   = ""
    cost_tracker:        Dict[str, AgentUsage] = Field(default_factory=dict)
    total_cost_usd:      float = 0.0
    total_tokens:        int   = 0