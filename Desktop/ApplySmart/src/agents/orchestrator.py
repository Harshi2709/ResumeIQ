"""LangGraph orchestrator for multi-agent workflow."""

from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage
import operator

from src.agents.resume_agent import ResumeAgent, TailoredResume
from src.agents.gap_agent import GapAgent, SkillGapReport
from src.agents.ats_agent import ATSAgent, ATSReport
from src.agents.cover_letter_agent import CoverLetterAgent, CoverLetterSet
from src.agents.interview_agent import InterviewAgent, QuestionSet


class AgentState(TypedDict):
    """Shared state across all agents."""
    resume_text: str
    job_description: str
    company_name: str
    resume_chunks: list[str]
    gap_report: SkillGapReport
    tailored_resume: TailoredResume
    ats_report: ATSReport
    cover_letter_set: CoverLetterSet
    question_set: QuestionSet
    interview_history: Annotated[list[dict], operator.add]
    current_difficulty: str
    version_id: str
    errors: Annotated[list[str], operator.add]


class AgentOrchestrator:
    """Orchestrate multiple agents using LangGraph."""
    
    def __init__(self, gemini_api_key: str, tavily_api_key: str):
        """
        Initialize orchestrator with all agents.
        
        Args:
            gemini_api_key: Google Gemini API key
            tavily_api_key: Tavily API key
        """
        self.resume_agent = ResumeAgent(gemini_api_key)
        self.gap_agent = GapAgent(gemini_api_key)
        self.ats_agent = ATSAgent(gemini_api_key)
        self.cover_letter_agent = CoverLetterAgent(gemini_api_key)
        self.interview_agent = InterviewAgent(gemini_api_key, tavily_api_key)
        
        # Build the graph
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """Build LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("resume_agent", self._run_resume_agent)
        workflow.add_node("gap_agent", self._run_gap_agent)
        workflow.add_node("ats_agent", self._run_ats_agent)
        workflow.add_node("cover_letter_agent", self._run_cover_letter_agent)
        workflow.add_node("interview_agent", self._run_interview_agent)
        workflow.add_node("supervisor", self._supervisor_node)
        
        # Set entry point
        workflow.set_entry_point("supervisor")
        
        # Supervisor routes to all agents
        workflow.add_edge("supervisor", "resume_agent")
        workflow.add_edge("supervisor", "gap_agent")
        workflow.add_edge("supervisor", "ats_agent")
        
        # Cover letter depends on resume agent
        workflow.add_edge("resume_agent", "cover_letter_agent")
        
        # Interview agent depends on gap agent
        workflow.add_edge("gap_agent", "interview_agent")
        
        # All agents eventually end
        workflow.add_edge("cover_letter_agent", END)
        workflow.add_edge("interview_agent", END)
        workflow.add_edge("ats_agent", END)
        
        return workflow.compile()
    
    def _supervisor_node(self, state: AgentState) -> dict:
        """Supervisor node to coordinate agents."""
        # Just pass through - coordination happens via edges
        return {}
    
    def _run_resume_agent(self, state: AgentState) -> dict:
        """Run resume tailoring agent."""
        try:
            tailored_resume = self.resume_agent.tailor_resume(
                state["resume_chunks"],
                state["job_description"]
            )
            return {"tailored_resume": tailored_resume}
        except Exception as e:
            return {"errors": [f"Resume agent error: {str(e)}"]}
    
    def _run_gap_agent(self, state: AgentState) -> dict:
        """Run skill gap analysis agent."""
        try:
            gap_report = self.gap_agent.analyze_gaps(
                state["resume_chunks"],
                state["job_description"]
            )
            return {"gap_report": gap_report}
        except Exception as e:
            return {"errors": [f"Gap agent error: {str(e)}"]}
    
    def _run_ats_agent(self, state: AgentState) -> dict:
        """Run ATS compatibility agent."""
        try:
            ats_report = self.ats_agent.analyze_ats(
                state["resume_text"],
                state["job_description"]
            )
            return {"ats_report": ats_report}
        except Exception as e:
            return {"errors": [f"ATS agent error: {str(e)}"]}
    
    def _run_cover_letter_agent(self, state: AgentState) -> dict:
        """Run cover letter generation agent."""
        try:
            # Wait for tailored resume
            if not state.get("tailored_resume"):
                return {"errors": ["Cover letter agent: waiting for tailored resume"]}
            
            cover_letter_set = self.cover_letter_agent.generate_cover_letters(
                state["tailored_resume"].dict(),
                state["job_description"],
                state["company_name"],
                "Software Engineer"  # Extract from JD in production
            )
            return {"cover_letter_set": cover_letter_set}
        except Exception as e:
            return {"errors": [f"Cover letter agent error: {str(e)}"]}
    
    def _run_interview_agent(self, state: AgentState) -> dict:
        """Run interview preparation agent."""
        try:
            # Wait for gap report
            if not state.get("gap_report"):
                return {"errors": ["Interview agent: waiting for gap report"]}
            
            question_set = self.interview_agent.generate_questions(
                state["gap_report"].dict(),
                state["job_description"],
                state["company_name"]
            )
            return {
                "question_set": question_set,
                "current_difficulty": "easy",
                "interview_history": []
            }
        except Exception as e:
            return {"errors": [f"Interview agent error: {str(e)}"]}
    
    def run(self, initial_state: dict) -> AgentState:
        """
        Run the complete agent workflow.
        
        Args:
            initial_state: Initial state with resume and JD
            
        Returns:
            Final state with all agent outputs
        """
        # Initialize state with defaults
        full_state = {
            "interview_history": [],
            "current_difficulty": "easy",
            "errors": [],
            **initial_state
        }
        
        # Run the graph
        final_state = self.graph.invoke(full_state)
        
        return final_state
