import asyncio
import os
import logging
from temporalio.client import Client
from temporalio.worker import Worker

try:
    from temporalio.contrib.strands import StrandsPlugin
except ImportError:
    # Mock fallback
    class StrandsPlugin:
        pass

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

from workflow import RonAICoordinationWorkflow
from tools import (
    web_search, fetch_url, sandbox, people_search, finance_search,
    fast_search_preset, pro_search_preset, deep_research_preset
)

async def main() -> None:
    # Connect to the Temporal server
    # Uses StrandsPlugin to handle Pydantic/failures conversions automatically
    temporal_addr = os.getenv("TEMPORAL_ADDRESS", "localhost:7233")
    logger.info(f"Connecting to Temporal server at: {temporal_addr}")
    
    try:
        client = await Client.connect(
            temporal_addr,
            plugins=[StrandsPlugin()] if 'StrandsPlugin' in globals() else []
        )
        
        # Build the worker to process tasks
        worker = Worker(
            client,
            task_queue="ron-ai-queue",
            workflows=[RonAICoordinationWorkflow],
            activities=[
                web_search,
                fetch_url,
                sandbox,
                people_search,
                finance_search,
                fast_search_preset,
                pro_search_preset,
                deep_research_preset
            ]
        )
        
        logger.info("Ron AI Temporal Worker successfully started! Processing tasks on 'ron-ai-queue'...")
        await worker.run()
        
    except Exception as e:
        logger.error(f"Failed to start Worker: {e}. If Temporal is not running, start it using 'temporal server start-dev'.")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Worker stopped.")
