"""ResumeIQ - AI-powered Job Application Assistant

Main Streamlit application with multi-tab interface.
"""

import streamlit as st
import os
from dotenv import load_dotenv
from datetime import datetime

# Load environment variables
load_dotenv()

# Import components
from src.rag.ingestion import ResumeIngestion
from src.rag.retriever import ResumeRetriever
from src.agents.orchestrator import AgentOrchestrator
from src.agents.interview_agent import InterviewAgent
from src.version_history import VersionHistory
from src.output.docx_generator import DocxGenerator
from src.output.pdf_generator import PdfGenerator
from src.utils import parse_jd_from_url, validate_pdf, format_score_color

# Page config
st.set_page_config(
    page_title="ResumeIQ - Job Application Assistant",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1rem;
    }
    .score-card {
        padding: 1rem;
        border-radius: 0.5rem;
        background-color: #f0f2f6;
        margin: 0.5rem 0;
    }
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'analysis_complete' not in st.session_state:
    st.session_state.analysis_complete = False
if 'agent_state' not in st.session_state:
    st.session_state.agent_state = None
if 'interview_history' not in st.session_state:
    st.session_state.interview_history = []
if 'current_question_idx' not in st.session_state:
    st.session_state.current_question_idx = 0
if 'current_difficulty' not in st.session_state:
    st.session_state.current_difficulty = "easy"

# Initialize managers
@st.cache_resource
def get_managers():
    """Initialize and cache managers."""
    gemini_key = os.getenv("GEMINI_API_KEY")
    tavily_key = os.getenv("TAVILY_API_KEY")
    
    if not gemini_key or not tavily_key:
        st.error("⚠️ API keys not found. Please set GEMINI_API_KEY and TAVILY_API_KEY in .env file")
        st.stop()
    
    ingestion = ResumeIngestion(gemini_key)
    retriever = ResumeRetriever(gemini_key)
    orchestrator = AgentOrchestrator(gemini_key, tavily_key)
    interview_agent = InterviewAgent(gemini_key, tavily_key)
    version_history = VersionHistory()
    
    return ingestion, retriever, orchestrator, interview_agent, version_history

ingestion, retriever, orchestrator, interview_agent, version_history = get_managers()

