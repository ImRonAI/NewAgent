import asyncio
import json
import logging
import os
from typing import List
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
import uvicorn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Try loading our custom provider and workflow
from custom_provider import PerplexityAgentModel

app = FastAPI(title="Ron AI Side-by-Side Model Comparison Platform")

# Allow CORS for testing
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directory containing this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

@app.get("/")
async def get_index():
    """Serves the beautiful comparison dashboard frontend."""
    return FileResponse(os.path.join(BASE_DIR, "static", "index.html"))

@app.get("/api/models")
async def get_models():
    """Fetch the native model list dynamically from Perplexity API or fallbacks."""
    provider = PerplexityAgentModel()
    models = await provider.list_models()
    return {"models": models}

@app.get("/api/chat_stream")
async def chat_stream(
    prompt: str = Query(..., description="The clinical user prompt"),
    models: List[str] = Query(..., description="List of models to run side-by-side")
):
    """
    Multiplexed Server-Sent Events (SSE) streaming endpoint.
    Invokes all selected models concurrently and streams token deltas,
    reasoning steps, and completion events in a unified stream.
    """
    logger.info(f"Received stream request for models: {models} | Prompt: {prompt}")

    async def event_generator():
        # Instantiate model providers for each selected model
        providers = {
            m: PerplexityAgentModel(model_id=m)
            for m in models
        }

        # Create queues to multiplex events from different async streams
        queue = asyncio.Queue()

        async def consume_stream(model_name: str, prov: PerplexityAgentModel):
            try:
                # Yield starting event
                await queue.put({"model": model_name, "type": "started", "text": f"Initializing {model_name}..."})
                
                # Stream tokens from custom provider
                async for event in prov.stream(prompt):
                    ev_type = event.get("type")
                    
                    if ev_type == "response.reasoning.started":
                        await queue.put({
                            "model": model_name,
                            "type": "reasoning",
                            "text": f"🤔 [Reasoning] " + (event.get("thought") or "")
                        })
                    elif ev_type == "response.reasoning.search_queries":
                        queries = ", ".join(event.get("queries", []))
                        await queue.put({
                            "model": model_name,
                            "type": "reasoning",
                            "text": f"🔍 Searching: {queries}"
                        })
                    elif ev_type == "response.output_text.delta":
                        await queue.put({
                            "model": model_name,
                            "type": "delta",
                            "text": event.get("delta", "")
                        })
                    elif ev_type == "response.completed":
                        await queue.put({
                            "model": model_name,
                            "type": "completed",
                            "text": ""
                        })
            except Exception as ex:
                logger.error(f"Error in stream for model {model_name}: {ex}")
                await queue.put({"model": model_name, "type": "error", "text": f"Error: {ex}"})

        # Start all streams concurrently as background tasks
        tasks = [
            asyncio.create_task(consume_stream(m, prov))
            for m, prov in providers.items()
        ]

        # Monitor progress until all background tasks complete
        active_tasks = len(tasks)
        while active_tasks > 0 or not queue.empty():
            try:
                # Retrieve multiplexed event
                # Wait with timeout to avoid blocking forever
                item = await asyncio.wait_for(queue.get(), timeout=0.1)
                yield f"data: {json.dumps(item)}\n\n"
                if item.get("type") in ["completed", "error"]:
                    # We do not decrement here directly, let task completion handle it
                    pass
            except asyncio.TimeoutError:
                # Update task count to check if we are done
                active_tasks = sum(1 for t in tasks if not t.done())

        # Cleanup and gather any exceptions
        await asyncio.gather(*tasks, return_exceptions=True)
        yield "data: {\"type\": \"all_done\"}\n\n"

    return StreamingResponse(event_generator(), media_type="text/event-stream")

if __name__ == "__main__":
    port = int(os.getenv("PORT", "8000"))
    logger.info(f"Starting Ron AI Platform on port {port}...")
    uvicorn.run(app, host="0.0.0.0", port=port)
