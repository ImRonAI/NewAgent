import asyncio
import os
import sys
import logging
from temporalio.client import Client

try:
    from temporalio.contrib.strands import StrandsPlugin
except ImportError:
    class StrandsPlugin:
        pass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def start_workflow(prompt: str) -> None:
    client = await Client.connect(
        os.getenv("TEMPORAL_ADDRESS", "localhost:7233"),
        plugins=[StrandsPlugin()] if 'StrandsPlugin' in globals() else []
    )
    
    workflow_id = f"ron-ai-{os.urandom(4).hex()}"
    logger.info(f"Starting Ron AI Care Coordination workflow ID: {workflow_id}...")
    
    try:
        result = await client.execute_workflow(
            "RonAICoordinationWorkflow",
            prompt,
            id=workflow_id,
            task_queue="ron-ai-queue"
        )
        print("\n=== RON AI WORKFLOW SUCCESSFUL ===")
        print(result)
        print("==================================")
    except Exception as e:
        logger.error(f"Workflow execution failed: {e}")

if __name__ == "__main__":
    prompt_arg = "Generate a care plan for a patient with acute back pain using NANDA guidelines."
    if len(sys.argv) > 1:
        prompt_arg = " ".join(sys.argv[1:])
        
    asyncio.run(start_workflow(prompt_arg))
