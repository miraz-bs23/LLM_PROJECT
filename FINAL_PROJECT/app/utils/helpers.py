"""
Helper utilities for the Generic RAG Knowledge Query System
"""
import hashlib
import os
from pathlib import Path
from typing import List, Dict, Any
import aiofiles

async def calculate_file_hash(file_path: str) -> str:
    """Calculate MD5 hash of a file for duplicate detection"""
    hash_md5 = hashlib.md5()
    async with aiofiles.open(file_path, 'rb') as f:
        async for chunk in f:
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def get_file_extension(filename: str) -> str:
    """Get file extension in lowercase"""
    return Path(filename).suffix.lower()

def is_allowed_file_type(filename: str, allowed_extensions: List[str]) -> bool:
    """Check if file type is allowed"""
    ext = get_file_extension(filename).lstrip('.')
    return ext in allowed_extensions

def format_file_size(size_bytes: int) -> str:
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024
        i += 1
    
    return f"{size_bytes:.1f} {size_names[i]}"

def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe storage"""
    # Remove or replace unsafe characters
    unsafe_chars = '<>:"/\\|?*'
    for char in unsafe_chars:
        filename = filename.replace(char, '_')
    
    # Limit filename length
    name, ext = os.path.splitext(filename)
    if len(name) > 100:
        name = name[:100]
    
    return name + ext

def create_response(status: str, message: str, data: Any = None) -> Dict[str, Any]:
    """Create standardized API response"""
    response = {
        "status": status,
        "message": message
    }
    
    if data is not None:
        response["data"] = data
    
    return response

def validate_query(query: str) -> bool:
    """Validate user query"""
    if not query or not query.strip():
        return False
    
    if len(query.strip()) < 3:
        return False
    
    return True
