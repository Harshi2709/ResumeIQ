"""Resume ingestion and ChromaDB storage."""

import pymupdf
import chromadb
from chromadb.config import Settings
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from typing import Optional
import os
from datetime import datetime
from src.utils import chunk_text


class ResumeIngestion:
    """Handle resume PDF parsing and ChromaDB storage."""
    
    def __init__(self, api_key: str):
        """
        Initialize ingestion pipeline.
        
        Args:
            api_key: Google Gemini API key
        """
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=api_key
        )
        
        # Initialize ChromaDB with persistent storage
        self.client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="resume_iq_store",
            metadata={"description": "Resume chunks with version history"}
        )
    
    def parse_pdf(self, pdf_bytes: bytes) -> str:
        """
        Extract text from PDF resume.
        
        Args:
            pdf_bytes: PDF file bytes
            
        Returns:
            Extracted text content
        """
        try:
            # Open PDF from bytes
            doc = pymupdf.open(stream=pdf_bytes, filetype="pdf")
            
            text_content = []
            for page_num in range(len(doc)):
                page = doc[page_num]
                text = page.get_text()
                text_content.append(text)
            
            doc.close()
            
            full_text = "\n\n".join(text_content)
            return full_text.strip()
            
        except Exception as e:
            raise ValueError(f"Failed to parse PDF: {str(e)}")
    
    def ingest_resume(
        self,
        resume_text: str,
        company: str,
        role: str,
        version_id: Optional[str] = None
    ) -> tuple[list[str], str]:
        """
        Chunk resume text and store in ChromaDB.
        
        Args:
            resume_text: Full resume text
            company: Company name for metadata
            role: Job role for metadata
            version_id: Optional version ID (generated if not provided)
            
        Returns:
            Tuple of (chunks list, version_id)
        """
        # Generate version ID if not provided
        if not version_id:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            version_id = f"{company}_{role}_{timestamp}".replace(" ", "_")
        
        # Chunk the resume
        chunks = chunk_text(resume_text, chunk_size=1000, overlap=200)
        
        # Generate embeddings
        embeddings_list = self.embeddings.embed_documents(chunks)
        
        # Prepare metadata
        metadata_list = [
            {
                "version_id": version_id,
                "jd_company": company,
                "jd_role": role,
                "created_at": datetime.now().isoformat(),
                "chunk_index": i,
                "total_chunks": len(chunks)
            }
            for i in range(len(chunks))
        ]
        
        # Generate IDs
        ids = [f"{version_id}_chunk_{i}" for i in range(len(chunks))]
        
        # Add to ChromaDB
        self.collection.add(
            documents=chunks,
            embeddings=embeddings_list,
            metadatas=metadata_list,
            ids=ids
        )
        
        return chunks, version_id
    
    def get_collection_stats(self) -> dict:
        """Get statistics about the collection."""
        count = self.collection.count()
        return {
            "total_documents": count,
            "collection_name": self.collection.name
        }
