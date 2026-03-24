from pydantic import BaseModel, Field
from typing import List
from enum import Enum


class StrengthLevel(str, Enum):
    STRONG = "strong"
    MODERATE = "moderate"
    WEAK = "weak"


class SectionScore(BaseModel):
    section_name: str
    score: int = Field(ge=0, le=10, description="Score out of 10")
    feedback: str
    suggestions: List[str]


class ATSAnalysis(BaseModel):
    ats_score: int = Field(ge=0, le=100, description="ATS compatibility score")
    missing_keywords: List[str]
    formatting_issues: List[str]


class ResumeReviewResult(BaseModel):
    overall_score: int = Field(ge=0, le=100)
    grade: str  
    strength_level: StrengthLevel
    section_scores: List[SectionScore]  # stuff like Summary, Skills, Experience, Education
    top_strengths: List[str]
    critical_gaps: List[str]
    quick_wins: List[str]               # Easy fixes the user can do right now
    ats_analysis: ATSAnalysis
    recruiter_verdict: str              # Short paragraph spoken as a real recruiter
    rewrite_hints: List[str]            # Specific bullet rewrites or additions