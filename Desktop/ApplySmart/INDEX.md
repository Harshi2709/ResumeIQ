# ResumeIQ - Documentation Index

Complete guide to all ResumeIQ documentation and resources.

## 🚀 Getting Started

Start here if you're new to ResumeIQ:

1. **[README.md](README.md)** - Project overview, features, and introduction
2. **[QUICK_START.md](QUICK_START.md)** - Get running in 5 minutes
3. **[SETUP.md](SETUP.md)** - Detailed installation and configuration guide

## 📚 Core Documentation

### For Users

- **[QUICK_START.md](QUICK_START.md)** - Fast setup and first use
- **[SETUP.md](SETUP.md)** - Complete setup with troubleshooting
- **[WORKFLOW.md](WORKFLOW.md)** - Visual workflow diagrams

### For Developers

- **[ARCHITECTURE.md](ARCHITECTURE.md)** - System architecture and design
- **[API_REFERENCE.md](API_REFERENCE.md)** - Complete API documentation
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - How to contribute

### For Project Managers

- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Complete project overview
- **[README.md](README.md)** - Feature list and tech stack

## 📖 Documentation by Topic

### Installation & Setup

| Document | Purpose | Audience |
|----------|---------|----------|
| [QUICK_START.md](QUICK_START.md) | 5-minute setup | Everyone |
| [SETUP.md](SETUP.md) | Detailed setup | Users |
| [requirements.txt](requirements.txt) | Dependencies | Developers |
| [.env.example](.env.example) | API key template | Users |

### Architecture & Design

| Document | Purpose | Audience |
|----------|---------|----------|
| [ARCHITECTURE.md](ARCHITECTURE.md) | System design | Developers |
| [WORKFLOW.md](WORKFLOW.md) | Data flow diagrams | Developers |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Project overview | Everyone |

### API & Code Reference

| Document | Purpose | Audience |
|----------|---------|----------|
| [API_REFERENCE.md](API_REFERENCE.md) | API documentation | Developers |
| [src/](src/) | Source code | Developers |

### Contributing & Community

| Document | Purpose | Audience |
|----------|---------|----------|
| [CONTRIBUTING.md](CONTRIBUTING.md) | Contribution guide | Contributors |
| [LICENSE](LICENSE) | MIT License | Everyone |

## 🗂️ File Structure Reference

```
resume-iq/
├── 📄 Documentation (You are here!)
│   ├── INDEX.md                    # This file - documentation index
│   ├── README.md                   # Project overview
│   ├── QUICK_START.md              # 5-minute setup guide
│   ├── SETUP.md                    # Detailed setup guide
│   ├── ARCHITECTURE.md             # System architecture
│   ├── API_REFERENCE.md            # API documentation
│   ├── WORKFLOW.md                 # Visual workflows
│   ├── PROJECT_SUMMARY.md          # Project summary
│   └── CONTRIBUTING.md             # Contribution guide
│
├── 🚀 Application
│   ├── app.py                      # Main Streamlit app
│   └── src/                        # Source code
│       ├── agents/                 # AI agents
│       │   ├── orchestrator.py     # LangGraph coordinator
│       │   ├── resume_agent.py     # Resume tailoring
│       │   ├── gap_agent.py        # Skill gap analysis
│       │   ├── ats_agent.py        # ATS compatibility
│       │   ├── cover_letter_agent.py # Cover letters
│       │   └── interview_agent.py  # Interview prep
│       ├── rag/                    # RAG components
│       │   ├── ingestion.py        # PDF parsing & storage
│       │   └── retriever.py        # Semantic retrieval
│       ├── output/                 # Document generators
│       │   ├── docx_generator.py   # DOCX generation
│       │   └── pdf_generator.py    # PDF generation
│       ├── utils.py                # Utility functions
│       └── version_history.py      # Version management
│
├── ⚙️ Configuration
│   ├── requirements.txt            # Python dependencies
│   ├── .env.example                # API key template
│   ├── .gitignore                  # Git ignore rules
│   ├── run.sh                      # Linux/Mac launcher
│   └── run.bat                     # Windows launcher
│
├── 📁 Data
│   └── data/                       # Sample data directory
│
└── 📜 Legal
    └── LICENSE                     # MIT License
```

