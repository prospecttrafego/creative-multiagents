"""Modelos Pydantic para o Creative Planner."""

from creative_planner.models.state import PipelineState, PhaseStatus
from creative_planner.models.inputs import (
    CampaignBrief,
    CampaignObjective,
    Platform,
    ProductionBudget,
    ProjectScope,
)
from creative_planner.models.outputs import (
    CreativeSpec,
    Script,
    HookVariation,
    CTAVariation,
    Storyboard,
    Beat,
    Shot,
    TestingMatrix,
    TestCell,
    TestDimension,
    QAReport,
    ComplianceFlag,
    ScriptPack,
    StoryboardPack,
    TestingPlan,
    ExecutiveSummary,
)
from creative_planner.models.debate import (
    DebateResult,
    AgentPerspective,
    DissentingOpinion,
)

__all__ = [
    # State
    "PipelineState",
    "PhaseStatus",
    # Inputs
    "CampaignBrief",
    "CampaignObjective",
    "Platform",
    "ProductionBudget",
    "ProjectScope",
    # Outputs
    "CreativeSpec",
    "Script",
    "HookVariation",
    "CTAVariation",
    "Storyboard",
    "Beat",
    "Shot",
    "TestingMatrix",
    "TestCell",
    "TestDimension",
    "QAReport",
    "ComplianceFlag",
    "ScriptPack",
    "StoryboardPack",
    "TestingPlan",
    "ExecutiveSummary",
    # Debate
    "DebateResult",
    "AgentPerspective",
    "DissentingOpinion",
]
