"""
Main FastAPI application for the Generic RAG Knowledge Query System
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn

from app.routers import upload_router, query_router
from app.utils.config import APP_NAME, APP_VERSION, DEBUG
from app.utils.helpers import create_response

# Initialize FastAPI app
app = FastAPI(
    title=APP_NAME,
    description="A FastAPI-based system for uploading and querying multiple document types using RAG",
    version=APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify actual origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload_router.router, prefix="/upload", tags=["Upload"])
app.include_router(query_router.router, prefix="/query", tags=["Query"])

@app.get("/")
async def root():
    """
    Root endpoint - Health check and API information
    """
    return create_response(
        status="success",
        message=f"{APP_NAME} is running 🚀",
        data={
            "version": APP_VERSION,
            "endpoints": {
                "upload_file": "POST /upload/",
                "upload_status": "GET /upload/status",
                "query_knowledge_base": "POST /query/",
                "knowledge_base_stats": "GET /query/stats",
                "health_check": "GET /health",
                "api_docs": "GET /docs",
                "redoc_docs": "GET /redoc"
            }
        }
    )

@app.get("/health")
async def health_check():
    """
    Detailed health check endpoint
    """
    try:
        from app.utils.config import OPENAI_API_KEY
        from app.services.retriever import retriever_service
        
        # Check if OpenAI API key is configured
        openai_configured = bool(OPENAI_API_KEY and OPENAI_API_KEY != "your-openai-api-key-here")
        
        # Get knowledge base stats
        kb_stats = retriever_service.get_knowledge_base_stats()
        
        health_status = {
            "status": "healthy",
            "openai_configured": openai_configured,
            "knowledge_base_ready": kb_stats.get("ready_for_queries", False),
            "total_documents": kb_stats.get("total_documents", 0),
            "processed_files": kb_stats.get("processed_files", 0)
        }
        
        return create_response(
            status="success",
            message="System health check completed",
            data=health_status
        )
    
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content=create_response(
                status="error",
                message=f"Health check failed: {str(e)}"
            )
        )

@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Custom 404 handler"""
    return JSONResponse(
        status_code=404,
        content=create_response(
            status="error",
            message="Endpoint not found. Check /docs for available endpoints."
        )
    )

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Custom 500 handler"""
    return JSONResponse(
        status_code=500,
        content=create_response(
            status="error",
            message="Internal server error occurred."
        )
    )

if __name__ == "__main__":
    print(f"🚀 Starting {APP_NAME} v{APP_VERSION}")
    print("📖 API Documentation: http://localhost:8000/docs")
    print("🔍 Alternative Docs: http://localhost:8000/redoc")
    print("💡 Health Check: http://localhost:8000/health")
    print("-" * 50)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=DEBUG,
        log_level="info"
    )
