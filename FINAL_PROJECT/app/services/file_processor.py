"""
File processor service for handling multiple document types
"""
import os
import hashlib
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd
import aiofiles

from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document

from app.utils.config import UPLOAD_DIR, ALLOWED_EXTENSIONS, MAX_FILE_SIZE_MB
from app.utils.helpers import get_file_extension, is_allowed_file_type, sanitize_filename
from app.services.embedder import embedder_service

class FileProcessorService:
    """Service for processing different file types and extracting text"""
    
    def __init__(self):
        self.upload_dir = Path(UPLOAD_DIR)
        self.upload_dir.mkdir(exist_ok=True)
    
    async def calculate_file_hash(self, file_path: str) -> str:
        """Calculate MD5 hash of a file for duplicate detection"""
        hash_md5 = hashlib.md5()
        async with aiofiles.open(file_path, 'rb') as f:
            async for chunk in f:
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def validate_file(self, filename: str, file_size: int) -> Dict[str, Any]:
        """Validate uploaded file"""
        # Check file extension
        if not is_allowed_file_type(filename, ALLOWED_EXTENSIONS):
            return {
                "valid": False,
                "error": f"File type not supported. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}"
            }
        
        # Check file size (convert MB to bytes)
        max_size_bytes = MAX_FILE_SIZE_MB * 1024 * 1024
        if file_size > max_size_bytes:
            return {
                "valid": False,
                "error": f"File size exceeds maximum allowed size of {MAX_FILE_SIZE_MB}MB"
            }
        
        return {"valid": True}
    
    async def save_uploaded_file(self, file_content: bytes, filename: str) -> str:
        """Save uploaded file to disk"""
        # Sanitize filename
        safe_filename = sanitize_filename(filename)
        file_path = self.upload_dir / safe_filename
        
        # Handle duplicate filenames
        counter = 1
        original_path = file_path
        while file_path.exists():
            name_part = original_path.stem
            ext_part = original_path.suffix
            file_path = self.upload_dir / f"{name_part}_{counter}{ext_part}"
            counter += 1
        
        # Save file
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        return str(file_path)
    
    def extract_text_from_pdf(self, file_path: str) -> List[Document]:
        """Extract text from PDF file"""
        try:
            loader = PyPDFLoader(file_path)
            documents = loader.load()
            print(f"📄 Extracted {len(documents)} pages from PDF")
            return documents
        except Exception as e:
            raise Exception(f"Failed to extract text from PDF: {str(e)}")
    
    def extract_text_from_csv(self, file_path: str) -> List[Document]:
        """Extract text from CSV file"""
        try:
            df = pd.read_csv(file_path)
            
            # Convert DataFrame to string representation
            text_content = df.to_string(index=False)
            
            # Create document with metadata (ChromaDB compatible)
            document = Document(
                page_content=text_content,
                metadata={
                    "source": os.path.basename(file_path),
                    "file_type": "csv",
                    "rows": len(df),
                    "columns": len(df.columns),
                    "column_names_str": ", ".join(str(col) for col in df.columns)  # Convert list to string
                }
            )
            
            print(f"📊 Extracted CSV with {len(df)} rows and {len(df.columns)} columns")
            return [document]
            
        except Exception as e:
            raise Exception(f"Failed to extract text from CSV: {str(e)}")
    
    def extract_text_from_xlsx(self, file_path: str) -> List[Document]:
        """Extract text from XLSX file"""
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(file_path)
            documents = []
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                
                # Convert DataFrame to string representation
                text_content = f"Sheet: {sheet_name}\n\n{df.to_string(index=False)}"
                
                # Create document with metadata (ChromaDB compatible)
                document = Document(
                    page_content=text_content,
                    metadata={
                        "source": os.path.basename(file_path),
                        "file_type": "xlsx",
                        "sheet_name": sheet_name,
                        "rows": len(df),
                        "columns": len(df.columns),
                        "column_names_str": ", ".join(str(col) for col in df.columns)  # Convert list to string
                    }
                )
                
                documents.append(document)
            
            print(f"📈 Extracted XLSX with {len(documents)} sheets")
            return documents
            
        except Exception as e:
            raise Exception(f"Failed to extract text from XLSX: {str(e)}")
    
    def extract_text_from_file(self, file_path: str) -> List[Document]:
        """Extract text from file based on its type"""
        file_ext = get_file_extension(file_path).lstrip('.')
        
        if file_ext == 'pdf':
            return self.extract_text_from_pdf(file_path)
        elif file_ext == 'csv':
            return self.extract_text_from_csv(file_path)
        elif file_ext == 'xlsx':
            return self.extract_text_from_xlsx(file_path)
        else:
            raise Exception(f"Unsupported file type: {file_ext}")
    
    async def process_file_and_store(self, file_content: bytes, filename: str) -> Dict[str, Any]:
        """Process uploaded file and store embeddings"""
        try:
            # Validate file
            file_size = len(file_content)
            validation = self.validate_file(filename, file_size)
            if not validation["valid"]:
                return {
                    "status": "error",
                    "message": validation["error"]
                }
            
            # Save file
            file_path = await self.save_uploaded_file(file_content, filename)
            print(f"💾 Saved file: {file_path}")
            
            # Calculate file hash
            file_hash = await self.calculate_file_hash(file_path)
            
            # Extract text from file
            documents = self.extract_text_from_file(file_path)
            
            # Store embeddings
            embedding_result = await embedder_service.store_embeddings(
                documents, filename, file_hash
            )
            
            return {
                "status": "success",
                "message": f"Successfully processed {filename}",
                "file_path": file_path,
                "file_hash": file_hash,
                "embedding_result": embedding_result
            }
            
        except Exception as e:
            print(f"❌ Error processing file {filename}: {str(e)}")
            return {
                "status": "error",
                "message": f"Failed to process {filename}: {str(e)}"
            }

# Global file processor service instance
file_processor_service = FileProcessorService()
