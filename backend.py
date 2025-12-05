from pydantic import BaseModel
from typing import List, Dict, Any
from fastapi import FastAPI

# Correct import (matches your earlier file name: aiagent.py)
from aiagent import get_response_from_ai_agent


# Correct message format: list of dicts
class RequestState(BaseModel):
    model_name: str
    model_provider: str
    system_prompt: str
    messages: List[Dict[str, Any]]
    allow_search: bool


ALLOWED_MODEL_NAMES = [
    "gpt-4o-mini",
    "llama-3.3-70b-versatile",
    "GPT-5.1",
    "openai/gpt-oss-20b"
]

app = FastAPI(title="LangGraph AI Agent")


@app.post("/chat")
def chat(request: RequestState):
    """Chat endpoint"""

    if request.model_name not in ALLOWED_MODEL_NAMES:
        return {"error": f"Model {request.model_name} not allowed"}

    llm_id = request.model_name
    provider = request.model_provider
    allow_search = request.allow_search
    system_prompt = request.system_prompt

    # Extract last user message
    if not request.messages:
        return {"error": "No messages provided"}
    
    # Last message in the list
    query = request.messages[-1].get("content", "")

    response = get_response_from_ai_agent(
        llm_id=llm_id,
        query=query,
        allow_search=allow_search,
        system_prompt=system_prompt,
        provider=provider
    )
    # Defensive extraction of final message content (works for dicts and LangChain message objects)
    final_message = None
    msgs = None

# response might be a dict-like or an object with .messages
    if isinstance(response, dict) and "messages" in response:
    	msgs = response["messages"]
    else:
        msgs = getattr(response, "messages", None)

    if msgs and len(msgs) > 0:
    	last = msgs[-1]
    	if isinstance(last, dict):
            	final_message = last.get("content")
    	else:
        # AIMessage or similar — try attribute access
        	final_message = getattr(last, "content", None)

# fallback to stringifying response if nothing found
    if not final_message:
                final_message = str(response)

    return {"answer": final_message}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
