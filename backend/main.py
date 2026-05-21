from fastapi import FastAPI, File, UploadFile, Form, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, Dict, Any
import os
import shutil
import uuid
import logging
from sqlalchemy.orm import Session
from datetime import datetime

from database import get_db, TokenUsage, engine, Base
from agent import app as langgraph_app
from langgraph.types import Command

# Setup structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("multiling-api")

app = FastAPI(title="Multilingual AI API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    text: Optional[str] = None
    nvidia_token: str

class ResumeRequest(BaseModel):
    thread_id: str
    nvidia_token: str

@app.post("/api/chat")
async def chat_endpoint(
    text: Optional[str] = Form(None),
    nvidia_token: str = Form(...),
    audio: Optional[UploadFile] = File(None),
    db: Session = Depends(get_db)
):
    logger.info(f"Incoming /api/chat request. Text provided: {bool(text)}, Audio provided: {bool(audio)}")
    audio_path = None
    if audio:
        os.makedirs("temp_audio", exist_ok=True)
        audio_path = f"temp_audio/{uuid.uuid4()}_{audio.filename}"
        with open(audio_path, "wb") as buffer:
            shutil.copyfileobj(audio.file, buffer)

    if not text and not audio_path:
        raise HTTPException(status_code=400, detail="Must provide text or audio")

    thread_id = str(uuid.uuid4())
    config = {"configurable": {"thread_id": thread_id}}
    
    initial_state = {
        "user_input": text or "",
        "audio_path": audio_path,
        "nvidia_token": nvidia_token,
        "error": None,
        "cost": 0.0
    }
    
    # Run the graph
    result = None
    for event in langgraph_app.stream(initial_state, config):
        for node, state in event.items():
            if node != "__interrupt__":
                result = state

    # check if interrupted
    graph_state = langgraph_app.get_state(config)
    if graph_state.next and "human_intervention" in graph_state.next:
        # It's interrupted
        return {
            "status": "interrupted",
            "thread_id": thread_id,
            "message": "Invalid API Key or API Error. Please provide a new token.",
            "error": result.get("error") if result else "Unknown error"
        }

    # If completed successfully, store cost
    if result and result.get("cost", 0.0) > 0:
        db_usage = TokenUsage(
            cost=result["cost"], 
            latency_ms=result.get("latency_ms", 0.0),
            prompt_tokens=result.get("prompt_tokens", 0),
            completion_tokens=result.get("completion_tokens", 0),
            total_tokens=result.get("total_tokens", 0),
            timestamp=datetime.utcnow()
        )
        db.add(db_usage)
        db.commit()

    # cleanup audio
    if audio_path and os.path.exists(audio_path):
        os.remove(audio_path)

    return {
        "status": "success",
        "thread_id": thread_id,
        "response": result.get("response") if result else "No response",
        "transcription": result.get("transcription") if result else None
    }

@app.post("/api/resume")
async def resume_endpoint(req: ResumeRequest, db: Session = Depends(get_db)):
    logger.info(f"Incoming /api/resume request for thread: {req.thread_id}")
    config = {"configurable": {"thread_id": req.thread_id}}
    
    # ensure it exists and is interrupted
    graph_state = langgraph_app.get_state(config)
    if not graph_state or not graph_state.next:
        raise HTTPException(status_code=400, detail="Thread not found or not interrupted")

    # resume graph providing the new token to the interrupt node
    result = None
    for event in langgraph_app.stream(Command(resume=req.nvidia_token), config):
        for node, state in event.items():
            if node != "__interrupt__":
                result = state

    # check if interrupted again
    graph_state = langgraph_app.get_state(config)
    if graph_state.next and "human_intervention" in graph_state.next:
        return {
            "status": "interrupted",
            "thread_id": req.thread_id,
            "message": "Still failing. Please provide another valid token.",
            "error": result.get("error") if result else "Unknown error"
        }

    # Success
    if result and result.get("cost", 0.0) > 0:
        db_usage = TokenUsage(
            cost=result["cost"], 
            latency_ms=result.get("latency_ms", 0.0),
            prompt_tokens=result.get("prompt_tokens", 0),
            completion_tokens=result.get("completion_tokens", 0),
            total_tokens=result.get("total_tokens", 0),
            timestamp=datetime.utcnow()
        )
        db.add(db_usage)
        db.commit()

    return {
        "status": "success",
        "thread_id": req.thread_id,
        "response": result.get("response") if result else "No response"
    }

@app.get("/api/cost")
async def cost_endpoint(db: Session = Depends(get_db)):
    usages = db.query(TokenUsage).all()
    total_cost = sum([(r.cost or 0.0) for r in usages])
    total_latency = sum([(r.latency_ms or 0.0) for r in usages])
    avg_latency = total_latency / len(usages) if usages else 0
    total_tokens = sum([(r.total_tokens or 0) for r in usages])
    
    return {
        "total_cost": total_cost,
        "total_tokens": total_tokens,
        "avg_latency_ms": avg_latency,
        "threshold": 0.01,
        "warning": total_cost > 0.01,
        "total_requests": len(usages)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
