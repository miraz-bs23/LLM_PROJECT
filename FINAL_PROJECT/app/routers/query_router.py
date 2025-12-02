"""
Query router for handling knowledge base queries
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any

from app.services.retriever import retriever_service
from app.utils.helpers import create_response, validate_query

router = APIRouter()

class QueryRequest(BaseModel):
    """Request model for knowledge base queries"""
    query: str

class QueryResponse(BaseModel):
    """Response model for knowledge base queries"""
    status: str
    answer: str
    sources: list
    query: str
    chunks_used: int

@router.post("/", response_model=Dict[str, Any])
async def query_knowledge_base(request: QueryRequest):
    """
    Query the knowledge base using natural language
    
    - **query**: The question or query to search for in the uploaded documents
    
    Returns:
    - **answer**: Generated answer based on the relevant document chunks
    - **sources**: List of source files that contributed to the answer
    - **chunks_used**: Number of document chunks used to generate the answer
    """
    try:
        # Validate query
        if not validate_query(request.query):
            raise HTTPException(
                status_code=400,
                detail="Query must be at least 3 characters long and not empty"
            )
        
        print(f"🔍 Processing query: {request.query}")
        
        # Query the knowledge base
        result = await retriever_service.query_knowledge_base(request.query)
        
        if result["status"] == "success":
            return create_response(
                status="success",
                message="Query processed successfully",
                data={
                    "answer": result["answer"],
                    "sources": result["sources"],
                    "query": result["query"],
                    "chunks_used": result["chunks_used"]
                }
            )
        else:
            return create_response(
                status="error",
                message="Query processing failed",
                data={
                    "answer": result["answer"],
                    "sources": result["sources"],
                    "query": result["query"],
                    "chunks_used": result["chunks_used"]
                }
            )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Query error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

@router.get("/stats")
async def get_knowledge_base_stats():
    """
    Get statistics about the knowledge base
    
    Returns information about the number of documents, processed files, and readiness status
    """
    try:
        stats = retriever_service.get_knowledge_base_stats()
        
        return create_response(
            status="success",
            message="Knowledge base statistics retrieved successfully",
            data=stats
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving knowledge base stats: {str(e)}"
        )
