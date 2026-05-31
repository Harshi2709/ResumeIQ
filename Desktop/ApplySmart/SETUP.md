# ResumeIQ Setup Guide

Complete setup instructions for ResumeIQ - AI-powered Job Application Assistant.

## Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.11 or higher** ([Download](https://www.python.org/downloads/))
- **pip** (Python package manager, comes with Python)
- **Git** (optional, for cloning the repository)

## API Keys Required

You'll need two API keys to run ResumeIQ:

### 1. Google Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the generated key

**Note:** Gemini 1.5 Flash has a generous free tier suitable for testing.

### 2. Tavily API Key

1. Visit [Tavily](https://tavily.com/)
2. Sign up for a free account
3. Navigate to your dashboard
4. Copy your API key

**Note:** Tavily offers a free tier with 1,000 searches per month.

## Installation Steps

### Step 1: Clone or Download the Repository

**Option A: Using Git**
```bash
git clone https://github.com/yourusername/resume-iq.git
cd resume-iq
```

**Option B: Download ZIP**
1. Download the project as ZIP
2. Extract to your desired location
3. Open terminal/command prompt in the extracted folder

### Step 2: Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This will install all required packages including:
- Streamlit (UI framework)
- LangGraph (agent orchestration)
- LangChain (LLM framework)
- Google Generative AI (Gemini)
- ChromaDB (vector database)
- PyMuPDF (PDF parsing)
- python-docx (DOCX generation)
- reportlab (PDF generation)
- Tavily (web search)
- And more...

**Note:** Installation may take 2-5 minutes depending on your internet speed.

### Step 4: Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```
   
   **Windows (if cp doesn't work):**
   ```bash
   copy .env.example .env
   ```

2. Open `.env` in a text editor

3. Add your API keys:
   ```
   GEMINI_API_KEY=your_actual_gemini_key_here
   TAVILY_API_KEY=your_actual_tavily_key_here
   ```

4. Save the file

**Important:** Never commit your `.env` file to version control. It's already in `.gitignore`.

### Step 5: Verify Installation

Run a quick test to ensure everything is installed correctly:

```bash
python -c "import streamlit; import langchain; import chromadb; print('✅ All packages installed successfully!')"
```

## Running ResumeIQ

### Start the Application

```bash
streamlit run app.py
```

The application will:
1. Start a local web server
2. Automatically open in your default browser
3. Display at `http://localhost:8501`

If the browser doesn't open automatically, manually navigate to `http://localhost:8501`.

### First Run

On first run, the application will:
- Create a `chroma_db` directory for vector storage
- Initialize the ChromaDB collections
- Load the Streamlit interface

## Using ResumeIQ

### Basic Workflow

1. **Upload Resume**
   - Click "Browse files" in the sidebar
   - Select your resume PDF
   - Wait for upload confirmation

2. **Enter Job Description**
   - Choose "Paste Text" or "URL"
   - For text: Paste the full job description
   - For URL: Enter LinkedIn/Indeed job posting URL

3. **Add Company Name**
   - Enter the company name (e.g., "Google", "Microsoft")

4. **Click Analyze**
   - Wait 30-60 seconds for AI processing
   - Progress bar will show current step

5. **Explore Results**
   - Navigate through 5 tabs:
     - Tailored Resume
     - Skill Gap Analysis
     - ATS Compatibility Score
     - Cover Letter Variants
     - Interview Preparation

6. **Download Outputs**
   - Download tailored resume (DOCX/PDF)
   - Download cover letters (DOCX/PDF)
   - Save version for future reference

### Version History

- All analyses are automatically saved
- View past versions in the sidebar
- Click "Load" to restore any previous analysis
- Compare ATS and match scores across applications

### Mock Interview

1. Navigate to "Interview Prep" tab
2. Click "Mock Interview" sub-tab
3. Read each question carefully
4. Type your answer
5. Click "Submit Answer"
6. Review feedback and score
7. Continue to next question

The difficulty adapts based on your performance!

### Gap Chatbot

1. Navigate to "Interview Prep" tab
2. Click "Gap Chatbot" sub-tab
3. Click any skill button to learn about it
4. Or ask custom questions
5. Get detailed explanations and interview tips

## Troubleshooting

### Common Issues

#### 1. API Key Errors

**Error:** `API key not found`

**Solution:**
- Verify `.env` file exists in project root
- Check API keys are correctly pasted (no extra spaces)
- Restart the Streamlit app after adding keys

#### 2. Import Errors

**Error:** `ModuleNotFoundError: No module named 'streamlit'`

**Solution:**
```bash
# Ensure virtual environment is activated
# Then reinstall dependencies
pip install -r requirements.txt
```

#### 3. PDF Parsing Errors

**Error:** `Failed to parse PDF`

**Solution:**
- Ensure PDF is not password-protected
- Try re-saving PDF from your word processor
- Check PDF is not corrupted

#### 4. ChromaDB Errors

**Error:** `Collection not found` or database errors

**Solution:**
```bash
# Delete ChromaDB directory and restart
rm -rf chroma_db  # macOS/Linux
rmdir /s chroma_db  # Windows
```

#### 5. Port Already in Use

**Error:** `Port 8501 is already in use`

**Solution:**
```bash
# Use a different port
streamlit run app.py --server.port 8502
```

#### 6. Slow Performance

**Issue:** Analysis takes too long

**Solution:**
- Check internet connection (API calls require internet)
- Reduce resume length (keep under 3 pages)
- Simplify job description (remove excessive formatting)

### Getting Help

If you encounter issues not covered here:

1. Check the error message carefully
2. Search for the error on Google/Stack Overflow
3. Open an issue on GitHub with:
   - Error message
   - Steps to reproduce
   - Your Python version (`python --version`)
   - Your OS

## Advanced Configuration

### Custom Port

```bash
streamlit run app.py --server.port 8080
```

### Disable Auto-Open Browser

```bash
streamlit run app.py --server.headless true
```

### Enable Debug Mode

Add to `.env`:
```
DEBUG=true
```

### Adjust Chunk Size

Edit `src/utils.py`:
```python
def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200):
    # Adjust chunk_size and overlap as needed
```

## Performance Tips

1. **Resume Length:** Keep resumes under 3 pages for faster processing
2. **Job Description:** Paste clean text without excessive formatting
3. **Internet Speed:** Faster internet = faster API responses
4. **Concurrent Users:** Run one analysis at a time for best performance

## Security Best Practices

1. **Never share your `.env` file**
2. **Don't commit API keys to Git**
3. **Rotate API keys periodically**
4. **Use separate keys for development and production**
5. **Keep dependencies updated:** `pip install --upgrade -r requirements.txt`

## Updating ResumeIQ

To update to the latest version:

```bash
git pull origin main  # If using Git
pip install --upgrade -r requirements.txt
```

## Uninstalling

To completely remove ResumeIQ:

1. Deactivate virtual environment: `deactivate`
2. Delete project folder
3. Delete ChromaDB data: `rm -rf chroma_db`

## Next Steps

- Read the [README.md](README.md) for feature details
- Check out the [Architecture Documentation](#)
- Explore the code in `src/` directory
- Customize agents for your needs

## Support

For questions or issues:
- 📧 Email: support@resumeiq.example.com
- 💬 GitHub Issues: [github.com/yourusername/resume-iq/issues](https://github.com/yourusername/resume-iq/issues)
- 📖 Documentation: [docs.resumeiq.example.com](https://docs.resumeiq.example.com)

---

**Happy job hunting! 🎯**
