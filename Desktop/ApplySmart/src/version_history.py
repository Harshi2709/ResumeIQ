"""Version history management using ChromaDB metadata."""

import chromadb
from chromadb.config import Settings
from datetime import datetime
from typing import Optional


class VersionHistory:
    """Manage resume version history."""
    
    def __init__(self):
        """Initialize version history manager."""
        self.client = chromadb.PersistentClient(
            path="./chroma_db",
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create versions collection
        self.versions_collection = self.client.get_or_create_collection(
            name="resume_versions",
            metadata={"description": "Resume version metadata"}
        )
    
    def save_version(
        self,
        version_id: str,
        company: str,
        role: str,
        ats_score: int,
        match_score: int,
        tailored_resume: dict,
        gap_report: dict,
        ats_report: dict,
        cover_letters: dict
    ) -> None:
        """
        Save a resume version with all agent outputs.
        
        Args:
            version_id: Unique version identifier
            company: Company name
            role: Job role
            ats_score: ATS compatibility score
            match_score: Overall match score
            tailored_resume: Tailored resume data
            gap_report: Skill gap report
            ats_report: ATS analysis report
            cover_letters: Cover letter variants
        """
        metadata = {
            "version_id": version_id,
            "jd_company": company,
            "jd_role": role,
            "created_at": datetime.now().isoformat(),
            "ats_score": ats_score,
            "match_score": match_score
        }
        
        # Store as document with metadata
        # We'll store a summary as the document text
        summary = f"Resume version for {company} - {role}"
        
        # Store full data as JSON string in metadata (ChromaDB supports this)
        import json
        metadata["tailored_resume"] = json.dumps(tailored_resume)
        metadata["gap_report"] = json.dumps(gap_report)
        metadata["ats_report"] = json.dumps(ats_report)
        metadata["cover_letters"] = json.dumps(cover_letters)
        
        self.versions_collection.upsert(
            documents=[summary],
            metadatas=[metadata],
            ids=[version_id]
        )
    
    def list_versions(self) -> list[dict]:
        """
        List all saved versions.
        
        Returns:
            List of version metadata dicts
        """
        try:
            results = self.versions_collection.get()
            
            if not results or not results['metadatas']:
                return []
            
            versions = []
            for metadata in results['metadatas']:
                versions.append({
                    "version_id": metadata.get("version_id"),
                    "company": metadata.get("jd_company"),
                    "role": metadata.get("jd_role"),
                    "ats_score": metadata.get("ats_score"),
                    "match_score": metadata.get("match_score"),
                    "created_at": metadata.get("created_at")
                })
            
            # Sort by created_at descending
            versions.sort(key=lambda x: x.get("created_at", ""), reverse=True)
            
            return versions
            
        except Exception as e:
            print(f"Error listing versions: {e}")
            return []
    
    def load_version(self, version_id: str) -> Optional[dict]:
        """
        Load a specific version.
        
        Args:
            version_id: Version ID to load
            
        Returns:
            Dict with all version data or None if not found
        """
        try:
            results = self.versions_collection.get(ids=[version_id])
            
            if not results or not results['metadatas']:
                return None
            
            metadata = results['metadatas'][0]
            
            # Parse JSON strings back to dicts
            import json
            return {
                "version_id": metadata.get("version_id"),
                "company": metadata.get("jd_company"),
                "role": metadata.get("jd_role"),
                "ats_score": metadata.get("ats_score"),
                "match_score": metadata.get("match_score"),
                "created_at": metadata.get("created_at"),
                "tailored_resume": json.loads(metadata.get("tailored_resume", "{}")),
                "gap_report": json.loads(metadata.get("gap_report", "{}")),
                "ats_report": json.loads(metadata.get("ats_report", "{}")),
                "cover_letters": json.loads(metadata.get("cover_letters", "{}"))
            }
            
        except Exception as e:
            print(f"Error loading version: {e}")
            return None
    
    def delete_version(self, version_id: str) -> bool:
        """
        Delete a version.
        
        Args:
            version_id: Version ID to delete
            
        Returns:
            True if successful, False otherwise
        """
        try:
            self.versions_collection.delete(ids=[version_id])
            return True
        except Exception as e:
            print(f"Error deleting version: {e}")
            return False
