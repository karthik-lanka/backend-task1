import requests
import os
import time

BASE_URL = "http://0.0.0.0:5000"

def test_rag_flow():
    print("--- Starting End-to-End RAG Test ---")
    
    # 1. Upload
    print("\n1. Testing /rag/upload...")
    with open("test.txt", "rb") as f:
        files = {"file": ("test.txt", f, "text/plain")}
        data = {"doc_id": "test_doc_id"}
        try:
            response = requests.post(f"{BASE_URL}/rag/upload", files=files, data=data)
            print(f"Status Code: {response.status_code}")
            print(f"Response: {response.json()}")
            if response.status_code != 200:
                print("Upload failed!")
                return
        except Exception as e:
            print(f"Error during upload: {e}")
            return

    # Wait a bit for indexing
    time.sleep(2)

    # 2. Query
    print("\n2. Testing /rag/query...")
    query_data = {
        "question": "What is the capital of France and what is its population?",
        "doc_id": "test_doc_id"
    }
    try:
        response = requests.post(f"{BASE_URL}/rag/query", json=query_data)
        print(f"Status Code: {response.status_code}")
        result = response.json()
        print(f"Answer: {result.get('answer')}")
        print(f"Context Found: {len(result.get('source_chunks', []))} chunks")
    except Exception as e:
        print(f"Error during query: {e}")
        return

    print("\n--- End-to-End RAG Test Complete ---")

if __name__ == "__main__":
    test_rag_flow()
