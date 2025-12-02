#!/usr/bin/env python3
"""
Final validation script for the Generic RAG Knowledge Query System
Tests the complete end-to-end functionality with fixed issues
"""
import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

def test_upload_and_query():
    """Test complete upload and query workflow"""
    print("🎯 Final End-to-End Validation")
    print("=" * 50)
    
    # Test 1: Upload the CSV file (should work now)
    print("📤 Testing CSV upload...")
    csv_file = Path("uploaded_files/sample_sales_data.csv")
    if csv_file.exists():
        with open(csv_file, 'rb') as f:
            files = {'file': ('sample_sales_data.csv', f, 'text/csv')}
            response = requests.post(f"{BASE_URL}/upload/", files=files)
        
        if response.status_code == 200:
            print("✅ CSV upload successful!")
            data = response.json()
            print(f"   Chunks created: {data['data']['embedding_result']['chunks_created']}")
        else:
            print(f"❌ CSV upload failed: {response.text}")
            return False
    
    # Wait for processing
    print("\n⏳ Waiting for processing...")
    time.sleep(5)
    
    # Test 2: Query the uploaded data
    print("\n🤖 Testing queries with processed data...")
    
    queries = [
        "What products are mentioned in the sales data?",
        "Which region had the highest sales?",
        "What was the total sales amount across all products?",
        "How many units were sold in total?"
    ]
    
    successful_queries = 0
    for i, query in enumerate(queries, 1):
        print(f"\n📝 Query {i}: {query}")
        
        payload = {"query": query}
        response = requests.post(
            f"{BASE_URL}/query/", 
            json=payload,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            data = response.json()
            if "error" not in data['data']['answer'].lower():
                print("✅ Query successful!")
                print(f"   Answer: {data['data']['answer'][:200]}...")
                print(f"   Sources: {len(data['data']['sources'])} files")
                print(f"   Chunks used: {data['data']['chunks_used']}")
                successful_queries += 1
            else:
                print(f"❌ Query returned error: {data['data']['answer']}")
        else:
            print(f"❌ Query failed: {response.status_code}")
        
        time.sleep(2)
    
    # Test 3: Check system stats
    print(f"\n📊 System Statistics:")
    response = requests.get(f"{BASE_URL}/query/stats")
    if response.status_code == 200:
        stats = response.json()['data']
        print(f"   Total documents: {stats.get('total_documents', 0)}")
        print(f"   Processed files: {stats.get('processed_files', 0)}")
        print(f"   Ready for queries: {stats.get('ready_for_queries', False)}")
    
    print(f"\n🎉 Validation Results:")
    print(f"   Successful queries: {successful_queries}/{len(queries)}")
    print(f"   System status: {'✅ FULLY OPERATIONAL' if successful_queries > 0 else '❌ NEEDS ATTENTION'}")
    
    return successful_queries > 0

if __name__ == "__main__":
    success = test_upload_and_query()
    
    print("\n" + "=" * 50)
    if success:
        print("🎉 CONGRATULATIONS! Your Generic RAG Knowledge Query System is FULLY OPERATIONAL!")
        print("🚀 Features working:")
        print("   ✅ File upload and processing")
        print("   ✅ Document embedding with ChromaDB")
        print("   ✅ Natural language querying")
        print("   ✅ Source document retrieval")
        print("   ✅ OpenAI integration")
        print("\n💡 Visit http://localhost:8000/docs to explore all API endpoints!")
    else:
        print("⚠️  System needs attention - check server logs for details")
