"""Skill gap analysis agent."""

from pydantic import BaseModel, Field
from typing import Literal
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser


class SkillItem(BaseModel):
    """Individual skill with match status."""
    skill: str = Field(description="Skill name")
    category: Literal["technical", "soft", "domain", "tool"] = Field(description="Skill category")
    priority: Literal["required", "preferred"] = Field(description="Priority level from JD")
    match_status: Literal["matched", "partial", "missing"] = Field(description="Match status")
    notes: str = Field(description="Additional context or explanation")


class SkillGapReport(BaseModel):
    """Complete skill gap analysis report."""
    matched_skills: list[SkillItem] = Field(description="Skills candidate has that match JD")
    partial_matches: list[SkillItem] = Field(description="Skills partially matched")
    missing_skills: list[SkillItem] = Field(description="Skills from JD that candidate lacks")
    overall_match_score: int = Field(description="Overall skill match score (0-100)", ge=0, le=100)
    top_3_priorities: list[str] = Field(description="Top 3 skills to learn/improve")
    learning_suggestions: dict[str, str] = Field(description="Skill -> learning resource/suggestion")


class GapAgent:
    """Agent for analyzing skill gaps."""
    
    def __init__(self, api_key: str):
        """Initialize gap agent."""
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.2
        )
        
        self.parser = JsonOutputParser(pydantic_object=SkillGapReport)
    
    def analyze_gaps(self, resume_chunks: list[str], job_description: str) -> SkillGapReport:
        """
        Analyze skill gaps between resume and job description.
        
        Args:
            resume_chunks: List of resume text chunks
            job_description: Target job description
            
        Returns:
            SkillGapReport with detailed analysis
        """
        resume_text = "\n\n".join(resume_chunks)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert career coach specializing in skill gap analysis.

Your task:
1. Extract all skills from the candidate's resume (technical, soft, domain, tools)
2. Extract all required and preferred skills from the job description
3. Match candidate skills against JD requirements
4. Classify each JD skill as: matched, partial, or missing
5. Calculate overall match score (required skills weighted 2x)
6. Identify top 3 priority gaps to address
7. Suggest specific learning resources for each gap

Scoring formula:
- Matched required skill: +10 points
- Matched preferred skill: +5 points
- Partial required: +5 points
- Partial preferred: +2 points
- Missing required: 0 points
- Normalize to 0-100 scale

Return JSON matching this schema:
{format_instructions}"""),
            ("user", """Candidate Resume:
{resume}

Job Description:
{job_description}

Analyze the skill gaps and provide actionable recommendations.""")
        ])
        
        chain = prompt | self.llm | self.parser
        
        result = chain.invoke({
            "resume": resume_text,
            "job_description": job_description,
            "format_instructions": self.parser.get_format_instructions()
        })
        
        return SkillGapReport(**result)
