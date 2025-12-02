"""
Embedder service for storing documents in ChromaDB
"""
import os
import json
from typing import List, Dict, Any
from pathlib import Path
from datetime import datetime

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_core.documents import Document

from app.utils.config import (
    OPENAI_API_KEY, CHROMA_DB_PATH, COLLECTION_NAME,
    CHUNK_SIZE, CHUNK_OVERLAP
)

class EmbedderService:
    """Service for embedding and storing documents in ChromaDB"""
    
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=CHUNK_SIZE,
            chunk_overlap=CHUNK_OVERLAP,
            length_function=len
        )
        self.vectorstore = None
        self.processed_files_path = Path(CHROMA_DB_PATH) / "processed_files.json"
        self.processed_files = self._load_processed_files()
        
    def _load_processed_files(self) -> Dict[str, Any]:
        """Load processed files tracking data"""
        try:
            if self.processed_files_path.exists():
                with open(self.processed_files_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            print(f"Warning: Could not load processed files data: {e}")
        return {}
    
    def _save_processed_files(self):
        """Save processed files tracking data"""
        try:
            self.processed_files_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.processed_files_path, 'w') as f:
                json.dump(self.processed_files, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save processed files data: {e}")
    
    def _get_or_create_vectorstore(self):
        """Get existing vectorstore or create new one"""
        if self.vectorstore is None:
            try:
                # Try to load existing vectorstore
                self.vectorstore = Chroma(
                    collection_name=COLLECTION_NAME,
                    embedding_function=self.embeddings,
                    persist_directory=CHROMA_DB_PATH
                )
                print(f"✅ Loaded existing ChromaDB collection: {COLLECTION_NAME}")
            except Exception as e:
                print(f"Creating new ChromaDB collection: {COLLECTION_NAME}")
                self.vectorstore = Chroma(
                    collection_name=COLLECTION_NAME,
                    embedding_function=self.embeddings,
                    persist_directory=CHROMA_DB_PATH
                )
        
        return self.vectorstore
    
    def is_file_processed(self, filename: str, file_hash: str) -> bool:
        """Check if file has already been processed"""
        if filename in self.processed_files:
            return self.processed_files[filename].get('hash') == file_hash
        return False
    
    async def store_embeddings(self, documents: List[Document], filename: str, file_hash: str) -> Dict[str, Any]:
        """Store document embeddings in ChromaDB"""
        try:
            # Check if file already processed
            if self.is_file_processed(filename, file_hash):
                return {
                    "status": "skipped",
                    "message": f"File {filename} already processed",
                    "chunks_created": 0
                }
            
            print(f"📄 Processing document: {filename}")
            
            # Split documents into chunks
            chunks = self.text_splitter.split_documents(documents)
            print(f"📝 Created {len(chunks)} text chunks")
            
            # Add metadata to chunks
            for i, chunk in enumerate(chunks):
                chunk.metadata.update({
                    "source_file": filename,
                    "chunk_id": i,
                    "file_hash": file_hash,
                    "processed_at": datetime.now().isoformat()
                })
            
            # Get or create vectorstore
            vectorstore = self._get_or_create_vectorstore()
            
            # Add documents to vectorstore
            vectorstore.add_documents(chunks)
            
            # Update processed files tracking
            self.processed_files[filename] = {
                "hash": file_hash,
                "processed_at": datetime.now().isoformat(),
                "chunks_count": len(chunks),
                "status": "completed"
            }
            self._save_processed_files()
            
            print(f"✅ Successfully embedded {len(chunks)} chunks from {filename}")
            
            return {
                "status": "success",
                "message": f"Successfully processed {filename}",
                "chunks_created": len(chunks)
            }
            
        except Exception as e:
            print(f"❌ Error processing {filename}: {str(e)}")
            # Update processed files with error status
            self.processed_files[filename] = {
                "hash": file_hash,
                "processed_at": datetime.now().isoformat(),
                "status": "error",
                "error": str(e)
            }
            self._save_processed_files()
            
            raise Exception(f"Failed to process {filename}: {str(e)}")
    
    def get_vectorstore(self):
        """Get the vectorstore instance"""
        return self._get_or_create_vectorstore()
    
    def get_processed_files_info(self) -> Dict[str, Any]:
        """Get information about processed files"""
        return {
            "total_files": len(self.processed_files),
            "successful_files": len([f for f in self.processed_files.values() if f.get("status") == "completed"]),
            "failed_files": len([f for f in self.processed_files.values() if f.get("status") == "error"]),
            "files": self.processed_files
        }

# Global embedder service instance
embedder_service = EmbedderService()
