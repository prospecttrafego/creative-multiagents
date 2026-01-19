"""Crews para o Creative Planner Pipeline."""

from creative_planner.crews.research import ResearchCrew
from creative_planner.crews.strategy import StrategyCrew
from creative_planner.crews.scriptwriting import ScriptwritingCrew
from creative_planner.crews.storyboard import StoryboardCrew
from creative_planner.crews.testing import TestingMatrixCrew
from creative_planner.crews.qa import QACrew
from creative_planner.crews.packaging import PackagingCrew
from creative_planner.crews.debates import (
    DiagnosticDebateCrew,
    StrategyDebateCrew,
    VariationsDebateCrew,
    FinalReviewDebateCrew,
)

__all__ = [
    # Crews de Fase
    "ResearchCrew",
    "StrategyCrew",
    "ScriptwritingCrew",
    "StoryboardCrew",
    "TestingMatrixCrew",
    "QACrew",
    "PackagingCrew",
    # Crews de Debate (Hierarquicas)
    "DiagnosticDebateCrew",
    "StrategyDebateCrew",
    "VariationsDebateCrew",
    "FinalReviewDebateCrew",
]
