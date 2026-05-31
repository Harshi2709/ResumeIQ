# ResumeIQ Workflow Diagram

Visual representation of the ResumeIQ workflow and data flow.

## User Journey

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER STARTS                              │
│                                                                  │
│  1. Opens browser → http://localhost:8501                       │
│  2. Sees ResumeIQ landing page                                  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      INPUT COLLECTION                            │
│                                                                  │
│  Sidebar:                                                        │
│  ├─ 📄 Upload Resume (PDF)                                      │
│  ├─ 📝 Enter Job Description (Text or URL)                      │
│  └─ 🏢 Enter Company Name                                       │
│                                                                  │
│  User clicks: 🚀 Analyze                                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      VALIDATION PHASE                            │
│                                                                  │
│  ✓ Check resume file is valid PDF                              │
│  ✓ Check job description is not empty                          │
│  ✓ Check company name is provided                              │
│  ✓ Validate API keys are configured                            │
│                                                                  │
│  If validation fails → Show error message                       │
│  If validation passes → Continue                                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    PROCESSING PHASE                              │
│                                                                  │
│  Progress: [████░░░░░░] 20%                                     │
│  Status: 📖 Parsing resume...                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    RESUME INGESTION                              │
│                                                                  │
│  PyMuPDF                                                         │
│  ├─ Extract text from PDF pages                                │
│  ├─ Concatenate all pages                                      │
│  └─ Return full text                                           │
│                                                                  │
│  Text Chunking                                                   │
│  ├─ Split into 1000-char chunks                                │
│  ├─ 200-char overlap between chunks                            │
│  └─ Return list of chunks                                      │
│                                                                  │
│  Embedding Generation                                            │
│  ├─ Google embedding-001 model                                 │
│  ├─ Generate vector for each chunk                             │
│  └─ Return embeddings list                                     │
│                                                                  │
│  ChromaDB Storage                                                │
│  ├─ Store chunks with embeddings                               │
│  ├─ Add metadata (version_id, company, role, timestamp)        │
│  └─ Return version_id                                          │
│                                                                  │
│  Progress: [████████░░] 40%                                     │
│  Status: 💾 Storing resume chunks...                           │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                  AGENT ORCHESTRATION                             │
│                                                                  │
│  LangGraph Supervisor                                            │
│  ├─ Initialize AgentState                                      │
│  ├─ Set resume_text, job_description, company_name             │
│  ├─ Set resume_chunks, version_id                              │
│  └─ Start agent workflow                                       │
│                                                                  │
│  Progress: [████████████] 60%                                   │
│  Status: 🤖 Running AI agents...                               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                    ┌─────────┴─────────┐
                    │                   │
                    ↓                   ↓
┌──────────────────────────┐  ┌──────────────────────────┐
│    PARALLEL PHASE 1      │  │    PARALLEL PHASE 2      │
│                          │  │                          │
│  ┌────────────────────┐ │  │  ┌────────────────────┐ │
│  │  Resume Agent      │ │  │  │  Gap Agent         │ │
│  │                    │ │  │  │                    │ │
│  │  Input:            │ │  │  │  Input:            │ │
│  │  - Resume chunks   │ │  │  │  - Resume chunks   │ │
│  │  - Job description │ │  │  │  - Job description │ │
│  │                    │ │  │  │                    │ │
│  │  Process:          │ │  │  │  Process:          │ │
│  │  - Analyze sections│ │  │  │  - Extract skills  │ │
│  │  - Score before    │ │  │  │  - Match with JD   │ │
│  │  - Rewrite content │ │  │  │  - Classify gaps   │ │
│  │  - Score after     │ │  │  │  - Prioritize      │ │
│  │  - Document changes│ │  │  │  - Suggest learning│ │
│  │                    │ │  │  │                    │ │
│  │  Output:           │ │  │  │  Output:           │ │
│  │  TailoredResume    │ │  │  │  SkillGapReport    │ │
│  └────────────────────┘ │  │  └────────────────────┘ │
└──────────────────────────┘  └──────────────────────────┘
            ↓                             ↓
            ↓                             ↓
