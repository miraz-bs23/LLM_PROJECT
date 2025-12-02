#!/usr/bin/env python3
"""
Script to reprocess failed files after API key fix
"""
import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

def reupload_file(file_path):
    """Re-upload a file to trigger reprocessing"""
    print(f"🔄 Re-uploading: {file_path}")
    try:
        with open(file_path, 'rb') as f:
            files = {'file': (Path(file_path).name, f)}
            response = requests.post(f"{BASE_URL}/upload/", files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Upload successful: {data['message']}")
            return True
        else:
            print(f"❌ Upload failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Upload error: {e}")
        return False

def test_query(query_text):
    """Test a query against the knowledge base"""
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
            print(f"   Answer: {data['data']['answer'][:300]}...")
            print(f"   Sources: {len(data['data']['sources'])} files")
            print(f"   Chunks used: {data['data']['chunks_used']}")
            return True
        else:
            print(f"❌ Query failed: {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"❌ Query error: {e}")
        return False

def main():
    print("🔄 Reprocessing Files with Correct API Key")
    print("=" * 50)
    
    # Check if files exist in uploaded_files directory
    uploaded_dir = Path("uploaded_files")
    if uploaded_dir.exists():
        files_to_reprocess = list(uploaded_dir.glob("*.csv")) + list(uploaded_dir.glob("*.xlsx"))
        
        print(f"📁 Found {len(files_to_reprocess)} files to reprocess:")
        for file_path in files_to_reprocess:
            print(f"   - {file_path.name}")
        
        print("\n🔄 Re-uploading files...")
        successful_uploads = 0
        
        for file_path in files_to_reprocess:
            if reupload_file(file_path):
                successful_uploads += 1
            time.sleep(2)  # Wait between uploads
        
        print(f"\n✅ Successfully re-uploaded {successful_uploads} files")
        
        # Wait for processing
        print("\n⏳ Waiting for processing...")
        time.sleep(10)
        
        # Test queries if files were processed
        if successful_uploads > 0:
            print("\n🤖 Testing sample queries...")
            sample_queries = [
                "What data is available in the uploaded files?",
                "Can you summarize the content?",
                "What are the main topics covered?"
            ]
            
            for i, query in enumerate(sample_queries, 1):
                print(f"\n📝 Query {i}:")
                test_query(query)
                time.sleep(2)
    
    else:
        print("❌ No uploaded_files directory found")
    
    print("\n" + "=" * 50)
    print("🎉 Reprocessing Complete!")
    print("💡 Visit http://localhost:8000/docs to test more queries")

if __name__ == "__main__":
    main()
