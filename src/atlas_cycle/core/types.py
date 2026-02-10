"""Type definitions for Atlas Cycle."""

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


class NodeType(str, Enum):
    """Types of nodes in flow graph."""

    SEARCH = "search"
    SOLVE = "solve"
    ANSWER = "answer"


class NodeState(str, Enum):
    """Execution states for graph nodes."""

    PENDING = "pending"
    EXECUTING = "executing"
    COMPLETED = "completed"
    FAILED = "failed"


class OperatorType(str, Enum):
    """Types of expansion operators in solution search."""

    PRIMARY = "primary"
    INTRA_BRANCH = "intra_branch"
    CROSS_BRANCH = "cross_branch"
    MULTI_BRANCH = "multi_branch"


class MemoryType(str, Enum):
    """Types of memory systems."""

    SPM = "strategy_procedural"
    TEM = "task_episodic"
    SKM = "semantic_knowledge"


class Hypothesis(BaseModel):
    """A generated hypothesis or research question."""

    id: str = Field(description="Unique identifier")
    description: str = Field(description="Natural language description")
    rationale: str = Field(description="Reasoning behind the hypothesis")
    domain: str = Field(description="Scientific domain")
    confidence: float = Field(default=0.5, ge=0.0, le=1.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)


class Proposal(BaseModel):
    """An experimental proposal or solution candidate."""

    id: str = Field(description="Unique identifier")
    hypothesis_id: Optional[str] = Field(default=None, description="Parent hypothesis")
    code: Optional[str] = Field(default=None, description="Executable code")
    parameters: Dict[str, Any] = Field(
        default_factory=dict, description="Configuration parameters"
    )
    protocol: Optional[str] = Field(default=None, description="Experimental protocol")
    operator: OperatorType = Field(default=OperatorType.PRIMARY)
    parent_id: Optional[str] = Field(default=None)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)


class Evaluation(BaseModel):
    """Evaluation results for a proposal."""

    proposal_id: str
    metrics: Dict[str, float] = Field(description="Quantitative metrics")
    success: bool = Field(description="Whether execution succeeded")
    feedback: str = Field(description="Qualitative feedback")
    execution_time: float = Field(description="Time taken in seconds")
    error: Optional[str] = Field(default=None)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.now)


class Experiment(BaseModel):
    """A complete experiment including proposal and evaluation."""

    proposal: Proposal
    evaluation: Optional[Evaluation] = None
    iteration: int = Field(description="Iteration number in search")


class Result(BaseModel):
    """Final results from a discovery task."""

    objective: str
    best_solution: Optional[Proposal] = None
    all_experiments: List[Experiment] = Field(default_factory=list)
    improvement: Optional[float] = None
    baseline_metrics: Dict[str, float] = Field(default_factory=dict)
    final_metrics: Dict[str, float] = Field(default_factory=dict)
    discovery_report: str = Field(default="")
    iterations: int = Field(default=0)
    total_time: float = Field(default=0.0)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class Memory(BaseModel):
    """Base memory structure."""

    id: str
    content: Union[str, Dict[str, Any]]
    embedding: Optional[List[float]] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.now)
    last_accessed: datetime = Field(default_factory=datetime.now)
    access_count: int = Field(default=0)


class SPMPattern(BaseModel):
    """Strategy-Procedural Memory pattern."""

    trajectory_id: str
    decision_points: List[Dict[str, Any]] = Field(default_factory=list)
    effective_actions: List[Dict[str, Any]] = Field(default_factory=list)
    failure_modes: List[Dict[str, Any]] = Field(default_factory=list)
    success_rate: float = Field(ge=0.0, le=1.0)
    domain: str
    embedding: Optional[List[float]] = None


class TEMEpisode(BaseModel):
    """Task-Episodic Memory episode."""

    episode_id: str
    method: Proposal
    metrics: Dict[str, float]
    improvement: bool
    feedback: str
    timestamp: datetime = Field(default_factory=datetime.now)


class SKMExperience(BaseModel):
    """Semantic-Knowledge Memory experience."""

    experience_id: str
    methodology: str
    principle: str
    applicability: List[str] = Field(default_factory=list)
    evidence: List[str] = Field(default_factory=list)
    novelty_score: float = Field(ge=0.0, le=1.0)
    embedding: Optional[List[float]] = None
    last_updated: datetime = Field(default_factory=datetime.now)
