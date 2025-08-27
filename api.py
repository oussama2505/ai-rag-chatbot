from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
from app import create_vectorstore, get_chatbot_chain
import shutil
from pathlib import Path

# Load environment variables
load_dotenv()

app = FastAPI(
    title=os.getenv("APP_TITLE", "Intelligent Knowledge-Base Chatbot"),
    description=os.getenv("APP_DESCRIPTION", "RAG-powered chatbot using LangChain, OpenAI, and FAISS"),
    version="1.0.0"
)

# Add CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class ChatRequest(BaseModel):
    message: str
    chat_history: Optional[List[tuple]] = []

class ChatResponse(BaseModel):
    answer: str
    sources: Optional[List[dict]] = []

class DocumentInfo(BaseModel):
    filename: str
    status: str
    message: str

# Global chat history (in production, use a database)
chat_histories = {}

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "message": "Intelligent Knowledge-Base Chatbot API",
        "status": "running",
        "endpoints": [
            "/chat - Send chat messages",
            "/upload - Upload documents",
            "/rebuild-vectorstore - Rebuild vector database",
            "/health - API health check"
        ]
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Chat with the RAG chatbot"""
    try:
        if not os.getenv("OPENAI_API_KEY"):
            raise HTTPException(
                status_code=500,
                detail="OpenAI API key not configured"
            )

        # Get or create chat history for this session
        session_id = request.chat_history or []
        if not session_id:
            chat_histories["default"] = []

        history = chat_histories.get("default", [])

        # Get chatbot response
        qa_chain = get_chatbot_chain()
        result = qa_chain({
            "question": request.message,
            "chat_history": history
        })

        answer = result["answer"]

        # Update chat history
        history.append((request.message, answer))
        chat_histories["default"] = history

        # Extract sources if available (would need to modify the chain to return source docs)
        sources = []

        return ChatResponse(
            answer=answer,
            sources=sources
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing chat request: {str(e)}"
        )

@app.post("/upload", response_model=DocumentInfo)
async def upload_document(file: UploadFile = File(...)):
    """Upload a document to the knowledge base"""
    try:
        # Validate file type
        allowed_extensions = {'.txt', '.md', '.pdf'}
        file_extension = Path(file.filename).suffix.lower()

        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type not supported. Allowed types: {', '.join(allowed_extensions)}"
            )

        # Save file to data directory
        data_dir = Path("./data")
        data_dir.mkdir(exist_ok=True)

        file_path = data_dir / file.filename

        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Rebuild vectorstore to include new document
        try:
            create_vectorstore()
            message = f"Document '{file.filename}' uploaded and indexed successfully"
        except Exception as e:
            # Remove the file if indexing fails
            if file_path.exists():
                file_path.unlink()
            raise HTTPException(
                status_code=500,
                detail=f"Document uploaded but indexing failed: {str(e)}"
            )

        return DocumentInfo(
            filename=file.filename,
            status="success",
            message=message
        )

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error uploading document: {str(e)}"
        )

@app.post("/rebuild-vectorstore")
async def rebuild_vectorstore():
    """Rebuild the vector database from all documents"""
    try:
        vectorstore = create_vectorstore()
        return {
            "message": "Vector database rebuilt successfully",
            "status": "success"
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error rebuilding vector database: {str(e)}"
        )

@app.get("/documents")
async def list_documents():
    """List all documents in the knowledge base"""
    try:
        data_dir = Path("./data")
        if not data_dir.exists():
            return {"documents": []}

        documents = []
        for file_path in data_dir.glob("*"):
            if file_path.is_file():
                documents.append({
                    "filename": file_path.name,
                    "size": file_path.stat().st_size,
                    "modified": file_path.stat().st_mtime
                })

        return {"documents": documents}

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error listing documents: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
