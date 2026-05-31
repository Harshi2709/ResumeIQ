"""Resume tailoring agent with confidence scoring."""

from pydantic import BaseModel, Field
from typing import Literal
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser


class SectionScore(BaseModel):
    """Score for a single resume section."""
    section: str = Field(description="Section name (Summary, Skills, Experience, Projects, Education)")
    before_score: int = Field(description="Match score before tailoring (0-100)", ge=0, le=100)
    after_score: int = Field(description="Match score after tailoring (0-100)", ge=0, le=100)
    changes_made: list[str] = Field(description="List of specific changes made to this section")


class TailoredResume(BaseModel):
    """Complete tailored resume with scoring."""
    summary: str = Field(description="Tailored professional summary")
    skills: list[str] = Field(description="List of tailored skills")
    experience: list[str] = Field(description="List of tailored experience bullet points")
    projects: list[str] = Field(description="List of tailored project descriptions")
    education: str = Field(description="Tailored education section")
    section_scores: list[SectionScore] = Field(description="Scores for each section")
    overall_match_improvement: int = Field(description="Overall improvement percentage", ge=0, le=100)


class ResumeAgent:
    """Agent for tailoring resumes to job descriptions."""
    
    def __init__(self, api_key: str):
        """Initialize resume agent."""
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.3
        )
        
        self.parser = JsonOutputParser(pydantic_object=TailoredResume)
    
    def tailor_resume(self, resume_chunks: list[str], job_description: str) -> TailoredResume:
        """
        Tailor resume to match job description.
        
        Args:
            resume_chunks: List of resume text chunks
            job_description: Target job description
            
        Returns:
            TailoredResume with scores and improvements
        """
        resume_text = "\n\n".join(resume_chunks)
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert resume writer. Your task is to tailor a resume to match a job description.

For each section (Summary, Skills, Experience, Projects, Education):
1. Analyze the original content and score its match to the JD (0-100)
2. Rewrite it to align with JD keywords, requirements, and tone
3. Score the tailored version (0-100)
4. List specific changes made

Guidelines:
- Use keywords from the job description naturally
- Quantify achievements where possible
- Keep bullet points concise and impactful
- Maintain truthfulness - enhance, don't fabricate
- Use action verbs that match the JD tone
- Prioritize requirements mentioned in the JD

Return your response as JSON matching this schema:
{format_instructions}"""),
            ("user", """Original Resume:
{resume}

Job Description:
{job_description}

Tailor this resume to maximize match with the job description.""")
        ])
        
        chain = prompt | self.llm | self.parser
        
        result = chain.invoke({
            "resume": resume_text,
            "job_description": job_description,
            "format_instructions": self.parser.get_format_instructions()
        })
        
        return TailoredResume(**result)
