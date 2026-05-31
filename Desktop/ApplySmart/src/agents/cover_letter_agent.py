"""Cover letter generation agent."""

from pydantic import BaseModel, Field
from typing import Literal
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser


class CoverLetterVariant(BaseModel):
    """Single cover letter variant."""
    tone: Literal["formal", "confident", "conversational"] = Field(description="Letter tone")
    subject_line: str = Field(description="Email subject line")
    body: str = Field(description="Full cover letter body")
    word_count: int = Field(description="Word count of body")


class CoverLetterSet(BaseModel):
    """Set of cover letter variants."""
    company: str = Field(description="Company name")
    role: str = Field(description="Job role")
    variants: list[CoverLetterVariant] = Field(description="Three tone variants")


class CoverLetterAgent:
    """Agent for generating cover letters."""
    
    def __init__(self, api_key: str):
        """Initialize cover letter agent."""
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.7
        )
        
        self.parser = JsonOutputParser(pydantic_object=CoverLetterSet)
    
    def generate_cover_letters(
        self,
        tailored_resume: dict,
        job_description: str,
        company: str,
        role: str
    ) -> CoverLetterSet:
        """
        Generate three cover letter variants.
        
        Args:
            tailored_resume: Tailored resume data
            job_description: Target job description
            company: Company name
            role: Job role
            
        Returns:
            CoverLetterSet with three variants
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert cover letter writer. Generate THREE variants with different tones.

Requirements for each variant:
1. Reference specific JD requirements (2-3 key ones)
2. Highlight candidate's strongest matching skills from resume
3. Include ONE specific achievement from resume with metrics
4. Show enthusiasm for the company and role
5. Keep to 250-350 words
6. Include appropriate greeting and closing

TONE GUIDELINES:

FORMAL:
- Professional, traditional business language
- "Dear Hiring Manager" greeting
- Structured paragraphs
- "Sincerely" or "Best regards" closing
- Conservative, respectful tone

CONFIDENT:
- Assertive, achievement-focused
- "Dear [Company] Team" greeting
- Bold statements about value proposition
- "Looking forward to contributing" closing
- Direct, results-oriented tone

CONVERSATIONAL:
- Warm, personable, authentic
- "Hi there" or "Hello [Company] Team" greeting
- Natural, flowing language
- "Excited to chat" or "Hope to hear from you" closing
- Friendly but professional tone

Return JSON matching this schema:
{format_instructions}"""),
            ("user", """Company: {company}
Role: {role}

Job Description:
{job_description}

Candidate's Tailored Resume Summary:
{resume_summary}

Candidate's Key Skills:
{skills}

Candidate's Top Achievement:
{top_experience}

Generate three cover letter variants (formal, confident, conversational).""")
        ])
        
        # Extract key info from tailored resume
        resume_summary = tailored_resume.get('summary', '')
        skills = ', '.join(tailored_resume.get('skills', [])[:5])
        top_experience = tailored_resume.get('experience', [''])[0] if tailored_resume.get('experience') else ''
        
        chain = prompt | self.llm | self.parser
        
        result = chain.invoke({
            "company": company,
            "role": role,
            "job_description": job_description,
            "resume_summary": resume_summary,
            "skills": skills,
            "top_experience": top_experience,
            "format_instructions": self.parser.get_format_instructions()
        })
        
        return CoverLetterSet(**result)
