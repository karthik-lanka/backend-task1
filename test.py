import requests

files = {"file": open("test.txt", "rb")}
data = {"questions": "What is this document about?"}

r = requests.post("http://localhost:5000/rag/upload_and_query", files=files, data=data)
print(r.json())
