# ResumeIQ

**AI-powered job application assistant — tailored resume, ATS scoring, skill gap analysis, cover letter, and mock interview in one app.**

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Streamlit](https://img.shields.io/badge/streamlit-1.31-red.svg)
![LangGraph](https://img.shields.io/badge/langgraph-0.0.26-green.svg)
![Gemini](https://img.shields.io/badge/gemini-1.5%20flash-orange.svg)

## Overview

ResumeIQ is a comprehensive job application assistant that uses multiple AI agents to help candidates optimize their job applications. Upload your resume and paste a job description, and ResumeIQ will:

- 🎯 **Tailor your resume** to match the job description with confidence scores
- 📊 **Analyze skill gaps** and provide learning recommendations
- ✅ **Check ATS compatibility** and suggest optimizations
- 📝 **Generate cover letters** in three different tones
- 🎤 **Prepare for interviews** with mock interviews and gap-focused tutoring

## Architecture

ResumeIQ uses a multi-agent architecture powered by LangGraph:

```
┌─────────────────────────────────────────────────────────────┐
│                     Streamlit UI Layer                       │
│  (File Upload, JD Input, 5 Tabs, Version History)           │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                  LangGraph Orchestrator                      │
│              (Supervisor + Shared AgentState)                │
└─────────────────────────────────────────────────────────────┘
                              ↓
        ┌─────────────────────┴─────────────────────┐
        ↓                     ↓                      ↓
┌──────────────┐    ┌──────────────┐      ┌──────────────┐
│ Resume Agent │    │  Gap Agent   │      │  ATS Agent   │
│ (Parallel)   │    │ (Parallel)   │      │ (Parallel)   │
└──────────────┘    └──────────────┘      └──────────────┘
        ↓                     ↓
┌──────────────┐    ┌──────────────┐
│Cover Letter  │    │  Interview   │
│   Agent      │    │    Agent     │
│(After Resume)│    │ (After Gap)  │
└──────────────┘    └──────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    ChromaDB Vector Store                     │
│         (Resume Chunks + Version History Metadata)           │
└─────────────────────────────────────────────────────────────┘
```

**Agent Flow:**
1. **Ingestion**: Resume PDF → PyMuPDF → Chunks → ChromaDB (with embeddings)
2. **Parallel Execution**: Resume Agent, Gap Agent, ATS Agent run simultaneously
3. **Sequential Execution**: Cover Letter Agent (needs tailored resume), Interview Agent (needs gap report)
4. **Output Generation**: python-docx and reportlab for downloadable documents

## Features

### 1. Tailored Resume
- Rewrites each resume section to align with job description
- Provides before/after confidence scores per section
- Download as .docx or .pdf

### 2. Skill Gap Analysis
- Matches candidate skills against job requirements
- Categorizes as matched/partial/missing
- Prioritizes top 3 gaps with learning resources

### 3. ATS Compatibility Score
- Keyword matching and density analysis
- Structure and formatting checks
- Action verb usage scoring
- Specific fix recommendations

### 4. Cover Letter Generator
- Three tone variants: formal, confident, conversational
- References specific achievements and JD requirements
- Download each variant separately

### 5. Interview Preparation
- **Mock Interview**: Adaptive difficulty based on performance
- **Gap Chatbot**: Interactive tutoring for skill gaps
- Company-specific questions via Tavily web search
- STAR format behavioral questions

### 6. Version History
- Save multiple tailored resumes per job description
- Track ATS scores and match scores over time
- Reload any previous version

## Tech Stack

- **Language**: Python 3.11+
- **UI**: Streamlit (multi-tab layout)
- **Agent Orchestration**: LangGraph
- **LLM**: Google Gemini 1.5 Flash
- **Embeddings**: GoogleGenerativeAIEmbeddings
- **Vector Store**: ChromaDB (local persistent)
- **Document Parsing**: PyMuPDF
- **Document Output**: python-docx, reportlab
- **Web Search**: Tavily API
- **Structured Output**: Pydantic v2

## Setup Instructions

### Prerequisites
- Python 3.11 or higher
- Google Gemini API key ([Get it here](https://makersuite.google.com/app/apikey))
- Tavily API key ([Get it here](https://tavily.com/))

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/resume-iq.git
   cd resume-iq
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env and add your API keys
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

6. **Open in browser**
   - The app will automatically open at `http://localhost:8501`

## Usage

1. **Upload Resume**: Click "Browse files" and upload your resume PDF
2. **Enter Job Description**: Paste the job description text or enter a LinkedIn/Indeed URL
3. **Add Company Name**: Enter the company name for personalized outputs
4. **Click "Analyze"**: Wait for agents to process (30-60 seconds)
5. **Explore Results**: Navigate through the 5 tabs to view all outputs
6. **Download**: Save tailored resume and cover letters
7. **Practice**: Use the Interview Prep tab for mock interviews

## Project Structure

```
resume-iq/
├── app.py                        # Streamlit entry point
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── src/
│   ├── agents/
│   │   ├── orchestrator.py       # LangGraph graph & supervisor
│   │   ├── resume_agent.py       # Resume tailoring
│   │   ├── gap_agent.py          # Skill gap analysis
│   │   ├── cover_letter_agent.py # Cover letter generation
│   │   ├── ats_agent.py          # ATS compatibility
│   │   └── interview_agent.py    # Interview preparation
│   ├── rag/
│   │   ├── ingestion.py          # PDF parsing & ChromaDB
│   │   └── retriever.py          # Semantic retrieval
│   ├── output/
│   │   ├── docx_generator.py     # DOCX generation
│   │   └── pdf_generator.py      # PDF generation
│   ├── version_history.py        # Version management
│   └── utils.py                  # Helper functions
└── data/
    └── sample_resume.pdf
```

## Screenshots

_[Screenshots will be added here]_

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

MIT License - feel free to use this project for personal or commercial purposes.

## Acknowledgments

- Built with [LangGraph](https://github.com/langchain-ai/langgraph)
- Powered by [Google Gemini](https://deepmind.google/technologies/gemini/)
- Search powered by [Tavily](https://tavily.com/)

## Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

**Made with ❤️ for job seekers everywhere**
