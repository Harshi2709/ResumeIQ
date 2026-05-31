# ResumeIQ API Reference

Complete API documentation for all ResumeIQ components.

## Table of Contents

1. [Agents](#agents)
2. [RAG Components](#rag-components)
3. [Output Generators](#output-generators)
4. [Utilities](#utilities)
5. [Pydantic Models](#pydantic-models)

---

## Agents

### ResumeAgent

**Location:** `src/agents/resume_agent.py`

**Purpose:** Tailor resumes to match job descriptions

#### Constructor

```python
ResumeAgent(api_key: str)
```

**Parameters:**
- `api_key` (str): Google Gemini API key

#### Methods

##### `tailor_resume()`

```python
def tailor_resume(
    resume_chunks: list[str],
    job_description: str
) -> TailoredResume
```

**Parameters:**
- `resume_chunks` (list[str]): List of resume text chunks
- `job_description` (str): Target job description

**Returns:**
- `TailoredResume`: Pydantic model with tailored content and scores

**Example:**
```python
agent = ResumeAgent(api_key="your_key")
result = agent.tailor_resume(
    resume_chunks=["Experience: ...", "Skills: ..."],
    job_description="We are looking for..."
)
print(result.overall_match_improvement)
```

---

### GapAgent

**Location:** `src/agents/gap_agent.py`

**Purpose:** Analyze skill gaps between candidate and job requirements

#### Constructor

```python
GapAgent(api_key: str)
```

#### Methods

##### `analyze_gaps()`

```python
def analyze_gaps(
    resume_chunks: list[str],
    job_description: str
) -> SkillGapReport
```

**Parameters:**
- `resume_chunks` (list[str]): Resume text chunks
- `job_description` (str): Job description

**Returns:**
- `SkillGapReport`: Detailed gap analysis

**Example:**
```python
agent = GapAgent(api_key="your_key")
report = agent.analyze_gaps(chunks, jd)
print(f"Match score: {report.overall_match_score}")
print(f"Top priorities: {report.top_3_priorities}")
```

---

### ATSAgent

**Location:** `src/agents/ats_agent.py`

**Purpose:** Evaluate ATS compatibility

#### Constructor

```python
ATSAgent(api_key: str)
```

#### Methods

##### `analyze_ats()`

```python
def analyze_ats(
    resume_text: str,
    job_description: str
) -> ATSReport
```

**Parameters:**
- `resume_text` (str): Full resume text
- `job_description` (str): Job description

**Returns:**
- `ATSReport`: ATS compatibility analysis

**Example:**
```python
agent = ATSAgent(api_key="your_key")
report = agent.analyze_ats(resume, jd)
print(f"ATS Score: {report.overall_ats_score}/100")
print(f"Missing keywords: {report.missing_keywords}")
```

---

### CoverLetterAgent

**Location:** `src/agents/cover_letter_agent.py`

**Purpose:** Generate cover letters in multiple tones

#### Constructor

```python
CoverLetterAgent(api_key: str)
```

#### Methods

##### `generate_cover_letters()`

```python
def generate_cover_letters(
    tailored_resume: dict,
    job_description: str,
    company: str,
    role: str
) -> CoverLetterSet
```

**Parameters:**
- `tailored_resume` (dict): Tailored resume data
- `job_description` (str): Job description
- `company` (str): Company name
- `role` (str): Job role

**Returns:**
- `CoverLetterSet`: Three cover letter variants

**Example:**
```python
agent = CoverLetterAgent(api_key="your_key")
letters = agent.generate_cover_letters(
    tailored_resume=resume_dict,
    job_description=jd,
    company="Google",
    role="Software Engineer"
)
for variant in letters.variants:
    print(f"{variant.tone}: {variant.word_count} words")
```

---

### InterviewAgent

**Location:** `src/agents/interview_agent.py`

**Purpose:** Prepare candidates for interviews

#### Constructor

```python
InterviewAgent(api_key: str, tavily_api_key: str)
```

**Parameters:**
- `api_key` (str): Google Gemini API key
- `tavily_api_key` (str): Tavily API key

#### Methods

##### `generate_questions()`

```python
def generate_questions(
    gap_report: dict,
    job_description: str,
    company: str
) -> QuestionSet
```

**Parameters:**
- `gap_report` (dict): Skill gap analysis
- `job_description` (str): Job description
- `company` (str): Company name

**Returns:**
- `QuestionSet`: Interview questions with metadata

##### `score_answer()`

```python
def score_answer(
    question: str,
    ideal_answer_hint: str,
    candidate_answer: str,
    current_difficulty: str
) -> AnswerFeedback
```

**Parameters:**
- `question` (str): Interview question
- `ideal_answer_hint` (str): Hints for ideal answer
- `candidate_answer` (str): Candidate's answer
- `current_difficulty` (str): Current difficulty level

**Returns:**
- `AnswerFeedback`: Score and feedback

##### `explain_concept()`

```python
def explain_concept(
    skill: str,
    gap_context: str
) -> str
```

**Parameters:**
- `skill` (str): Skill to explain
- `gap_context` (str): Context from gap report

**Returns:**
- `str`: Detailed explanation

**Example:**
```python
agent = InterviewAgent(gemini_key, tavily_key)

# Generate questions
questions = agent.generate_questions(gap_report, jd, "Google")

# Score answer
feedback = agent.score_answer(
    question="Explain REST APIs",
    ideal_answer_hint="Should mention HTTP methods, stateless...",
    candidate_answer="REST APIs use HTTP...",
    current_difficulty="medium"
)
print(f"Score: {feedback.score}/10")

# Explain concept
explanation = agent.explain_concept("Kubernetes", "Missing skill")
print(explanation)
```

---

### AgentOrchestrator

**Location:** `src/agents/orchestrator.py`

**Purpose:** Coordinate all agents using LangGraph

#### Constructor

```python
AgentOrchestrator(gemini_api_key: str, tavily_api_key: str)
```

#### Methods

##### `run()`

```python
def run(initial_state: dict) -> AgentState
```

**Parameters:**
- `initial_state` (dict): Initial state with resume and JD

**Returns:**
- `AgentState`: Final state with all agent outputs

**Example:**
```python
orchestrator = AgentOrchestrator(gemini_key, tavily_key)

initial_state = {
    "resume_text": "...",
    "job_description": "...",
    "company_name": "Google",
    "resume_chunks": [...],
    "version_id": "google_swe_20240101"
}

final_state = orchestrator.run(initial_state)

print(final_state['tailored_resume'])
print(final_state['gap_report'])
print(final_state['ats_report'])
```

---

## RAG Components

### ResumeIngestion

**Location:** `src/rag/ingestion.py`

**Purpose:** Parse PDFs and store in ChromaDB

#### Constructor

```python
ResumeIngestion(api_key: str)
```

#### Methods

##### `parse_pdf()`

```python
def parse_pdf(pdf_bytes: bytes) -> str
```

**Parameters:**
- `pdf_bytes` (bytes): PDF file bytes

**Returns:**
- `str`: Extracted text

##### `ingest_resume()`

```python
def ingest_resume(
    resume_text: str,
    company: str,
    role: str,
    version_id: Optional[str] = None
) -> tuple[list[str], str]
```

**Parameters:**
- `resume_text` (str): Full resume text
- `company` (str): Company name
- `role` (str): Job role
- `version_id` (Optional[str]): Version ID (auto-generated if None)

**Returns:**
- `tuple[list[str], str]`: (chunks, version_id)

**Example:**
```python
ingestion = ResumeIngestion(api_key="your_key")

# Parse PDF
with open("resume.pdf", "rb") as f:
    text = ingestion.parse_pdf(f.read())

# Ingest
chunks, version_id = ingestion.ingest_resume(
    resume_text=text,
    company="Google",
    role="Software Engineer"
)
```

---

### ResumeRetriever

**Location:** `src/rag/retriever.py`

**Purpose:** Retrieve relevant resume chunks

#### Constructor

```python
ResumeRetriever(api_key: str)
```

#### Methods

##### `retrieve()`

```python
def retrieve(
    query: str,
    version_id: Optional[str] = None,
    n_results: int = 5
) -> list[str]
```

**Parameters:**
- `query` (str): Search query
- `version_id` (Optional[str]): Filter by version
- `n_results` (int): Number of results

**Returns:**
- `list[str]`: Relevant chunks

##### `get_all_chunks()`

```python
def get_all_chunks(version_id: str) -> list[str]
```

**Parameters:**
- `version_id` (str): Version ID

**Returns:**
- `list[str]`: All chunks for version

**Example:**
```python
retriever = ResumeRetriever(api_key="your_key")

# Semantic search
chunks = retriever.retrieve(
    query="Python experience",
    version_id="google_swe_20240101",
    n_results=3
)

# Get all chunks
all_chunks = retriever.get_all_chunks("google_swe_20240101")
```

---

## Output Generators

### DocxGenerator

**Location:** `src/output/docx_generator.py`

**Purpose:** Generate DOCX documents

#### Static Methods

##### `generate_resume()`

```python
@staticmethod
def generate_resume(
    tailored_resume: dict,
    candidate_name: str = "Your Name"
) -> BytesIO
```

**Parameters:**
- `tailored_resume` (dict): Tailored resume data
- `candidate_name` (str): Candidate's name

**Returns:**
- `BytesIO`: DOCX file buffer

##### `generate_cover_letter()`

```python
@staticmethod
def generate_cover_letter(
    variant: dict,
    candidate_name: str = "Your Name"
) -> BytesIO
```

**Parameters:**
- `variant` (dict): Cover letter variant
- `candidate_name` (str): Candidate's name

**Returns:**
- `BytesIO`: DOCX file buffer

**Example:**
```python
# Generate resume
docx_buffer = DocxGenerator.generate_resume(
    tailored_resume=resume_dict,
    candidate_name="John Doe"
)

# Save to file
with open("resume.docx", "wb") as f:
    f.write(docx_buffer.getvalue())

# Or use in Streamlit
st.download_button(
    "Download DOCX",
    data=docx_buffer,
    file_name="resume.docx",
    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
)
```

---

### PdfGenerator

**Location:** `src/output/pdf_generator.py`

**Purpose:** Generate PDF documents

#### Static Methods

##### `generate_resume()`

```python
@staticmethod
def generate_resume(
    tailored_resume: dict,
    candidate_name: str = "Your Name"
) -> BytesIO
```

##### `generate_cover_letter()`

```python
@staticmethod
def generate_cover_letter(
    variant: dict,
    candidate_name: str = "Your Name"
) -> BytesIO
```

**Usage:** Same as DocxGenerator but returns PDF

---

## Utilities

### Version History

**Location:** `src/version_history.py`

#### Constructor

```python
VersionHistory()
```

#### Methods

##### `save_version()`

```python
def save_version(
    version_id: str,
    company: str,
    role: str,
    ats_score: int,
    match_score: int,
    tailored_resume: dict,
    gap_report: dict,
    ats_report: dict,
    cover_letters: dict
) -> None
```

##### `list_versions()`

```python
def list_versions() -> list[dict]
```

**Returns:**
- `list[dict]`: List of version metadata

##### `load_version()`

```python
def load_version(version_id: str) -> Optional[dict]
```

**Returns:**
- `Optional[dict]`: Version data or None

##### `delete_version()`

```python
def delete_version(version_id: str) -> bool
```

**Example:**
```python
vh = VersionHistory()

# Save
vh.save_version(
    version_id="google_swe_20240101",
    company="Google",
    role="Software Engineer",
    ats_score=85,
    match_score=78,
    tailored_resume=resume_dict,
    gap_report=gap_dict,
    ats_report=ats_dict,
    cover_letters=letters_dict
)

# List
versions = vh.list_versions()
for v in versions:
    print(f"{v['company']} - {v['role']}: ATS {v['ats_score']}")

# Load
data = vh.load_version("google_swe_20240101")
```

---

### Utility Functions

**Location:** `src/utils.py`

#### `clean_text()`

```python
def clean_text(text: str) -> str
```

**Purpose:** Clean and normalize text

#### `parse_jd_from_url()`

```python
def parse_jd_from_url(url: str) -> Optional[str]
```

**Purpose:** Extract job description from URL

#### `extract_keywords()`

```python
def extract_keywords(text: str) -> list[str]
```

**Purpose:** Extract keywords from text

#### `chunk_text()`

```python
def chunk_text(
    text: str,
    chunk_size: int = 1000,
    overlap: int = 200
) -> list[str]
```

**Purpose:** Split text into overlapping chunks

#### `format_score_color()`

```python
def format_score_color(score: int) -> str
```

**Purpose:** Return color based on score

**Returns:** "green", "orange", or "red"

#### `validate_pdf()`

```python
def validate_pdf(file_bytes: bytes) -> bool
```

**Purpose:** Validate PDF file

---

## Pydantic Models

### TailoredResume

```python
class TailoredResume(BaseModel):
    summary: str
    skills: list[str]
    experience: list[str]
    projects: list[str]
    education: str
    section_scores: list[SectionScore]
    overall_match_improvement: int
```

### SectionScore

```python
class SectionScore(BaseModel):
    section: str
    before_score: int  # 0-100
    after_score: int   # 0-100
    changes_made: list[str]
```

### SkillGapReport

```python
class SkillGapReport(BaseModel):
    matched_skills: list[SkillItem]
    partial_matches: list[SkillItem]
    missing_skills: list[SkillItem]
    overall_match_score: int  # 0-100
    top_3_priorities: list[str]
    learning_suggestions: dict[str, str]
```

### SkillItem

```python
class SkillItem(BaseModel):
    skill: str
    category: Literal["technical", "soft", "domain", "tool"]
    priority: Literal["required", "preferred"]
    match_status: Literal["matched", "partial", "missing"]
    notes: str
```

### ATSReport

```python
class ATSReport(BaseModel):
    overall_ats_score: int  # 0-100
    keyword_score: int
    structure_score: int
    formatting_score: int
    action_verb_score: int
    missing_keywords: list[str]
    issues: list[ATSIssue]
    ats_optimized_keywords: list[str]
```

### ATSIssue

```python
class ATSIssue(BaseModel):
    issue_type: Literal["keyword", "structure", "formatting", "action_verb"]
    severity: Literal["critical", "warning", "suggestion"]
    description: str
    fix: str
```

### CoverLetterSet

```python
class CoverLetterSet(BaseModel):
    company: str
    role: str
    variants: list[CoverLetterVariant]
```

### CoverLetterVariant

```python
class CoverLetterVariant(BaseModel):
    tone: Literal["formal", "confident", "conversational"]
    subject_line: str
    body: str
    word_count: int
```

### QuestionSet

```python
class QuestionSet(BaseModel):
    questions: list[InterviewQuestion]
    company_insights: str
```

### InterviewQuestion

```python
class InterviewQuestion(BaseModel):
    question: str
    type: Literal["technical", "behavioural", "company", "situational"]
    difficulty: Literal["easy", "medium", "hard"]
    related_skill: str
    why_asked: str
    ideal_answer_hint: str
    follow_up: str
```

### AnswerFeedback

```python
class AnswerFeedback(BaseModel):
    score: int  # 0-10
    what_was_good: str
    what_was_missing: str
    model_answer_summary: str
    next_difficulty: Literal["easy", "medium", "hard"]
```

### AgentState

```python
class AgentState(TypedDict):
    resume_text: str
    job_description: str
    company_name: str
    resume_chunks: list[str]
    gap_report: SkillGapReport
    tailored_resume: TailoredResume
    ats_report: ATSReport
    cover_letter_set: CoverLetterSet
    question_set: QuestionSet
    interview_history: list[dict]
    current_difficulty: str
    version_id: str
    errors: list[str]
```

---

## Error Handling

All agents catch exceptions and return error information in the state:

```python
try:
    result = agent.process(...)
    return {"result": result}
except Exception as e:
    return {"errors": [f"Agent error: {str(e)}"]}
```

Check for errors in final state:

```python
final_state = orchestrator.run(initial_state)
if final_state.get('errors'):
    print("Errors occurred:", final_state['errors'])
```

---

## Environment Variables

Required in `.env`:

```bash
GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Optional:

```bash
DEBUG=true  # Enable debug logging
```

---

## Type Hints

All functions use type hints for better IDE support:

```python
from typing import Optional, Literal, TypedDict
from pydantic import BaseModel, Field
```

---

**Last Updated:** 2024
**Version:** 1.0.0
