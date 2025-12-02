#!/usr/bin/env python3
"""
Test script for the Generic RAG Knowledge Query System API
"""
import requests
import json
import time
from pathlib import Path

# API base URL
BASE_URL = "http://localhost:8001"

def test_health_check():
    """Test the health check endpoint"""
    print("🔍 Testing health check...")
    try:
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data['message']}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_upload_file(file_path):
    """Test file upload endpoint"""
    print(f"📤 Testing file upload: {file_path}")
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (Path(file_path).name, f, 'text/plain')}
            response = requests.post(f"{BASE_URL}/upload/", files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Upload successful: {data['message']}")
            print(f"   File: {data['data']['filename']}")
            print(f"   Size: {data['data']['file_size']}")
            return True
        else:
            print(f"❌ Upload failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Upload error: {e}")
        return False

def test_query(query_text):
    """Test query endpoint"""
    print(f"🤔 Testing query: '{query_text}'")
    try:
        payload = {"query": query_text}
        response = requests.post(
            f"{BASE_URL}/query/", 
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Query successful!")
            print(f"   Answer: {data['data']['answer'][:200]}...")
            print(f"   Sources: {len(data['data']['sources'])} files")
            print(f"   Chunks used: {data['data']['chunks_used']}")
            return True
        else:
            print(f"❌ Query failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Query error: {e}")
        return False

def test_knowledge_base_stats():
    """Test knowledge base statistics endpoint"""
    print("📊 Testing knowledge base stats...")
    try:
        response = requests.get(f"{BASE_URL}/query/stats")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Stats retrieved successfully!")
            print(f"   Total documents: {data['data']['total_documents']}")
            print(f"   Processed files: {data['data']['processed_files']}")
            return True
        else:
            print(f"❌ Stats failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Stats error: {e}")
        return False

def main():
    """Main test function"""
    print("🚀 Starting API Tests for Generic RAG Knowledge Query System")
    print("=" * 60)
    
    # Test 1: Health check
    if not test_health_check():
        print("❌ Health check failed, stopping tests")
        return
    
    print("\n" + "-" * 40)
    
    # Test 2: Upload sample files
    sample_files = [
        "sample_company_report.txt",
        "sample_sales_data.csv"
    ]
    
    uploaded_files = 0
    for file_path in sample_files:
        if Path(file_path).exists():
            if test_upload_file(file_path):
                uploaded_files += 1
            time.sleep(2)  # Wait between uploads
        else:
            print(f"⚠️  Sample file not found: {file_path}")
    
    print(f"\n📁 Uploaded {uploaded_files} files successfully")
    
    # Wait for processing
    print("\n⏳ Waiting for file processing...")
    time.sleep(5)
    
    print("\n" + "-" * 40)
    
    # Test 3: Knowledge base stats
    test_knowledge_base_stats()
    
    print("\n" + "-" * 40)
    
    # Test 4: Sample queries
    if uploaded_files > 0:
        sample_queries = [
            "What was ACME Corporation's total revenue in 2024?",
            "How many employees does ACME have?",
            "What are the sales figures for ACME Widget Pro?",
            "Which regions did ACME expand to?",
            "What was the profit margin for the company?"
        ]
        
        print("🤖 Testing sample queries...")
        for i, query in enumerate(sample_queries, 1):
            print(f"\n📝 Query {i}:")
            test_query(query)
            time.sleep(2)  # Wait between queries
    
    print("\n" + "=" * 60)
    print("🎉 API Testing Complete!")
    print("💡 Visit http://localhost:8001/docs for interactive API documentation")

if __name__ == "__main__":
    main()