┌──────────────────────────┐  ┌──────────────────────────┐
│    PARALLEL PHASE 3      │  │  SEQUENTIAL PHASE 1      │
│                          │  │                          │
│  ┌────────────────────┐ │  │  ┌────────────────────┐ │
│  │  ATS Agent         │ │  │  │  Interview Agent   │ │
│  │                    │ │  │  │                    │ │
│  │  Input:            │ │  │  │  Input:            │ │
│  │  - Resume text     │ │  │  │  - Gap report      │ │
│  │  - Job description │ │  │  │  - Job description │ │
│  │                    │ │  │  │  - Company name    │ │
│  │  Process:          │ │  │  │                    │ │
│  │  - Check keywords  │ │  │  │  Process:          │ │
│  │  - Check structure │ │  │  │  - Research company│ │
│  │  - Check formatting│ │  │  │  - Generate Qs     │ │
│  │  - Check verbs     │ │  │  │  - Weight by gaps  │ │
│  │  - Calculate score │ │  │  │  - Add metadata    │ │
│  │  - List issues     │ │  │  │                    │ │
│  │                    │ │  │  │  Output:           │ │
│  │  Output:           │ │  │  │  QuestionSet       │ │
│  │  ATSReport         │ │  │  └────────────────────┘ │
│  └────────────────────┘ │  └──────────────────────────┘
└──────────────────────────┘
            ↓
┌──────────────────────────┐
│  SEQUENTIAL PHASE 2      │
│                          │
│  ┌────────────────────┐ │
│  │ Cover Letter Agent │ │
│  │                    │ │
│  │  Input:            │ │
│  │  - Tailored resume │ │
│  │  - Job description │ │
│  │  - Company name    │ │
│  │  - Role            │ │
│  │                    │ │
│  │  Process:          │ │
│  │  - Generate formal │ │
│  │  - Generate confident│
│  │  - Generate casual │ │
│  │  - Add subject lines│
│  │                    │ │
│  │  Output:           │ │
│  │  CoverLetterSet    │ │
│  └────────────────────┘ │
└──────────────────────────┘
            ↓
┌─────────────────────────────────────────────────────────────────┐
│                    AGGREGATION PHASE                             │
│                                                                  │
│  Collect all agent outputs:                                      │
│  ├─ TailoredResume                                              │
│  ├─ SkillGapReport                                              │
│  ├─ ATSReport                                                   │
│  ├─ CoverLetterSet                                              │
│  └─ QuestionSet                                                 │
│                                                                  │
│  Progress: [██████████████] 90%                                 │
│  Status: 💾 Saving version...                                  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    VERSION STORAGE                               │
│                                                                  │
│  ChromaDB "resume_versions" collection                           │
│  ├─ Save all agent outputs as JSON                             │
│  ├─ Store metadata (company, role, scores, timestamp)          │
│  └─ Return version_id                                          │
│                                                                  │
│  Progress: [███████████████] 100%                               │
│  Status: ✅ Analysis complete!                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    RESULTS DISPLAY                               │
│                                                                  │
│  5 Tabs Rendered:                                                │
│                                                                  │
│  📝 Tab 1: Tailored Resume                                      │
│     ├─ Section scores (before/after)                           │
│     ├─ Overall improvement                                     │
│     ├─ Resume preview                                          │
│     └─ Download buttons (DOCX, PDF)                            │
│                                                                  │
│  📊 Tab 2: Skill Gap                                            │
│     ├─ Overall match score                                     │
│     ├─ Matched/Partial/Missing columns                         │
│     ├─ Top 3 priorities                                        │
│     └─ Learning suggestions                                    │
│                                                                  │
│  ✅ Tab 3: ATS Score                                            │
│     ├─ Overall ATS score                                       │
│     ├─ Sub-scores (keyword, structure, format, verbs)          │
│     ├─ Missing keywords                                        │
│     └─ Issues with fixes                                       │
│                                                                  │
│  💌 Tab 4: Cover Letter                                         │
│     ├─ 3 tone sub-tabs                                         │
│     ├─ Subject line + body preview                             │
│     └─ Download buttons per variant                            │
│                                                                  │
│  🎤 Tab 5: Interview Prep                                       │
│     ├─ Mock Interview sub-tab                                  │
│     │  ├─ Current question                                     │
│     │  ├─ Answer input                                         │
│     │  ├─ Submit & get feedback                                │
│     │  └─ Progress through questions                           │
│     └─ Gap Chatbot sub-tab                                     │
│        ├─ Skill buttons                                        │
│        ├─ Free-form questions                                  │
│        └─ Detailed explanations                                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    USER INTERACTIONS                             │
│                                                                  │
│  User can:                                                       │
│  ├─ Download tailored resume (DOCX/PDF)                        │
│  ├─ Download cover letters (DOCX/PDF)                          │
│  ├─ Practice mock interview                                    │
│  ├─ Chat with gap tutor                                        │
│  ├─ View version history                                       │
│  ├─ Load previous versions                                     │
│  └─ Start new analysis                                         │
└─────────────────────────────────────────────────────────────────┘
```

## Data Flow Diagram

```
┌──────────────┐
│   User PDF   │
└──────┬───────┘
       │
       ↓
