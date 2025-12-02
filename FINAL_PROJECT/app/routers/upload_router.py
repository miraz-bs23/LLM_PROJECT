"""
Upload router for handling file uploads
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Dict, Any

from app.services.file_processor import file_processor_service
from app.utils.helpers import create_response, format_file_size
from pydantic import BaseModel
router = APIRouter()


# ✅ Define Base64Data before using it
class Base64Data(BaseModel):
    data: str  # base64 encoded string

@router.post("/", response_model=Dict[str, Any])
async def upload_file(file: UploadFile = File(...)):
    """
    Upload and process a document file (PDF, CSV, XLSX)
    
    - **file**: The file to upload and process
    
    Returns:
    - Success: File processing status and embedding information
    - Error: Error message and details
    """
    try:
        if not file.filename:
            raise HTTPException(
                status_code=400,
                detail="No file provided"
            )
        
        # Read file content
        file_content = await file.read()
        file_size = len(file_content)
        
        print(f"📤 Received file: {file.filename} ({format_file_size(file_size)})")
        
        # Process file and store embeddings
        result = await file_processor_service.process_file_and_store(
            file_content, file.filename
        )
        
        if result["status"] == "success":
            return create_response(
                status="success",
                message=result["message"],
                data={
                    "filename": file.filename,
                    "file_size": format_file_size(file_size),
                    "file_hash": result["file_hash"],
                    "embedding_result": result["embedding_result"]
                }
            )
        else:
            raise HTTPException(
                status_code=400,
                detail=result["message"]
            )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Upload error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
import base64

# ✅ Input model — just a plain string
class StringData(BaseModel):
    data: str

@router.post("/upload-base64")
async def upload_base64(payload: StringData):
    """
    Accepts a plain string and prints it.
    """
    try:
        text = payload.data
        print("Received string content:")
        print(text)

        return {"status": "success", "message": "String data processed successfully."}
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing string data: {str(e)}"
        )


@router.get("/status")
async def get_upload_status():
    """
    Get status of uploaded and processed files
    
    Returns information about all processed files and their status
    """
    try:
        from app.services.embedder import embedder_service
        
        processed_files_info = embedder_service.get_processed_files_info()
        
        return create_response(
            status="success",
            message="Upload status retrieved successfully",
            data=processed_files_info
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving upload status: {str(e)}"
        )
