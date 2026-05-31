"""ATS compatibility scoring agent."""

from pydantic import BaseModel, Field
from typing import Literal
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser


class ATSIssue(BaseModel):
    """Individual ATS compatibility issue."""
    issue_type: Literal["keyword", "structure", "formatting", "action_verb"] = Field(description="Type of issue")
    severity: Literal["critical", "warning", "suggestion"] = Field(description="Issue severity")
    description: str = Field(description="What the issue is")
    fix: str = Field(description="How to fix it")


class ATSReport(BaseModel):
    """Complete ATS compatibility report."""
    overall_ats_score: int = Field(description="Overall ATS score (0-100)", ge=0, le=100)
    keyword_score: int = Field(description="Keyword match score (0-100)", ge=0, le=100)
    structure_score: int = Field(description="Structure score (0-100)", ge=0, le=100)
    formatting_score: int = Field(description="Formatting score (0-100)", ge=0, le=100)
    action_verb_score: int = Field(description="Action verb usage score (0-100)", ge=0, le=100)
    missing_keywords: list[str] = Field(description="Important keywords missing from resume")
    issues: list[ATSIssue] = Field(description="List of all ATS issues found")
    ats_optimized_keywords: list[str] = Field(description="Exact keywords to insert for optimization")


class ATSAgent:
    """Agent for ATS compatibility analysis."""
    
    def __init__(self, api_key: str):
        """Initialize ATS agent."""
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.1
        )
        
        self.parser = JsonOutputParser(pydantic_object=ATSReport)
    
    def analyze_ats(self, resume_text: str, job_description: str) -> ATSReport:
        """
        Analyze ATS compatibility of resume.
        
        Args:
            resume_text: Full resume text
            job_description: Target job description
            
        Returns:
            ATSReport with scores and recommendations
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an ATS (Applicant Tracking System) expert. Analyze resume compatibility.

Check these areas:

1. KEYWORD SCORE (0-100):
   - Extract all important keywords from JD (skills, tools, technologies, job titles)
   - Check presence and density in resume
   - Penalize if keywords appear <2 times or >10 times (keyword stuffing)

2. STRUCTURE SCORE (0-100):
   - Standard section headings: Summary/Objective, Work Experience, Skills, Education
   - Optional but good: Projects, Certifications, Awards
   - Penalize: Missing standard sections, unclear headings

3. FORMATTING SCORE (0-100):
   - ATS-friendly: Simple text, clear hierarchy, standard fonts
   - ATS-breaking: Tables, columns, text boxes, headers/footers, images, graphics
   - Check for special characters that might break parsing

4. ACTION VERB SCORE (0-100):
   - Count strong action verbs in experience bullets
   - Examples: Led, Developed, Implemented, Achieved, Optimized
   - Penalize passive voice and weak verbs (Responsible for, Worked on)

Overall ATS Score = (keyword_score * 0.4) + (structure_score * 0.25) + (formatting_score * 0.2) + (action_verb_score * 0.15)

Return JSON matching this schema:
{format_instructions}"""),
            ("user", """Resume:
{resume}

Job Description:
{job_description}

Analyze ATS compatibility and provide specific fixes.""")
        ])
        
        chain = prompt | self.llm | self.parser
        
        result = chain.invoke({
            "resume": resume_text,
            "job_description": job_description,
            "format_instructions": self.parser.get_format_instructions()
        })
        
        return ATSReport(**result)