┌──────────────┐     ┌──────────────┐
│   PyMuPDF    │────→│  Text Chunks │
└──────────────┘     └──────┬───────┘
                            │
                            ↓
                     ┌──────────────┐
                     │   Google AI  │
                     │  Embeddings  │
                     └──────┬───────┘
                            │
                            ↓
                     ┌──────────────┐
                     │  ChromaDB    │
                     │   Storage    │
                     └──────┬───────┘
                            │
       ┌────────────────────┼────────────────────┐
       │                    │                    │
       ↓                    ↓                    ↓
┌──────────────┐     ┌──────────────┐    ┌──────────────┐
│Resume Agent  │     │  Gap Agent   │    │  ATS Agent   │
│              │     │              │    │              │
│ Gemini 1.5   │     │ Gemini 1.5   │    │ Gemini 1.5   │
│   Flash      │     │   Flash      │    │   Flash      │
└──────┬───────┘     └──────┬───────┘    └──────┬───────┘
       │                    │                    │
       ↓                    ↓                    │
┌──────────────┐     ┌──────────────┐           │
│Cover Letter  │     │  Interview   │           │
│   Agent      │     │    Agent     │           │
│              │     │              │           │
│ Gemini 1.5   │     │ Gemini 1.5   │           │
│   Flash      │     │   + Tavily   │           │
└──────┬───────┘     └──────┬───────┘           │
       │                    │                    │
       └────────────────────┼────────────────────┘
                            │
                            ↓
                     ┌──────────────┐
                     │  AgentState  │
                     │ (LangGraph)  │
                     └──────┬───────┘
                            │
                            ↓
                     ┌──────────────┐
                     │  ChromaDB    │
                     │   Versions   │
                     └──────┬───────┘
                            │
       ┌────────────────────┼────────────────────┐
       │                    │                    │
       ↓                    ↓                    ↓
┌──────────────┐     ┌──────────────┐    ┌──────────────┐
│python-docx   │     │  reportlab   │    │  Streamlit   │
│  Generator   │     │  Generator   │    │     UI       │
└──────┬───────┘     └──────┬───────┘    └──────┬───────┘
       │                    │                    │
       └────────────────────┼────────────────────┘
                            │
                            ↓
                     ┌──────────────┐
                     │     User     │
                     │   Browser    │
                     └──────────────┘
