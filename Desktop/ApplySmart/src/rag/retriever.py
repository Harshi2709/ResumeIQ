"""Semantic retrieval from ChromaDB."""

import chromadb
from chromadb.config import Settings
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from typing import Optional


class ResumeRetriever:
    """Retrieve relevant resume chunks from ChromaDB."""
    
    def __init__(self, api_key: str):
        """
        Initialize retriever.
        
        Args:
            api_key: Google Gemini API key
        """
        self.embeddings = GoogleGenerativeAIEmbeddings(
            model="models/embedding-001",
            google_api_key=api_key
        )
        
        # Connect to existing ChromaDB
        self.client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(anonymized_telemetry=False)
        )
        
        self.collection = self.client.get_or_create_collection(
            name="resume_iq_store"
        )
    
    def retrieve(
        self,
        query: str,
        version_id: Optional[str] = None,
        n_results: int = 5
    ) -> list[str]:
        """
        Retrieve relevant resume chunks.
        
        Args:
            query: Search query
            version_id: Optional version ID to filter by
            n_results: Number of results to return
            
        Returns:
            List of relevant text chunks
        """
        # Generate query embedding
        query_embedding = self.embeddings.embed_query(query)
        
        # Build where filter if version_id provided
        where_filter = None
        if version_id:
            where_filter = {"version_id": version_id}
        
        # Query ChromaDB
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
            where=where_filter
        )
        
        # Extract documents
        if results and results['documents']:
            return results['documents'][0]
        
        return []
    
    def get_all_chunks(self, version_id: str) -> list[str]:
        """
        Get all chunks for a specific version.
        
        Args:
            version_id: Version ID to retrieve
            
        Returns:
            List of all chunks for this version
        """
        results = self.collection.get(
            where={"version_id": version_id}
        )
        
        if results and results['documents']:
            # Sort by chunk_index if available
            docs_with_meta = list(zip(results['documents'], results['metadatas']))
            docs_with_meta.sort(key=lambda x: x[1].get('chunk_index', 0))
            return [doc for doc, _ in docs_with_meta]
        
        return []