# Header
st.markdown('<div class="main-header">🎯 ResumeIQ</div>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #666;">AI-powered Job Application Assistant</p>', unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.header("📄 Input")
    
    # Resume upload
    uploaded_file = st.file_uploader(
        "Upload Resume (PDF)",
        type=['pdf'],
        help="Upload your resume in PDF format"
    )
    
    # Job description input
    jd_input_method = st.radio("Job Description Input", ["Paste Text", "URL"])
    
    if jd_input_method == "Paste Text":
        job_description = st.text_area(
            "Job Description",
            height=200,
            placeholder="Paste the job description here..."
        )
    else:
        jd_url = st.text_input("Job Posting URL", placeholder="https://...")
        job_description = None
        if jd_url:
            with st.spinner("Parsing URL..."):
                job_description = parse_jd_from_url(jd_url)
                if job_description:
                    st.success("✅ URL parsed successfully")
                    with st.expander("View extracted text"):
                        st.text(job_description[:500] + "...")
                else:
                    st.error("❌ Failed to parse URL")
    
    # Company name
    company_name = st.text_input("Company Name", placeholder="e.g., Google")
    
    # Analyze button
    analyze_button = st.button("🚀 Analyze", type="primary", use_container_width=True)
    
    st.divider()
    
    # Version history
    st.header("📚 Version History")
    versions = version_history.list_versions()
    
    if versions:
        for version in versions:
            with st.expander(f"{version['company']} - {version['role'][:30]}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("ATS Score", f"{version['ats_score']}/100")
                with col2:
                    st.metric("Match Score", f"{version['match_score']}/100")
                
                st.caption(f"Created: {version['created_at'][:10]}")
                
                if st.button("Load", key=f"load_{version['version_id']}"):
                    loaded = version_history.load_version(version['version_id'])
                    if loaded:
                        st.session_state.agent_state = loaded
                        st.session_state.analysis_complete = True
                        st.rerun()
    else:
        st.info("No saved versions yet")

# Main analysis logic
if analyze_button:
    if not uploaded_file:
        st.error("⚠️ Please upload a resume")
    elif not job_description:
        st.error("⚠️ Please provide a job description")
    elif not company_name:
        st.error("⚠️ Please provide a company name")
    else:
        # Validate PDF
        pdf_bytes = uploaded_file.read()
        if not validate_pdf(pdf_bytes):
            st.error("⚠️ Invalid PDF file")
        else:
            with st.spinner("🔄 Analyzing your application... This may take 30-60 seconds"):
                try:
                    # Parse resume
                    progress_bar = st.progress(0)
                    st.write("📖 Parsing resume...")
                    resume_text = ingestion.parse_pdf(pdf_bytes)
                    progress_bar.progress(20)
                    
                    # Ingest into ChromaDB
                    st.write("💾 Storing resume chunks...")
                    chunks, version_id = ingestion.ingest_resume(
                        resume_text,
                        company_name,
                        "Software Engineer",  # Extract from JD in production
                    )
                    progress_bar.progress(40)
                    
                    # Run agents
                    st.write("🤖 Running AI agents...")
                    initial_state = {
                        "resume_text": resume_text,
                        "job_description": job_description,
                        "company_name": company_name,
                        "resume_chunks": chunks,
                        "version_id": version_id
                    }
                    
                    final_state = orchestrator.run(initial_state)
                    progress_bar.progress(90)
                    
                    # Save version
                    if final_state.get('tailored_resume') and final_state.get('ats_report'):
                        version_history.save_version(
                            version_id=version_id,
                            company=company_name,
                            role="Software Engineer",
                            ats_score=final_state['ats_report'].overall_ats_score,
                            match_score=final_state['gap_report'].overall_match_score if final_state.get('gap_report') else 0,
                            tailored_resume=final_state['tailored_resume'].dict() if hasattr(final_state['tailored_resume'], 'dict') else final_state['tailored_resume'],
                            gap_report=final_state['gap_report'].dict() if hasattr(final_state['gap_report'], 'dict') else final_state['gap_report'],
                            ats_report=final_state['ats_report'].dict() if hasattr(final_state['ats_report'], 'dict') else final_state['ats_report'],
                            cover_letters=final_state['cover_letter_set'].dict() if final_state.get('cover_letter_set') and hasattr(final_state['cover_letter_set'], 'dict') else {}
                        )
                    
                    progress_bar.progress(100)
                    
                    # Store in session state
                    st.session_state.agent_state = final_state
                    st.session_state.analysis_complete = True
                    
                    st.success("✅ Analysis complete!")
                    st.rerun()
                    
                except Exception as e:
                    st.error(f"❌ Error during analysis: {str(e)}")
                    st.exception(e)

# Display results
if st.session_state.analysis_complete and st.session_state.agent_state:
    state = st.session_state.agent_state
    
    # Create tabs
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 Tailored Resume",
        "📊 Skill Gap",
        "✅ ATS Score",
        "💌 Cover Letter",
        "🎤 Interview Prep"
    ])
    
    # Tab 1: Tailored Resume
    with tab1:
        st.header("Tailored Resume")
        
        tailored = state.get('tailored_resume')
        if tailored:
            # Convert to dict if Pydantic model
            if hasattr(tailored, 'dict'):
                tailored = tailored.dict()
            
            # Section scores
            st.subheader("Section Confidence Scores")
            
            if tailored.get('section_scores'):
                for score in tailored['section_scores']:
                    col1, col2, col3 = st.columns([2, 1, 1])
                    with col1:
                        st.write(f"**{score['section']}**")
                    with col2:
                        st.metric("Before", f"{score['before_score']}/100")
                    with col3:
                        st.metric("After", f"{score['after_score']}/100", 
                                 delta=f"+{score['after_score'] - score['before_score']}")
                    
                    if score.get('changes_made'):
                        with st.expander("View changes"):
                            for change in score['changes_made']:
                                st.write(f"• {change}")
            
            st.divider()
            
            # Overall improvement
            if tailored.get('overall_match_improvement'):
                st.metric(
                    "Overall Match Improvement",
                    f"{tailored['overall_match_improvement']}%",
                    delta=f"+{tailored['overall_match_improvement']}%"
                )
            
            st.divider()
            
            # Resume preview
            st.subheader("Resume Preview")
            
            with st.expander("📄 View Full Resume", expanded=True):
                st.markdown(f"**Summary:**\n{tailored.get('summary', '')}")
                st.markdown(f"**Skills:**\n{', '.join(tailored.get('skills', []))}")
                st.markdown("**Experience:**")
                for exp in tailored.get('experience', []):
                    st.write(f"• {exp}")
                if tailored.get('projects'):
                    st.markdown("**Projects:**")
                    for proj in tailored['projects']:
                        st.write(f"• {proj}")
                st.markdown(f"**Education:**\n{tailored.get('education', '')}")
            
            # Download buttons
            st.subheader("Download")
            col1, col2 = st.columns(2)
            
            with col1:
                docx_buffer = DocxGenerator.generate_resume(tailored)
                st.download_button(
                    label="📥 Download DOCX",
                    data=docx_buffer,
                    file_name=f"resume_{company_name}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
                )
            
            with col2:
                pdf_buffer = PdfGenerator.generate_resume(tailored)
                st.download_button(
                    label="📥 Download PDF",
                    data=pdf_buffer,
                    file_name=f"resume_{company_name}.pdf",
                    mime="application/pdf"
                )
        else:
            st.warning("Resume tailoring in progress...")
    
    # Tab 2: Skill Gap
    with tab2:
        st.header("Skill Gap Analysis")
        
        gap_report = state.get('gap_report')
        if gap_report:
            if hasattr(gap_report, 'dict'):
                gap_report = gap_report.dict()
            
            # Overall score
            score = gap_report.get('overall_match_score', 0)
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.metric(
                    "Overall Match Score",
                    f"{score}/100",
                    delta=None,
                    help="Based on matched skills vs. job requirements"
                )
                
                # Progress bar
                st.progress(score / 100)
            
            st.divider()
            
            # Three columns for skill categories
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.subheader("✅ Matched Skills")
                matched = gap_report.get('matched_skills', [])
                if matched:
                    for skill in matched:
                        with st.expander(f"✓ {skill['skill']}"):
                            st.write(f"**Category:** {skill['category']}")
                            st.write(f"**Priority:** {skill['priority']}")
                            st.write(f"**Notes:** {skill['notes']}")
                else:
                    st.info("No fully matched skills")
            
            with col2:
                st.subheader("⚠️ Partial Matches")
                partial = gap_report.get('partial_matches', [])
                if partial:
                    for skill in partial:
                        with st.expander(f"~ {skill['skill']}"):
                            st.write(f"**Category:** {skill['category']}")
                            st.write(f"**Priority:** {skill['priority']}")
                            st.write(f"**Notes:** {skill['notes']}")
                else:
                    st.info("No partial matches")
            
            with col3:
                st.subheader("❌ Missing Skills")
                missing = gap_report.get('missing_skills', [])
                if missing:
                    for skill in missing:
                        with st.expander(f"✗ {skill['skill']}"):
                            st.write(f"**Category:** {skill['category']}")
                            st.write(f"**Priority:** {skill['priority']}")
                            st.write(f"**Notes:** {skill['notes']}")
                else:
                    st.success("No missing skills!")
            
            st.divider()
            
            # Top priorities
            st.subheader("🎯 Top 3 Priorities")
            priorities = gap_report.get('top_3_priorities', [])
            for i, priority in enumerate(priorities, 1):
                st.write(f"**{i}.** {priority}")
            
            # Learning suggestions
            st.subheader("📚 Learning Suggestions")
            suggestions = gap_report.get('learning_suggestions', {})
            for skill, suggestion in suggestions.items():
                with st.expander(f"Learn: {skill}"):
                    st.write(suggestion)
        else:
            st.warning("Skill gap analysis in progress...")
    
    # Tab 3: ATS Score
    with tab3:
        st.header("ATS Compatibility Score")
        
        ats_report = state.get('ats_report')
        if ats_report:
            if hasattr(ats_report, 'dict'):
                ats_report = ats_report.dict()
            
            # Overall score
            overall = ats_report.get('overall_ats_score', 0)
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                st.metric(
                    "Overall ATS Score",
                    f"{overall}/100",
                    help="How well your resume will pass ATS systems"
                )
                st.progress(overall / 100)
                
                # Color-coded message
                if overall >= 80:
                    st.success("✅ Excellent ATS compatibility!")
                elif overall >= 60:
                    st.warning("⚠️ Good, but room for improvement")
                else:
                    st.error("❌ Needs significant optimization")
            
            st.divider()
            
            # Sub-scores
            st.subheader("Detailed Scores")
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                kw_score = ats_report.get('keyword_score', 0)
                st.metric("Keywords", f"{kw_score}/100")
                st.progress(kw_score / 100)
            
            with col2:
                struct_score = ats_report.get('structure_score', 0)
                st.metric("Structure", f"{struct_score}/100")
                st.progress(struct_score / 100)
            
            with col3:
                format_score = ats_report.get('formatting_score', 0)
                st.metric("Formatting", f"{format_score}/100")
                st.progress(format_score / 100)
            
            with col4:
                verb_score = ats_report.get('action_verb_score', 0)
                st.metric("Action Verbs", f"{verb_score}/100")
                st.progress(verb_score / 100)
            
            st.divider()
            
            # Missing keywords
            st.subheader("🔑 Missing Keywords")
            missing_kw = ats_report.get('missing_keywords', [])
            if missing_kw:
                # Display as chips
                keywords_html = " ".join([f'<span style="background-color: #ff6b6b; color: white; padding: 0.25rem 0.5rem; border-radius: 0.25rem; margin: 0.25rem; display: inline-block;">{kw}</span>' for kw in missing_kw[:15]])
                st.markdown(keywords_html, unsafe_allow_html=True)
            else:
                st.success("All important keywords present!")
            
            st.divider()
            
            # Issues
            st.subheader("⚠️ Issues & Fixes")
            issues = ats_report.get('issues', [])
            if issues:
                for issue in issues:
                    severity = issue['severity']
                    icon = "🔴" if severity == "critical" else "🟡" if severity == "warning" else "🔵"
                    
                    with st.expander(f"{icon} {issue['issue_type'].title()}: {issue['description']}"):
                        st.write(f"**Severity:** {severity}")
                        st.write(f"**Fix:** {issue['fix']}")
            else:
                st.success("No issues found!")
            
            # Optimized keywords
            st.subheader("✨ ATS-Optimized Keywords to Add")
            optimized = ats_report.get('ats_optimized_keywords', [])
            if optimized:
                for kw in optimized[:10]:
                    st.write(f"• {kw}")
        else:
            st.warning("ATS analysis in progress...")
    
    # Tab 4: Cover Letter
    with tab4:
        st.header("Cover Letter Generator")
        
        cover_letters = state.get('cover_letter_set')
        if cover_letters:
            if hasattr(cover_letters, 'dict'):
                cover_letters = cover_letters.dict()
            
            variants = cover_letters.get('variants', [])
            
            if variants:
                # Create sub-tabs for each tone
                tone_tabs = st.tabs([v['tone'].title() for v in variants])
                
                for i, (tone_tab, variant) in enumerate(zip(tone_tabs, variants)):
                    with tone_tab:
                        st.subheader(f"{variant['tone'].title()} Tone")
                        
                        # Subject line
                        st.text_input("Subject Line", value=variant['subject_line'], disabled=True, key=f"subject_{i}")
                        
                        # Body
                        st.text_area(
                            "Cover Letter",
                            value=variant['body'],
                            height=400,
                            disabled=True,
                            key=f"body_{i}"
                        )
                        
                        # Word count
                        st.caption(f"Word count: {variant['word_count']}")
                        
                        # Download buttons
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            docx_buffer = DocxGenerator.generate_cover_letter(variant)
                            st.download_button(
                                label="📥 Download DOCX",
                                data=docx_buffer,
                                file_name=f"cover_letter_{variant['tone']}_{company_name}.docx",
                                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                                key=f"docx_{i}"
                            )
                        
                        with col2:
                            pdf_buffer = PdfGenerator.generate_cover_letter(variant)
                            st.download_button(
                                label="📥 Download PDF",
                                data=pdf_buffer,
                                file_name=f"cover_letter_{variant['tone']}_{company_name}.pdf",
                                mime="application/pdf",
                                key=f"pdf_{i}"
                            )
        else:
            st.warning("Cover letter generation in progress...")
    
    # Tab 5: Interview Prep
    with tab5:
        st.header("Interview Preparation")
        
        question_set = state.get('question_set')
        gap_report = state.get('gap_report')
        
        if question_set:
            if hasattr(question_set, 'dict'):
                question_set = question_set.dict()
            
            # Sub-tabs
            prep_tab1, prep_tab2 = st.tabs(["🎯 Mock Interview", "💬 Gap Chatbot"])
            
            # Mock Interview
            with prep_tab1:
                st.subheader("Mock Interview Session")
                
                questions = question_set.get('questions', [])
                
                if questions:
                    # Progress
                    progress = st.session_state.current_question_idx / len(questions)
                    st.progress(progress)
                    st.caption(f"Question {st.session_state.current_question_idx + 1} of {len(questions)}")
                    
                    # Current question
                    if st.session_state.current_question_idx < len(questions):
                        current_q = questions[st.session_state.current_question_idx]
                        
                        # Question card
                        st.markdown(f"""
                        <div class="score-card">
                            <h4>{current_q['question']}</h4>
                            <p><strong>Type:</strong> {current_q['type']} | <strong>Difficulty:</strong> {current_q['difficulty']} | <strong>Tests:</strong> {current_q['related_skill']}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Why asked
                        with st.expander("💡 Why this question?"):
                            st.write(current_q['why_asked'])
                        
                        # Answer input
                        user_answer = st.text_area(
                            "Your Answer",
                            height=150,
                            placeholder="Type your answer here...",
                            key=f"answer_{st.session_state.current_question_idx}"
                        )
                        
                        # Submit answer
                        if st.button("Submit Answer", type="primary"):
                            if user_answer.strip():
                                with st.spinner("Evaluating your answer..."):
                                    feedback = interview_agent.score_answer(
                                        current_q['question'],
                                        current_q['ideal_answer_hint'],
                                        user_answer,
                                        st.session_state.current_difficulty
                                    )
                                    
                                    if hasattr(feedback, 'dict'):
                                        feedback = feedback.dict()
                                    
                                    # Display feedback
                                    st.subheader("Feedback")
                                    
                                    col1, col2 = st.columns([1, 3])
                                    with col1:
                                        score = feedback['score']
                                        st.metric("Score", f"{score}/10")
                                    
                                    with col2:
                                        st.success(f"**What was good:** {feedback['what_was_good']}")
                                        if feedback['what_was_missing']:
                                            st.warning(f"**What was missing:** {feedback['what_was_missing']}")
                                    
                                    with st.expander("📖 Model Answer"):
                                        st.write(feedback['model_answer_summary'])
                                    
                                    # Update difficulty
                                    st.session_state.current_difficulty = feedback['next_difficulty']
                                    
                                    # Save to history
                                    st.session_state.interview_history.append({
                                        'question': current_q['question'],
                                        'answer': user_answer,
                                        'score': score,
                                        'feedback': feedback
                                    })
                                    
                                    # Next question button
                                    if st.button("Next Question ➡️"):
                                        st.session_state.current_question_idx += 1
                                        st.rerun()
                            else:
                                st.error("Please provide an answer")
                        
                        # Show hints
                        with st.expander("🔍 Hints for ideal answer"):
                            st.write(current_q['ideal_answer_hint'])
                        
                        with st.expander("❓ Possible follow-up"):
                            st.write(current_q['follow_up'])
                    
                    else:
                        # Interview complete
                        st.success("🎉 Mock interview complete!")
                        
                        if st.session_state.interview_history:
                            avg_score = sum(h['score'] for h in st.session_state.interview_history) / len(st.session_state.interview_history)
                            st.metric("Average Score", f"{avg_score:.1f}/10")
                            
                            # Show history
                            st.subheader("Interview Summary")
                            for i, entry in enumerate(st.session_state.interview_history, 1):
                                with st.expander(f"Q{i}: {entry['question'][:50]}... (Score: {entry['score']}/10)"):
                                    st.write(f"**Your answer:** {entry['answer']}")
                                    st.write(f"**Score:** {entry['score']}/10")
                        
                        if st.button("Start New Interview"):
                            st.session_state.current_question_idx = 0
                            st.session_state.interview_history = []
                            st.rerun()
                
                else:
                    st.info("No questions generated yet")
            
            # Gap Chatbot
            with prep_tab2:
                st.subheader("Skill Gap Tutor")
                st.write("Ask me to explain any skill from your gap report!")
                
                if gap_report:
                    if hasattr(gap_report, 'dict'):
                        gap_report = gap_report.dict()
                    
                    # Show available topics
                    st.write("**Topics I can help with:**")
                    all_skills = []
                    all_skills.extend([s['skill'] for s in gap_report.get('missing_skills', [])])
                    all_skills.extend([s['skill'] for s in gap_report.get('partial_matches', [])])
                    
                    if all_skills:
                        cols = st.columns(3)
                        for i, skill in enumerate(all_skills[:9]):
                            with cols[i % 3]:
                                if st.button(skill, key=f"skill_{i}"):
                                    with st.spinner(f"Explaining {skill}..."):
                                        explanation = interview_agent.explain_concept(
                                            skill,
                                            f"Candidate needs to learn this for interview"
                                        )
                                        st.markdown(f"### {skill}")
                                        st.write(explanation)
                    
                    # Free-form question
                    st.divider()
                    user_question = st.text_input("Or ask a specific question:", placeholder="e.g., Explain Kubernetes in simple terms")
                    
                    if st.button("Ask", type="primary"):
                        if user_question:
                            with st.spinner("Thinking..."):
                                explanation = interview_agent.explain_concept(
                                    user_question,
                                    "General interview preparation question"
                                )
                                st.write(explanation)
                
                else:
                    st.info("Gap report not available yet")
        
        else:
            st.warning("Interview questions generation in progress...")

else:
    # Welcome screen
    st.info("👈 Upload your resume and job description in the sidebar to get started!")
    
    st.markdown("""
    ### How ResumeIQ Works
    
    1. **Upload Resume** - PDF format
    2. **Add Job Description** - Paste text or provide URL
    3. **Enter Company Name** - For personalized outputs
    4. **Click Analyze** - AI agents will process your application
    
    ### What You'll Get
    
    - ✅ **Tailored Resume** - Optimized for the job with confidence scores
    - 📊 **Skill Gap Analysis** - Know what to learn and prioritize
    - 🎯 **ATS Compatibility** - Ensure your resume passes screening
    - 💌 **Cover Letters** - Three tone variants ready to send
    - 🎤 **Interview Prep** - Mock interviews and skill tutoring
    
    ### Features
    
    - 🤖 **5 AI Agents** working in parallel
    - 📚 **Version History** - Save and compare multiple applications
    - 📥 **Download Options** - DOCX and PDF formats
    - 🔄 **Adaptive Learning** - Interview difficulty adjusts to your performance
    """)
