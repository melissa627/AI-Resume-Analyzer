from pydantic import BaseModel, Field


class ResumeProfile(BaseModel):
    skills: list[str] = Field(default_factory=list)
    years_experience: float | None = None
    roles: list[str] = Field(default_factory=list)
    education: list[str] = Field(default_factory=list)


class JobRequirements(BaseModel):
    required_skills: list[str] = Field(default_factory=list)
    nice_to_have: list[str] = Field(default_factory=list)
    min_years_experience: float | None = None


class AnalysisReport(BaseModel):
    match_score: int = Field(ge=0, le=100)
    matched_skills: list[str]
    missing_skills: list[str]
    suggestions: list[str]
    summary: str