## 🎯 Quick Navigation

### I want to...

#### ...get started quickly
→ [QUICK_START.md](QUICK_START.md)

#### ...understand how it works
→ [ARCHITECTURE.md](ARCHITECTURE.md) + [WORKFLOW.md](WORKFLOW.md)

#### ...use the API
→ [API_REFERENCE.md](API_REFERENCE.md)

#### ...troubleshoot issues
→ [SETUP.md](SETUP.md) (Troubleshooting section)

#### ...contribute code
→ [CONTRIBUTING.md](CONTRIBUTING.md)

#### ...see what's included
→ [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)

#### ...understand the features
→ [README.md](README.md)

## 📊 Documentation Statistics

- **Total Documents**: 15 files
- **Total Words**: ~15,000+
- **Code Files**: 15+ Python files
- **Documentation Coverage**: 100%

## 🔍 Search Guide

### By Role

**End Users:**
1. Start: [QUICK_START.md](QUICK_START.md)
2. Setup: [SETUP.md](SETUP.md)
3. Features: [README.md](README.md)

**Developers:**
1. Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)
2. API: [API_REFERENCE.md](API_REFERENCE.md)
3. Code: [src/](src/)

**Contributors:**
1. Guidelines: [CONTRIBUTING.md](CONTRIBUTING.md)
2. Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)
3. API: [API_REFERENCE.md](API_REFERENCE.md)

**Project Managers:**
1. Summary: [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)
2. Features: [README.md](README.md)
3. Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

### By Task

**Installation:**
- Quick: [QUICK_START.md](QUICK_START.md) → Installation section
- Detailed: [SETUP.md](SETUP.md) → Installation Steps

**Configuration:**
- API Keys: [SETUP.md](SETUP.md) → Step 4
- Environment: [.env.example](.env.example)

**Usage:**
- Basic: [QUICK_START.md](QUICK_START.md) → First Use
- Advanced: [README.md](README.md) → Usage section

**Development:**
- Setup: [SETUP.md](SETUP.md) → Development Setup
- API: [API_REFERENCE.md](API_REFERENCE.md)
- Architecture: [ARCHITECTURE.md](ARCHITECTURE.md)

**Troubleshooting:**
- Common Issues: [SETUP.md](SETUP.md) → Troubleshooting
- FAQ: [QUICK_START.md](QUICK_START.md) → Common Issues

## 📝 Document Descriptions

### README.md
**Purpose:** Project introduction and overview  
**Length:** ~500 lines  
**Audience:** Everyone  
**Contains:** Features, tech stack, setup overview, screenshots placeholder

### QUICK_START.md
**Purpose:** Get running in 5 minutes  
**Length:** ~200 lines  
**Audience:** New users  
**Contains:** 3-step installation, first use guide, tips, common issues

### SETUP.md
**Purpose:** Comprehensive setup guide  
**Length:** ~600 lines  
**Audience:** All users  
**Contains:** Prerequisites, detailed installation, troubleshooting, advanced config

### ARCHITECTURE.md
**Purpose:** System architecture documentation  
**Length:** ~800 lines  
**Audience:** Developers  
**Contains:** Component details, data flow, tech stack, scalability

### API_REFERENCE.md
**Purpose:** Complete API documentation  
**Length:** ~700 lines  
**Audience:** Developers  
**Contains:** All classes, methods, parameters, examples, Pydantic models

### WORKFLOW.md
**Purpose:** Visual workflow diagrams  
**Length:** ~400 lines  
**Audience:** Developers, PMs  
**Contains:** User journey, data flow, state management, mock interview flow

### PROJECT_SUMMARY.md
**Purpose:** Complete project overview  
**Length:** ~500 lines  
**Audience:** Everyone  
**Contains:** Status, features, tech stack, file structure, statistics

