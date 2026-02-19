import os
import shutil
import tempfile
from fastapi import UploadFile, HTTPException
from dotenv import load_dotenv
from langsmith import traceable

load_dotenv()


import google.generativeai as genai
from PIL import Image


genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


flash_model = genai.GenerativeModel('gemini-flash-latest')


from langchain_community.document_loaders import PyPDFLoader
from pptx import Presentation


@traceable(name="File_Ingestion_&_OCR", run_type="tool")
async def ingest_file(file: UploadFile) -> str:
    
    suffix = os.path.splitext(file.filename)[1].lower()
    
   
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp_file:
        shutil.copyfileobj(file.file, tmp_file)
        tmp_path = tmp_file.name

    try:
        text_content = ""

        
        if suffix in [".ppt", ".pptx"]:
            prs = Presentation(tmp_path)
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        text_content += shape.text + "\n"

       
        elif suffix == ".pdf":
            loader = PyPDFLoader(tmp_path)
            docs = loader.load()
            for doc in docs:
                text_content += doc.page_content + "\n\n"

        
        elif suffix in [".jpg", ".jpeg", ".png", ".webp"]:
            
            img = Image.open(tmp_path)
            
            
            prompt = (
                "Analyze this image for marketing intelligence.\n"
                "Tasks:\n"
                "1. Extract ALL visible text exactly as written (preserve wording, capitalization, and layout order).\n"
                "2. Describe key visual elements relevant to marketing, including:\n"
                "   - colors and visual style\n"
                "   - main objects or subjects\n"
                "   - composition and layout\n"
                "   - overall mood or emotional tone\n"
                "   - branding or design cues if present\n\n"
                "Output format:\n"
                "Text: [exact extracted text]\n"
                "Description: [concise marketing-focused visual analysis]"
                )

            
            response = flash_model.generate_content([prompt, img])
            text_content = response.text

        else:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        return text_content.strip()

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

    finally:
        
        if os.path.exists(tmp_path):
            os.remove(tmp_path)