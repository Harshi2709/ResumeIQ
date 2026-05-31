# Contributing to ResumeIQ

Thank you for your interest in contributing to ResumeIQ! This document provides guidelines and instructions for contributing.

## Code of Conduct

- Be respectful and inclusive
- Provide constructive feedback
- Focus on what is best for the community
- Show empathy towards other community members

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported in Issues
2. If not, create a new issue with:
   - Clear, descriptive title
   - Steps to reproduce
   - Expected vs actual behavior
   - Screenshots if applicable
   - Your environment (OS, Python version)

### Suggesting Features

1. Check if the feature has been suggested
2. Create a new issue with:
   - Clear description of the feature
   - Use cases and benefits
   - Possible implementation approach

### Pull Requests

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Test thoroughly
5. Commit with clear messages
6. Push to your fork
7. Create a Pull Request

### Code Style

- Follow PEP 8 for Python code
- Use type hints where possible
- Add docstrings to functions and classes
- Keep functions focused and small
- Comment complex logic

### Testing

- Test all changes locally
- Ensure existing functionality still works
- Add tests for new features
- Test with different resume formats and job descriptions

## Development Setup

See [SETUP.md](SETUP.md) for detailed setup instructions.

## Project Structure

```
resume-iq/
├── app.py                 # Main Streamlit app
├── src/
│   ├── agents/           # AI agent implementations
│   ├── rag/              # RAG components
│   ├── output/           # Document generators
│   ├── utils.py          # Utility functions
│   └── version_history.py # Version management
├── data/                 # Sample data
└── tests/                # Test files (to be added)
```

## Areas for Contribution

### High Priority

- [ ] Add unit tests
- [ ] Improve error handling
- [ ] Add support for more resume formats (DOCX input)
- [ ] Enhance ATS scoring algorithm
- [ ] Add more interview question types

### Medium Priority

- [ ] Support for multiple languages
- [ ] Custom resume templates
- [ ] Export to more formats
- [ ] Batch processing multiple resumes
- [ ] Analytics dashboard

### Low Priority

- [ ] Dark mode UI
- [ ] Email integration
- [ ] Calendar integration for interview scheduling
- [ ] Mobile-responsive design improvements

## Questions?

Feel free to open an issue for any questions about contributing!

---

Thank you for contributing to ResumeIQ! 🙏
