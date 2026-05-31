# ResumeIQ Architecture

Detailed architecture documentation for ResumeIQ.

## System Overview

ResumeIQ is a multi-agent AI system built with a modular architecture that separates concerns into distinct layers:

```
┌─────────────────────────────────────────────────────────────────┐
│                        Presentation Layer                        │
│                     (Streamlit Web Interface)                    │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                      Orchestration Layer                         │
│                  (LangGraph Agent Coordinator)                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                         Agent Layer                              │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ Resume   │  │   Gap    │  │   ATS    │  │  Cover   │       │
│  │  Agent   │  │  Agent   │  │  Agent   │  │  Letter  │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
│                    ┌──────────┐                                 │
│                    │Interview │                                 │
│                    │  Agent   │                                 │
│                    └──────────┘                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                         Data Layer                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   ChromaDB   │  │  Google AI   │  │    Tavily    │         │
│  │ Vector Store │  │    Gemini    │  │  Web Search  │         │
│  └──────────────┘  └──────────────┘  └──────────────┘         │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Presentation Layer (app.py)

**Technology:** Streamlit

**Responsibilities:**
- User interface rendering
- File upload handling
- Tab-based navigation
- Real-time progress updates
- Download button management
- Session state management

**Key Features:**
- Multi-tab interface (5 tabs)
- Sidebar for inputs and version history
- Responsive layout with columns
- Custom CSS styling
- Progress bars and spinners

### 2. Orchestration Layer (src/agents/orchestrator.py)

**Technology:** LangGraph

**Responsibilities:**
- Agent workflow coordination
- State management across agents
- Parallel execution of independent agents
- Sequential execution of dependent agents
- Error handling and recovery

**Workflow:**
```
Start
  ↓
Supervisor Node
  ↓
├─→ Resume Agent ──→ Cover Letter Agent ──→ END
├─→ Gap Agent ──────→ Interview Agent ────→ END
└─→ ATS Agent ─────────────────────────────→ END
```

**State Management:**
- Shared `AgentState` TypedDict
- Immutable state updates
- Error accumulation
- Version tracking

### 3. Agent Layer

#### 3.1 Resume Agent (src/agents/resume_agent.py)

**Purpose:** Tailor resume to match job description

**Input:**
- Resume chunks (list[str])
- Job description (str)

**Output:**
- TailoredResume (Pydantic model)
  - Rewritten sections
  - Before/after scores
  - Changes made
  - Overall improvement

**Algorithm:**
1. Concatenate resume chunks
2. Analyze each section against JD
3. Score original content (0-100)
4. Rewrite with JD keywords
5. Score tailored content (0-100)
6. Document changes

**LLM Configuration:**
- Model: Gemini 1.5 Flash
- Temperature: 0.3 (balanced creativity)
- Output: Structured JSON via Pydantic

#### 3.2 Gap Agent (src/agents/gap_agent.py)

**Purpose:** Analyze skill gaps between candidate and JD

**Input:**
- Resume chunks (list[str])
- Job description (str)

**Output:**
- SkillGapReport (Pydantic model)
  - Matched skills
  - Partial matches
  - Missing skills
  - Overall match score
  - Top 3 priorities
  - Learning suggestions

**Algorithm:**
1. Extract candidate skills from resume
2. Extract JD requirements (required vs preferred)
3. Match skills with fuzzy matching
4. Classify as matched/partial/missing
5. Calculate weighted score (required = 2x)
6. Prioritize gaps
7. Generate learning resources

**Scoring Formula:**
```
score = (matched_required * 10 + matched_preferred * 5 + 
         partial_required * 5 + partial_preferred * 2) / max_possible * 100
```

#### 3.3 ATS Agent (src/agents/ats_agent.py)

**Purpose:** Evaluate ATS compatibility

**Input:**
- Resume text (str)
- Job description (str)

**Output:**
- ATSReport (Pydantic model)
  - Overall ATS score
  - Sub-scores (keyword, structure, formatting, action verbs)
  - Missing keywords
  - Issues with fixes
  - Optimized keywords

**Evaluation Criteria:**

1. **Keyword Score (40% weight)**
   - Keyword presence
   - Keyword density (2-10 occurrences optimal)
   - Keyword context

2. **Structure Score (25% weight)**
   - Standard section headings
   - Logical flow
   - Complete sections

3. **Formatting Score (20% weight)**
   - No tables/columns
   - No headers/footers
   - No images/graphics
   - Simple text formatting

4. **Action Verb Score (15% weight)**
   - Strong action verbs
   - Active voice
   - Quantified achievements

**Overall Score:**
```
ats_score = (keyword * 0.4) + (structure * 0.25) + 
            (formatting * 0.2) + (action_verb * 0.15)
