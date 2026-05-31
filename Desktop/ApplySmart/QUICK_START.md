# ResumeIQ Quick Start Guide

Get up and running with ResumeIQ in 5 minutes!

## Prerequisites

- Python 3.11+ installed
- Google Gemini API key ([Get it free](https://makersuite.google.com/app/apikey))
- Tavily API key ([Get it free](https://tavily.com/))

## Installation (3 steps)

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install packages
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
# Copy example file
cp .env.example .env

# Edit .env and add your keys:
# GEMINI_API_KEY=your_key_here
# TAVILY_API_KEY=your_key_here
```

### 3. Run the App

```bash
streamlit run app.py
```

Or use the quick start scripts:
- **Windows:** Double-click `run.bat`
- **macOS/Linux:** `./run.sh`

## First Use

1. **Upload Resume** (PDF format)
2. **Paste Job Description** (or enter URL)
3. **Enter Company Name**
4. **Click "Analyze"** (wait 30-60 seconds)
5. **Explore Results** in 5 tabs

## What You Get

### Tab 1: Tailored Resume
- ✅ Before/after confidence scores
- ✅ Section-by-section improvements
- ✅ Download as DOCX or PDF

### Tab 2: Skill Gap Analysis
- ✅ Matched vs missing skills
- ✅ Overall match score
- ✅ Top 3 priorities to learn
- ✅ Learning resources

### Tab 3: ATS Score
- ✅ Overall compatibility score (0-100)
- ✅ Keyword, structure, formatting scores
- ✅ Missing keywords to add
- ✅ Specific fixes for issues

### Tab 4: Cover Letter
- ✅ 3 tone variants (formal, confident, conversational)
- ✅ Customized for company and role
- ✅ Download each variant

### Tab 5: Interview Prep
- ✅ Mock interview with adaptive difficulty
- ✅ Real-time answer scoring
- ✅ Gap-focused chatbot tutor
- ✅ Company-specific questions

## Tips for Best Results

### Resume Tips
- ✅ Keep under 3 pages
- ✅ Use standard section headings
- ✅ Include quantified achievements
- ✅ Avoid tables, columns, images

### Job Description Tips
- ✅ Paste complete JD (not just summary)
- ✅ Include requirements and qualifications
- ✅ Or use LinkedIn/Indeed URL

### Company Name
- ✅ Use official company name
- ✅ Helps with interview research

## Common Issues

### "API key not found"
- Check `.env` file exists
- Verify keys are correct (no spaces)
- Restart the app

### "Failed to parse PDF"
- Ensure PDF is not password-protected
- Try re-saving from Word/Google Docs
- Check file is not corrupted

### "Port already in use"
```bash
streamlit run app.py --server.port 8502
```

### Slow performance
- Check internet connection
- Reduce resume length
- Simplify job description

## Version History

All analyses are automatically saved!

- View past versions in sidebar
- Compare scores across applications
- Load any previous version
- Track your progress

## Keyboard Shortcuts

- `Ctrl/Cmd + R` - Refresh page
- `Ctrl/Cmd + K` - Clear cache
- `Ctrl/Cmd + Shift + R` - Hard refresh

## Next Steps

- Read [SETUP.md](SETUP.md) for detailed setup
- Check [ARCHITECTURE.md](ARCHITECTURE.md) for technical details
- See [README.md](README.md) for full feature list
- Visit [CONTRIBUTING.md](CONTRIBUTING.md) to contribute

## Support

- 📧 Email: support@resumeiq.example.com
- 💬 GitHub Issues: [Report a bug](https://github.com/yourusername/resume-iq/issues)
- 📖 Documentation: [Full docs](https://docs.resumeiq.example.com)

## Pro Tips

1. **Save Multiple Versions**
   - Tailor resume for different roles
   - Compare ATS scores
   - Track improvements

2. **Use Mock Interview**
   - Practice before real interviews
   - Get comfortable with questions
   - Improve answer quality

3. **Learn from Gap Report**
   - Focus on top 3 priorities
   - Use provided resources
   - Ask chatbot for explanations

4. **Optimize for ATS**
   - Aim for 80+ ATS score
   - Add missing keywords naturally
   - Fix formatting issues

5. **Customize Cover Letters**
   - Choose tone based on company culture
   - Edit downloaded versions
   - Personalize further

---

**Ready to land your dream job? Let's go! 🚀**