```

## State Management Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                        AgentState                                │
│                                                                  │
│  Initial State:                                                  │
│  {                                                               │
│    resume_text: str,                                            │
│    job_description: str,                                        │
│    company_name: str,                                           │
│    resume_chunks: list[str],                                    │
│    version_id: str,                                             │
│    interview_history: [],                                       │
│    current_difficulty: "easy",                                  │
│    errors: []                                                   │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  After Resume Agent:                                             │
│  + tailored_resume: TailoredResume                              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  After Gap Agent:                                                │
│  + gap_report: SkillGapReport                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  After ATS Agent:                                                │
│  + ats_report: ATSReport                                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  After Cover Letter Agent:                                       │
│  + cover_letter_set: CoverLetterSet                             │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  After Interview Agent:                                          │
│  + question_set: QuestionSet                                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  Final State:                                                    │
│  {                                                               │
│    resume_text: str,                                            │
│    job_description: str,                                        │
│    company_name: str,                                           │
│    resume_chunks: list[str],                                    │
│    version_id: str,                                             │
│    tailored_resume: TailoredResume,                             │
│    gap_report: SkillGapReport,                                  │
│    ats_report: ATSReport,                                       │
│    cover_letter_set: CoverLetterSet,                            │
│    question_set: QuestionSet,                                   │
│    interview_history: [],                                       │
│    current_difficulty: "easy",                                  │
│    errors: []                                                   │
│  }                                                               │
└─────────────────────────────────────────────────────────────────┘
```

## Mock Interview Flow

```
┌─────────────────────────────────────────────────────────────────┐
│  User enters Interview Prep tab → Mock Interview                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  Display Question 1 (Easy)                                       │
│  ├─ Question text                                               │
│  ├─ Type, difficulty, related skill                             │
│  └─ Answer input box                                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  User types answer → Clicks "Submit Answer"                     │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  Interview Agent scores answer                                   │
│  ├─ Compare with ideal answer                                   │
│  ├─ Assign score (0-10)                                         │
│  ├─ Generate feedback                                           │
│  └─ Determine next difficulty                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  Display Feedback                                                │
│  ├─ Score: 7/10                                                 │
│  ├─ What was good: "Clear explanation..."                       │
│  ├─ What was missing: "Could add more detail..."                │
│  └─ Model answer summary                                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  User clicks "Next Question"                                     │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  Display Question 2 (Difficulty adjusted based on score)         │
│  ├─ If score >= 8: Increase to Medium/Hard                      │
│  ├─ If score 5-7: Maintain current difficulty                   │
│  └─ If score < 5: Decrease to Easy                              │
└─────────────────────────────────────────────────────────────────┘
                              ↓
                        [Repeat cycle]
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  After all questions → Show Summary                              │
│  ├─ Average score                                               │
│  ├─ Question history                                            │
│  └─ Option to restart                                           │
└─────────────────────────────────────────────────────────────────┘
```

## Version History Flow

```
┌─────────────────────────────────────────────────────────────────┐
│  Analysis Complete → Auto-save version                           │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ChromaDB "resume_versions" collection                           │
│  ├─ version_id: "google_swe_20240101_120000"                   │
│  ├─ jd_company: "Google"                                        │
│  ├─ jd_role: "Software Engineer"                               │
│  ├─ ats_score: 85                                               │
│  ├─ match_score: 78                                             │
│  ├─ created_at: "2024-01-01T12:00:00"                          │
│  ├─ tailored_resume: {...}                                      │
│  ├─ gap_report: {...}                                           │
│  ├─ ats_report: {...}                                           │
│  └─ cover_letters: {...}                                        │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  Sidebar displays version history                                │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Google - Software Engineer                                │  │
│  │ ATS: 85/100  |  Match: 78/100                            │  │
│  │ Created: 2024-01-01                                       │  │
│  │ [Load]                                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │ Microsoft - Senior SWE                                    │  │
│  │ ATS: 92/100  |  Match: 82/100                            │  │
│  │ Created: 2024-01-02                                       │  │
│  │ [Load]                                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  User clicks [Load] → Restore that version                      │
│  ├─ Load all agent outputs                                      │
│  ├─ Populate session state                                      │
│  └─ Display in UI tabs                                          │
└─────────────────────────────────────────────────────────────────┘
```

---

**This workflow represents the complete end-to-end journey through ResumeIQ.**