```

#### 3.4 Cover Letter Agent (src/agents/cover_letter_agent.py)

**Purpose:** Generate cover letters in multiple tones

**Input:**
- Tailored resume (dict)
- Job description (str)
- Company name (str)
- Role (str)

**Output:**
- CoverLetterSet (Pydantic model)
  - 3 variants (formal, confident, conversational)
  - Each with subject line, body, word count

**Tone Characteristics:**

1. **Formal**
   - Traditional business language
   - "Dear Hiring Manager"
   - Structured paragraphs
   - "Sincerely" closing

2. **Confident**
   - Assertive, achievement-focused
   - "Dear [Company] Team"
   - Bold value propositions
   - "Looking forward to contributing"

3. **Conversational**
   - Warm, personable
   - "Hi there" greeting
   - Natural language
   - "Excited to chat"

**Requirements:**
- 250-350 words
- Reference 2-3 JD requirements
- Include 1 quantified achievement
- Show company enthusiasm

#### 3.5 Interview Agent (src/agents/interview_agent.py)

**Purpose:** Prepare candidate for interviews

**Input:**
- Gap report (dict)
- Job description (str)
- Company name (str)

**Output:**
- QuestionSet (Pydantic model)
  - 12-15 questions
  - Company insights
  - Question metadata

**Features:**

1. **Question Generation**
   - 40% on gaps (weak areas)
   - 30% on matched skills (verify depth)
   - 20% behavioral (STAR format)
   - 10% company-specific

2. **Company Research**
   - Tavily web search
   - Tech stack analysis
   - Culture insights
   - Interview process info

3. **Mock Interview**
   - Adaptive difficulty
   - Real-time scoring (0-10)
   - Detailed feedback
   - Model answers

4. **Gap Chatbot**
   - Concept explanations
   - Interview tips
   - Learning resources
   - Practice questions

**Difficulty Progression:**
```
Score >= 8: Increase difficulty
Score 5-7: Maintain difficulty
Score < 5: Decrease difficulty
```

### 4. RAG Layer

#### 4.1 Ingestion (src/rag/ingestion.py)

**Purpose:** Parse and store resume content

**Process:**
1. Parse PDF with PyMuPDF
2. Extract text from all pages
3. Chunk text (1000 chars, 200 overlap)
4. Generate embeddings (Google embedding-001)
5. Store in ChromaDB with metadata

**Metadata:**
- version_id
- jd_company
- jd_role
- created_at
- chunk_index
- total_chunks

#### 4.2 Retrieval (src/rag/retriever.py)

**Purpose:** Semantic search over resume content

**Methods:**
- `retrieve(query, version_id, n_results)`: Semantic search
- `get_all_chunks(version_id)`: Get full resume

**Use Cases:**
- Skill extraction
- Experience matching
- Project relevance
- Education verification

### 5. Output Layer

#### 5.1 DOCX Generator (src/output/docx_generator.py)

**Technology:** python-docx

**Features:**
- Professional formatting
- Standard resume sections
- Bullet points
- Custom margins
- Font styling

**MIME Type:** `application/vnd.openxmlformats-officedocument.wordprocessingml.document`

#### 5.2 PDF Generator (src/output/pdf_generator.py)

**Technology:** reportlab

**Features:**
- Clean layout
- Professional typography
- Proper spacing
- Page margins
- Section headings

**MIME Type:** `application/pdf`

### 6. Version History (src/version_history.py)

**Purpose:** Track and manage resume versions

**Storage:** ChromaDB collection "resume_versions"

**Operations:**
- `save_version()`: Store complete analysis
- `list_versions()`: Get all versions
- `load_version()`: Restore specific version
- `delete_version()`: Remove version

**Metadata Stored:**
- All agent outputs (JSON serialized)
- Scores (ATS, match)
- Timestamps
- Company/role info

## Data Flow

### Analysis Flow

```
1. User uploads resume PDF
   ↓
2. PyMuPDF extracts text
   ↓
3. Text chunked (1000 chars)
   ↓
4. Embeddings generated (Google)
   ↓
5. Stored in ChromaDB
   ↓
6. LangGraph orchestrator starts
   ↓
7. Agents run (parallel + sequential)
   ↓
