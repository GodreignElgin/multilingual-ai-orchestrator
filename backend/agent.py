import os
import time
import logging
import whisper
from typing import TypedDict, Optional, Literal
from langgraph.graph import StateGraph, END
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from langchain_core.messages import HumanMessage
from langgraph.types import interrupt

# Setup structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("multiling-agent")

try:
    logger.info("Loading Whisper model (base)...")
    stt_model = whisper.load_model("base")
    logger.info("Whisper model loaded successfully.")
except Exception as e:
    logger.error(f"Failed to load whisper: {e}")
    stt_model = None

class AgentState(TypedDict):
    user_input: str
    audio_path: Optional[str]
    transcription: Optional[str]
    response: str
    nvidia_token: str
    error: Optional[str]
    cost: float
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int

def transcribe_audio(state: AgentState):
    if state.get("audio_path") and stt_model:
        logger.info(f"Transcribing audio file: {state['audio_path']}")
        start_time = time.time()
        result = stt_model.transcribe(state["audio_path"])
        latency = (time.time() - start_time) * 1000
        transcription = result["text"].strip()
        logger.info(f"Transcription complete in {latency:.2f}ms: '{transcription}'")
        return {"transcription": transcription, "user_input": transcription}
    return {}



def generate_response(state: AgentState):
    text = state.get("transcription") or state.get("user_input")
    prompt = f"You are a multilingual assistant. You MUST reply warmly and naturally ONLY in the EXACT SAME language that the user spoke in. User: {text}"
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            logger.info(f"Initializing NVIDIA NIM LLM (meta/llama-3.1-8b-instruct) - Attempt {attempt+1}/{max_retries}...")
            llm = ChatNVIDIA(model="meta/llama-3.1-8b-instruct", api_key=state["nvidia_token"])
            
            logger.info(f"Calling LLM for text generation. Input: '{text}'")
            start_time = time.time()
            response = llm.invoke([HumanMessage(content=prompt)])
            latency = (time.time() - start_time) * 1000
            
            # Get usage if provided by the API, else approximate
            usage = response.response_metadata.get("token_usage", {})
            prompt_tokens = usage.get("prompt_tokens", len(prompt) // 4)
            completion_tokens = usage.get("completion_tokens", len(response.content) // 4)
            total_tokens = usage.get("total_tokens", prompt_tokens + completion_tokens)
            
            # Assume $0.0005 per 1k tokens for open models on NIM
            cost = (total_tokens / 1000.0) * 0.0005
            
            logger.info(f"LLM Call Successful. Latency: {latency:.2f}ms, Tokens: {total_tokens}, Cost: ${cost:.6f}")
            
            return {
                "response": response.content, 
                "error": None, 
                "cost": cost,
                "latency_ms": latency,
                "prompt_tokens": prompt_tokens,
                "completion_tokens": completion_tokens,
                "total_tokens": total_tokens
            }
        except Exception as e:
            delay = 2 ** attempt
            logger.error(f"NVIDIA API Error on attempt {attempt+1}: {e}")
            if attempt < max_retries - 1:
                logger.info(f"Retrying in {delay} seconds due to exponential backoff...")
                time.sleep(delay)
            else:
                logger.warning("All NVIDIA retries failed. Attempting HuggingFace fallback...")

    # Fallback to a secondary model on NVIDIA NIM
    # (HuggingFace Inference API is blocked by local DNS or provider limits)
    try:
        logger.info(f"Initializing Secondary Fallback LLM on NVIDIA NIM (mistralai/mistral-7b-instruct-v0.3)...")
        
        fallback_llm = ChatNVIDIA(model="mistralai/mistral-7b-instruct-v0.3", api_key=state["nvidia_token"])
        
        start_time = time.time()
        response = fallback_llm.invoke([HumanMessage(content=prompt)])
        latency = (time.time() - start_time) * 1000
        
        usage = response.response_metadata.get("token_usage", {})
        prompt_tokens = usage.get("prompt_tokens", len(prompt) // 4)
        completion_tokens = usage.get("completion_tokens", len(response.content) // 4)
        total_tokens = usage.get("total_tokens", prompt_tokens + completion_tokens)
        cost = (total_tokens / 1000.0) * 0.0005
        
        logger.info(f"Fallback Successful. Latency: {latency:.2f}ms, Tokens: {total_tokens}, Cost: ${cost:.6f}")
        
        return {
            "response": response.content, 
            "error": None, 
            "cost": cost,
            "latency_ms": latency,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": total_tokens
        }
    except Exception as e:
        logger.error(f"Secondary fallback also failed: {e}")
        return {"error": str(e)}

def human_intervention(state: AgentState):
    logger.warning("Graph interrupted due to error. Awaiting human intervention (new token).")
    new_token = interrupt("API Error. Please provide a new NVIDIA API Key to retry.")
    logger.info("Human provided new token. Resuming graph...")
    return {"nvidia_token": new_token, "error": None}

def route_after_generation(state: AgentState) -> Literal["human_intervention", "end"]:
    if state.get("error"):
        return "human_intervention"
    return "end"

workflow = StateGraph(AgentState)
workflow.add_node("transcribe_audio", transcribe_audio)
workflow.add_node("generate_response", generate_response)
workflow.add_node("human_intervention", human_intervention)

workflow.set_entry_point("transcribe_audio")
workflow.add_edge("transcribe_audio", "generate_response")
workflow.add_conditional_edges(
    "generate_response",
    route_after_generation,
    {
        "human_intervention": "human_intervention",
        "end": END
    }
)
workflow.add_edge("human_intervention", "generate_response")

from langgraph.checkpoint.memory import MemorySaver
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)
