import docx2txt
from fastapi import UploadFile
import io
import os

async def extract_text_from_docx(file: UploadFile) -> str:
    content = await file.read()
    # docx2txt expects a file path or file-like object?
    # docx2txt.process(file_path)
    # Let's save it temporarily to disk because docx2txt might need a path or we can use a temp file
    
    temp_filename = f"/tmp/{file.filename}"
    with open(temp_filename, "wb") as f:
        f.write(content)
        
    try:
        text = docx2txt.process(temp_filename)
    finally:
        if os.path.exists(temp_filename):
            os.remove(temp_filename)
            
    return text
