import uuid
from fastapi import FastAPI, UploadFile, File, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import asyncio

from services.ingestion import ingest_file
from services.rag_pipeline import process_and_store_document
from services.llm_engine import generate_marketing_analysis, chat_with_document

import io
import base64
from services.creative_engine import generate_ad_image 

app = FastAPI(title="AdFlow API - Phase 1")


origins = [
    "http://localhost:5173",  # React Default
    "http://localhost:3000",  # Alternative
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    query: str
    session_id: str

class InitSessionResponse(BaseModel):
    session_id: str



@app.get("/")
def home():
    return {"message": "AdFlow AI Backend is Live 🚀"}

@app.get("/api/session", response_model=InitSessionResponse)
def create_session():
    """
    Generates a unique Session ID for the user.
    Frontend should call this once on load and store it.
    """
    return {"session_id": str(uuid.uuid4())}

@app.post("/api/ingest")
async def ingest_document(
    file: UploadFile = File(...),
    session_id: str = Body(default="default_session") 
    # Note: We use Body for session_id because UploadFile prevents using Pydantic models directly
):
    """
    MASTER ENDPOINT:
    1.  Ingests the file (PDF/PPT/Image).
    2.  Stores it in Vector DB (RAG Memory).
    3.  Triggers 'Mode 1': Instant Marketing Analysis.
    """
    try:
       
        text_content = await ingest_file(file)
        
        if not text_content:
            raise HTTPException(status_code=400, detail="Could not extract text from file.")
        
        store_response, analysis_report = await asyncio.gather(
            process_and_store_document(text_content, file.filename),
            generate_marketing_analysis(text_content)
        )
        
        return {
            "filename": file.filename,
            "status": "processed",
            "rag_status": store_response,
            "analysis": analysis_report 
        }

    except Exception as e:
        print(f"Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat_endpoint(request: ChatRequest):
    """
    Mode 2: Interactive Chat.
    Uses RAG to answer questions based on the uploaded content.
    """
    try:
        
        answer = await chat_with_document(request.query, request.session_id)
        
        return {
            "answer": answer,
            "session_id": request.session_id
        }
    except Exception as e:
        print(f"Chat Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
class ImageGenRequest(BaseModel):
    prompt: str
    session_id: str 
    
    
@app.post("/api/generate-image")
async def generate_image_endpoint(request: ImageGenRequest):
    """
    Generates an ad creative based on a text prompt.
    Returns a base64 encoded image string.
    """
    try:
        print(f"Generating image for prompt: {request.prompt}")
        
        
        pil_image = generate_ad_image(request.prompt)

        buffered = io.BytesIO()
        pil_image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")
        
        
        final_image_data = f"data:image/png;base64,{img_str}"

        return {
            "status": "success",
            "image_data": final_image_data
        }

    except Exception as e:
        print(f"Generation Error: {e}")
    
        if "estimated_time" in str(e):
             raise HTTPException(status_code=503, detail="Model is loading. Please try again in 30 seconds.")
        raise HTTPException(status_code=500, detail=str(e))
    
    