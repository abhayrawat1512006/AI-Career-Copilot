from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class ExperienceItem(BaseModel):
    title: str = Field(description="Job title or role")
    company: str = Field(description="Company or organization name")
    duration: Optional[str] = Field(default=None, description="Dates or timeframe")
    description: str = Field(description="Summary of achievements and key responsibilities")
    technologies: List[str] = Field(default_factory=list, description="Tools or languages used")


class EducationItem(BaseModel):
    degree: str = Field(description="Degree or certification name")
    institution: str = Field(description="University or school")
    year: Optional[str] = Field(default=None, description="Graduation year")
    details: Optional[str] = Field(default=None, description="Honors or major course details")


class ProjectItem(BaseModel):
    name: str = Field(description="Project title")
    description: str = Field(description="Overview of the project")
    technologies: List[str] = Field(default_factory=list, description="Tech stack used")
    link: Optional[str] = Field(default=None, description="URL or repository link")


class Resume(BaseModel):
    raw_text: str = Field(description="Extracted raw text from PDF/OCR")
    candidate_name: Optional[str] = Field(default="Candidate", description="Full name")
    email: Optional[str] = Field(default=None, description="Contact email")
    phone: Optional[str] = Field(default=None, description="Phone number")
    summary: Optional[str] = Field(default=None, description="Professional summary")
    skills: List[str] = Field(default_factory=list, description="Extracted skills")
    experience: List[ExperienceItem] = Field(default_factory=list, description="Work history")
    education: List[EducationItem] = Field(default_factory=list, description="Academic history")
    projects: List[ProjectItem] = Field(default_factory=list, description="Notable projects")


class JobDescription(BaseModel):
    raw_text: str = Field(description="Full text of the job description")
    title: str = Field(description="Target role title")
    company: Optional[str] = Field(default="Target Company", description="Hiring company")
    required_skills: List[str] = Field(default_factory=list, description="Must-have technical & soft skills")
    preferred_skills: List[str] = Field(default_factory=list, description="Nice-to-have skills")
    experience_required: Optional[str] = Field(default=None, description="Years or level of experience")
    responsibilities: List[str] = Field(default_factory=list, description="Key duties")


class ATSScoreBreakdown(BaseModel):
    overall_score: float = Field(description="Composite score 0-100")
    keyword_score: float = Field(description="Exact keyword match score 0-100")
    semantic_score: float = Field(description="Vector embedding similarity score 0-100")
    llm_score: float = Field(description="Qualitative LLM evaluation score 0-100")
    matched_skills: List[str] = Field(default_factory=list, description="Skills present in both resume and JD")
    missing_skills: List[str] = Field(default_factory=list, description="Key skills missing from resume")
    section_breakdown: Dict[str, float] = Field(default_factory=dict, description="Score by section (Skills, Exp, Edu)")
    formatting_critique: List[str] = Field(default_factory=list, description="Formatting & structure feedback")


class AnalysisResult(BaseModel):
    analysis_id: str
    ats_score: ATSScoreBreakdown
    summary_verdict: str
    key_strengths: List[str]
    critical_gaps: List[str]
    suggested_actions: List[str]


class CoverLetter(BaseModel):
    title: str
    body: str
    tone: str
    candidate_name: str
    company_name: str
    highlighted_skills: List[str]


class InterviewQuestion(BaseModel):
    question: str
    category: str  # Technical, Behavioral, System Design, HR
    context: str   # Why this question was chosen based on Resume/JD
    sample_answer_outline: List[str]


class LearningRoadmapStep(BaseModel):
    phase: int
    topic: str
    estimated_hours: int
    resources: List[str]
    description: str


class LearningRoadmap(BaseModel):
    target_role: str
    total_estimated_weeks: int
    missing_skills_covered: List[str]
    steps: List[LearningRoadmapStep]
