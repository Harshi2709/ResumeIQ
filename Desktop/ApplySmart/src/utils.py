"""Utility functions for ResumeIQ."""

import re
import httpx
from bs4 import BeautifulSoup
from typing import Optional


def clean_text(text: str) -> str:
    """Clean and normalize text content."""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove special characters that might break parsing
    text = re.sub(r'[^\w\s\-.,;:()\[\]{}@#$%&*+=/<>?!\'"]', '', text)
    return text.strip()


def parse_jd_from_url(url: str) -> Optional[str]:
    """
    Parse job description from LinkedIn or Indeed URL.
    
    Args:
        url: Job posting URL
        
    Returns:
        Extracted job description text or None if parsing fails
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        response = httpx.get(url, headers=headers, timeout=10.0, follow_redirects=True)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Remove navigation, footer, ads, and scripts
        for element in soup(['nav', 'footer', 'script', 'style', 'header', 'aside']):
            element.decompose()
        
        # Try to find job description container based on common class names
        jd_containers = [
            soup.find('div', class_=re.compile(r'description|job-details|posting', re.I)),
            soup.find('section', class_=re.compile(r'description|job-details', re.I)),
            soup.find('article'),
        ]
        
        for container in jd_containers:
            if container:
                text = container.get_text(separator='\n', strip=True)
                if len(text) > 200:  # Ensure we got substantial content
                    return clean_text(text)
        
        # Fallback: get all text from body
        body = soup.find('body')
        if body:
            text = body.get_text(separator='\n', strip=True)
            return clean_text(text)
        
        return None
        
    except Exception as e:
        print(f"Error parsing URL: {e}")
        return None


def extract_keywords(text: str) -> list[str]:
    """Extract potential keywords from text (nouns, skills, tools)."""
    # Simple keyword extraction - can be enhanced with NLP
    words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b|\b[A-Z]{2,}\b', text)
    # Also extract common tech terms
    tech_pattern = r'\b(?:Python|Java|JavaScript|React|Node|SQL|AWS|Docker|Kubernetes|Git|API|REST|GraphQL|TypeScript|Angular|Vue|Django|Flask|Spring|MongoDB|PostgreSQL|Redis|Kafka|Jenkins|CI/CD|Agile|Scrum)\b'
    tech_words = re.findall(tech_pattern, text, re.IGNORECASE)
    
    all_keywords = list(set(words + tech_words))
    return [kw for kw in all_keywords if len(kw) > 2]


def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> list[str]:
    """
    Split text into overlapping chunks.
    
    Args:
        text: Text to chunk
        chunk_size: Maximum characters per chunk
        overlap: Overlap between chunks
        
    Returns:
        List of text chunks
    """
    if len(text) <= chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + chunk_size
        
        # Try to break at sentence boundary
        if end < len(text):
            # Look for sentence ending
            sentence_end = text.rfind('.', start, end)
            if sentence_end > start + chunk_size // 2:
                end = sentence_end + 1
        
        chunks.append(text[start:end].strip())
        start = end - overlap
    
    return chunks


def format_score_color(score: int) -> str:
    """Return color code based on score value."""
    if score >= 80:
        return "green"
    elif score >= 60:
        return "orange"
    else:
        return "red"


def validate_pdf(file_bytes: bytes) -> bool:
    """Validate if file is a valid PDF."""
    return file_bytes.startswith(b'%PDF')
