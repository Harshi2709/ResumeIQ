"""Interview preparation agent with mock interview and gap tutoring."""

from pydantic import BaseModel, Field
from typing import Literal, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from tavily import TavilyClient


class InterviewQuestion(BaseModel):
    """Single interview question with metadata."""
    question: str = Field(description="The interview question")
    type: Literal["technical", "behavioural", "company", "situational"] = Field(description="Question type")
    difficulty: Literal["easy", "medium", "hard"] = Field(description="Difficulty level")
    related_skill: str = Field(description="Skill this question tests")
    why_asked: str = Field(description="Why interviewer would ask this")
    ideal_answer_hint: str = Field(description="Bullet points for ideal answer")
    follow_up: str = Field(description="Likely follow-up question")


class QuestionSet(BaseModel):
    """Set of interview questions."""
    questions: list[InterviewQuestion] = Field(description="List of interview questions")
    company_insights: str = Field(description="Company research insights from web search")


class AnswerFeedback(BaseModel):
    """Feedback on candidate's answer."""
    score: int = Field(description="Answer score (0-10)", ge=0, le=10)
    what_was_good: str = Field(description="Positive aspects of the answer")
    what_was_missing: str = Field(description="What could be improved")
    model_answer_summary: str = Field(description="Brief model answer")
    next_difficulty: Literal["easy", "medium", "hard"] = Field(description="Suggested next difficulty")


class InterviewAgent:
    """Agent for interview preparation."""
    
    def __init__(self, api_key: str, tavily_api_key: str):
        """Initialize interview agent."""
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-1.5-flash",
            google_api_key=api_key,
            temperature=0.6
        )
        
        self.tavily = TavilyClient(api_key=tavily_api_key)
        self.question_parser = JsonOutputParser(pydantic_object=QuestionSet)
        self.feedback_parser = JsonOutputParser(pydantic_object=AnswerFeedback)
    
    def generate_questions(
        self,
        gap_report: dict,
        job_description: str,
        company: str
    ) -> QuestionSet:
        """
        Generate interview questions based on skill gaps.
        
        Args:
            gap_report: Skill gap analysis report
            job_description: Target job description
            company: Company name
            
        Returns:
            QuestionSet with weighted questions
        """
        # Research company
        company_insights = self._research_company(company)
        
        # Extract gap priorities
        top_gaps = gap_report.get('top_3_priorities', [])
        missing_skills = [s['skill'] for s in gap_report.get('missing_skills', [])]
        partial_skills = [s['skill'] for s in gap_report.get('partial_matches', [])]
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert technical interviewer. Generate a comprehensive question set.

QUESTION DISTRIBUTION:
- 40% on missing/partial skills (candidate's weak areas)
- 30% on matched skills (verify depth)
- 20% behavioral (STAR format)
- 10% company-specific

DIFFICULTY LEVELS:
- Easy: Definitions, basic concepts, simple scenarios
- Medium: Application, problem-solving, trade-offs
- Hard: System design, complex scenarios, edge cases

QUESTION TYPES:
1. Technical: Coding, algorithms, system design, debugging
2. Behavioural: STAR format (Situation, Task, Action, Result)
3. Company: Culture fit, company-specific tech stack
4. Situational: Hypothetical scenarios, decision-making

Generate 12-15 questions total. For each question provide:
- Clear, specific question text
- Why it's being asked
- Hints for ideal answer (bullet points)
- Relevant follow-up question

Return JSON matching this schema:
{format_instructions}"""),
            ("user", """Company: {company}
Job Description: {job_description}

Company Research:
{company_insights}

Candidate's Top 3 Gap Priorities:
{top_gaps}

Missing Skills:
{missing_skills}

Partial Skills:
{partial_skills}

Generate weighted interview questions focusing on gaps.""")
        ])
        
        chain = prompt | self.llm | self.question_parser
        
        result = chain.invoke({
            "company": company,
            "job_description": job_description,
            "company_insights": company_insights,
            "top_gaps": ', '.join(top_gaps),
            "missing_skills": ', '.join(missing_skills[:5]),
            "partial_skills": ', '.join(partial_skills[:5]),
            "format_instructions": self.question_parser.get_format_instructions()
        })
        
        return QuestionSet(**result)
    
    def score_answer(
        self,
        question: str,
        ideal_answer_hint: str,
        candidate_answer: str,
        current_difficulty: str
    ) -> AnswerFeedback:
        """
        Score candidate's answer and provide feedback.
        
        Args:
            question: The interview question
            ideal_answer_hint: Hints for ideal answer
            candidate_answer: Candidate's actual answer
            current_difficulty: Current question difficulty
            
        Returns:
            AnswerFeedback with score and suggestions
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an experienced interviewer scoring candidate answers.

SCORING CRITERIA (0-10):
- 9-10: Excellent - Complete, structured, with examples
- 7-8: Good - Covers main points, minor gaps
- 5-6: Adequate - Basic understanding, missing depth
- 3-4: Weak - Incomplete, lacks clarity
- 0-2: Poor - Incorrect or off-topic

Provide:
1. Numerical score (0-10)
2. What was good about the answer
3. What was missing or could improve
4. Brief model answer summary
5. Next difficulty recommendation:
   - If score >= 8: increase difficulty
   - If score 5-7: maintain difficulty
   - If score < 5: decrease difficulty

Return JSON matching this schema:
{format_instructions}"""),
            ("user", """Question: {question}

Ideal Answer Should Include:
{ideal_answer_hint}

Candidate's Answer:
{candidate_answer}

Current Difficulty: {current_difficulty}

Score this answer and provide feedback.""")
        ])
        
        chain = prompt | self.llm | self.feedback_parser
        
        result = chain.invoke({
            "question": question,
            "ideal_answer_hint": ideal_answer_hint,
            "candidate_answer": candidate_answer,
            "current_difficulty": current_difficulty,
            "format_instructions": self.feedback_parser.get_format_instructions()
        })
        
        return AnswerFeedback(**result)
    
    def explain_concept(self, skill: str, gap_context: str) -> str:
        """
        Explain a concept from the gap report.
        
        Args:
            skill: Skill to explain
            gap_context: Context from gap report
            
        Returns:
            Detailed explanation
        """
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are a patient technical tutor. Explain concepts clearly and thoroughly.

Structure your explanation:
1. What it is (simple definition)
2. Why it matters (use cases, benefits)
3. Key concepts (break down components)
4. Practical example (real-world scenario)
5. Common interview questions about it
6. Quick learning path (resources, practice)

Keep explanations clear, practical, and interview-focused."""),
            ("user", """Skill to explain: {skill}

Context from candidate's gap analysis:
{gap_context}

Provide a comprehensive explanation to help the candidate prepare for interviews.""")
        ])
        
        chain = prompt | self.llm
        
        result = chain.invoke({
            "skill": skill,
            "gap_context": gap_context
        })
        
        return result.content
    
    def _research_company(self, company: str) -> str:
        """Research company using Tavily."""
        try:
            query = f"{company} software engineer interview process tech stack culture"
            results = self.tavily.search(query, max_results=3)
            
            insights = []
            for result in results.get('results', []):
                insights.append(f"- {result.get('content', '')}")
            
            return "\n".join(insights) if insights else "No specific company insights found."
            
        except Exception as e:
            return f"Company research unavailable: {str(e)}"