### CONTRIBUTING.md
**Purpose:** Contribution guidelines  
**Length:** ~150 lines  
**Audience:** Contributors  
**Contains:** Code of conduct, how to contribute, code style, testing

### INDEX.md
**Purpose:** Documentation navigation (this file)  
**Length:** ~300 lines  
**Audience:** Everyone  
**Contains:** Documentation index, quick navigation, search guide

## 🔗 External Resources

### API Keys
- **Google Gemini**: https://makersuite.google.com/app/apikey
- **Tavily**: https://tavily.com/

### Technologies
- **Streamlit**: https://streamlit.io/
- **LangGraph**: https://github.com/langchain-ai/langgraph
- **LangChain**: https://python.langchain.com/
- **ChromaDB**: https://www.trychroma.com/
- **Pydantic**: https://docs.pydantic.dev/

### Learning Resources
- **LangGraph Tutorial**: https://langchain-ai.github.io/langgraph/
- **Streamlit Docs**: https://docs.streamlit.io/
- **Gemini API**: https://ai.google.dev/docs

## 📞 Support

### Documentation Issues
If you find errors or gaps in documentation:
1. Check if issue already exists
2. Open new issue on GitHub
3. Tag with "documentation" label

### Code Issues
For bugs or feature requests:
1. See [CONTRIBUTING.md](CONTRIBUTING.md)
2. Open issue on GitHub
3. Provide details and reproduction steps

### Questions
For questions:
1. Check [SETUP.md](SETUP.md) troubleshooting
2. Search existing issues
3. Open new discussion on GitHub

## 🎓 Learning Path

### Beginner Path
1. Read [README.md](README.md) - Understand what ResumeIQ does
2. Follow [QUICK_START.md](QUICK_START.md) - Get it running
3. Use the application - Upload resume, analyze
4. Read [WORKFLOW.md](WORKFLOW.md) - Understand the flow

### Intermediate Path
1. Read [ARCHITECTURE.md](ARCHITECTURE.md) - Understand design
2. Explore [src/](src/) - Read the code
3. Read [API_REFERENCE.md](API_REFERENCE.md) - Learn the API
4. Try modifications - Customize agents

### Advanced Path
1. Read [CONTRIBUTING.md](CONTRIBUTING.md) - Learn to contribute
2. Study agent implementations - Deep dive into code
3. Implement new features - Add functionality
4. Submit pull requests - Contribute back

## 🏆 Best Practices

### For Users
1. Start with [QUICK_START.md](QUICK_START.md)
2. Keep [SETUP.md](SETUP.md) handy for troubleshooting
3. Refer to [README.md](README.md) for features

### For Developers
1. Read [ARCHITECTURE.md](ARCHITECTURE.md) first
2. Use [API_REFERENCE.md](API_REFERENCE.md) as reference
3. Follow [CONTRIBUTING.md](CONTRIBUTING.md) guidelines
4. Study [WORKFLOW.md](WORKFLOW.md) for data flow

### For Contributors
1. Read [CONTRIBUTING.md](CONTRIBUTING.md) thoroughly
2. Understand [ARCHITECTURE.md](ARCHITECTURE.md)
3. Follow code style in existing files
4. Update documentation with changes

## 📅 Version History

- **v1.0.0** (2024) - Initial release
  - Complete multi-agent system
  - 5 specialized agents
  - Full documentation
  - Production-ready

## 🎯 Next Steps

After reading this index:

1. **New User?** → [QUICK_START.md](QUICK_START.md)
2. **Developer?** → [ARCHITECTURE.md](ARCHITECTURE.md)
3. **Contributor?** → [CONTRIBUTING.md](CONTRIBUTING.md)
4. **Just Curious?** → [README.md](README.md)

---

**Welcome to ResumeIQ! 🎯**

*This documentation is maintained by the ResumeIQ team. Last updated: 2024*