8. Results aggregated in AgentState
   ↓
9. Version saved to ChromaDB
   ↓
10. UI displays results
```

### Agent Execution Flow

```
Supervisor
    ↓
┌───┴───┬───────┐
↓       ↓       ↓
Resume  Gap     ATS
Agent   Agent   Agent
↓       ↓
Cover   Interview
Letter  Agent
Agent
```

**Parallel Execution:**
- Resume Agent
- Gap Agent
- ATS Agent

**Sequential Execution:**
- Cover Letter (after Resume)
- Interview (after Gap)

## Technology Stack

### Core Technologies

| Component | Technology | Version | Purpose |
|-----------|-----------|---------|---------|
| UI Framework | Streamlit | 1.31.0 | Web interface |
| Agent Framework | LangGraph | 0.0.26 | Workflow orchestration |
| LLM | Google Gemini | 1.5 Flash | Text generation |
| Embeddings | Google AI | embedding-001 | Vector embeddings |
| Vector DB | ChromaDB | 0.4.22 | Semantic storage |
| PDF Parser | PyMuPDF | 1.23.21 | PDF extraction |
| DOCX Generator | python-docx | 1.1.0 | Word documents |
| PDF Generator | reportlab | 4.0.9 | PDF creation |
| Web Search | Tavily | 0.3.3 | Company research |
| Validation | Pydantic | 2.6.1 | Data validation |

### Why These Technologies?

**Streamlit:**
- Rapid prototyping
- Built-in components
- Easy deployment
- Python-native

**LangGraph:**
- Agent orchestration
- State management
- Parallel execution
- Error handling

**Gemini 1.5 Flash:**
- Fast inference
- Generous free tier
- Structured output
- Good quality

**ChromaDB:**
- Local-first
- No server required
- Persistent storage
- Fast retrieval

## Scalability Considerations

### Current Limitations

- Single-user (local deployment)
- Synchronous processing
- No caching
- Limited error recovery

### Future Improvements

1. **Multi-user Support**
   - User authentication
   - Isolated data storage
   - Session management

2. **Performance**
   - Result caching
   - Async agent execution
   - Batch processing
   - CDN for static assets

3. **Reliability**
   - Retry logic
   - Fallback models
   - Graceful degradation
   - Health checks

4. **Monitoring**
   - Usage analytics
   - Error tracking
   - Performance metrics
   - Cost monitoring

## Security Considerations

### Current Implementation

- API keys in .env (not committed)
- Local data storage
- No external data transmission (except APIs)
- Input validation

### Best Practices

1. **API Key Management**
   - Use environment variables
   - Rotate keys regularly
   - Separate dev/prod keys

2. **Data Privacy**
   - Local ChromaDB storage
   - No data sent to third parties
   - User controls data deletion

3. **Input Validation**
   - PDF validation
   - Text sanitization
   - URL parsing safety

## Testing Strategy

### Unit Tests (To Be Implemented)

- Agent output validation
- Pydantic model validation
- Utility function tests
- RAG component tests

### Integration Tests

- End-to-end workflow
- Agent coordination
- State management
- Error handling

### Manual Testing

- Resume parsing accuracy
- Agent output quality
- UI responsiveness
- Download functionality

## Deployment Options

### Local Development

```bash
streamlit run app.py
```

### Streamlit Cloud

1. Push to GitHub
2. Connect to Streamlit Cloud
3. Add secrets (API keys)
4. Deploy

### Docker

```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["streamlit", "run", "app.py"]
```

### Cloud Platforms

- **AWS:** EC2 + ECS
- **GCP:** Cloud Run
- **Azure:** App Service
- **Heroku:** Web dyno

## Monitoring & Observability

### Metrics to Track

- Analysis completion time
- Agent success rates
- API call latency
- Error rates
- User engagement

### Logging

- Agent execution logs
- Error stack traces
- API call logs
- User actions

### Tools

- Streamlit built-in metrics
- Python logging module
- External APM (optional)

## Future Enhancements

### Short Term

- [ ] Add unit tests
- [ ] Improve error messages
- [ ] Add progress indicators
- [ ] Support DOCX resume input

### Medium Term

- [ ] Multi-language support
- [ ] Custom resume templates
- [ ] Batch processing
- [ ] Analytics dashboard

### Long Term

- [ ] Mobile app
- [ ] Browser extension
- [ ] Email integration
- [ ] Calendar integration
- [ ] Job board integration

---

**Last Updated:** 2024
**Version:** 1.0.0
