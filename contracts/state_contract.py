from enum import Enum
from pydantic import BaseModel,Field
from typing import List,Dict,Optional,Literal

class ReviewStatus(str, Enum):
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"

class CompilanceStatus(str,Enum):
    OK = "OK"
    BLOCKED = "BLOCKED"

class BootstrapStatus(str,Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"

class MeetingState(BaseModel):
    notes: str
    attatchments: Optional[List[str]] = []

class RequirementsState(BaseModel):
    functional:List[str] = []
    non_functional:List[str] = []
    constraints:List[str] = []
    assumptions:List[str] = []
    valid: bool = False

class DesignState(BaseModel):
    flows:List[str] = []
    states:List[str] = []
    wireframes:Optional[List[str]] = []
    prototipe_links:Optional[List[str]] = []
    desicions:List[str] = []
    completed: bool = False

class C4Model(BaseModel):
    context: str
    constiner: str
    component:Optional[str] = None

class ArchitectureState(BaseModel):
    style: Optional[Literal['monolith', 'modular', 'microservices', 'serverless', 'event-driven']] = None
    c4: C4Model
    tech_stack: Dict[str, str] = {}
    desicions:List[str] = []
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
    current_task: str
    commits: List[str] = []
    changed_files: List[str] = []

class ReviewState(BaseModel):
    status: Optional[ReviewStatus] = None
    findings: List[str] = []

class SDLCState(BaseModel):
    status: Optional[CompilanceStatus] = None
    violations: List[str] = []

class BootstrapState(BaseModel):
    repo_name: str
    stack_proposal: Dict[str, str] = {}
    scripts:List[str] = []
    status: BootstrapStatus = BootstrapStatus.PENDING

class State(BaseModel):
    meeting: MeetingState
    requirements: RequirementsState
    design: DesignState
    architecture: ArchitectureState
    scrum: ScrumState
    spec: SpecState
    bootstrap: BootstrapState
    development: DevelopmentState
    review: ReviewState
    sdlc: SDLCState