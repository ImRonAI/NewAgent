import os
from datetime import timedelta
from typing import Optional, Union, List

try:
    from temporalio import workflow
    from temporalio.contrib.strands import TemporalAgent
    from temporalio.contrib.strands.workflow import activity_as_tool
    from temporalio.contrib.workflow_streams import WorkflowStream
except ImportError:
    # Mock fallback for compilation check
    class workflow:
        @staticmethod
        def defn(cls): return cls
        @staticmethod
        def run(func): return func
        @staticmethod
        def signal(func): return func
        @staticmethod
        def query(func): return func
        @staticmethod
        def logger(): pass
        @staticmethod
        def info():
            class Info:
                def get_current_history_length(self): return 10
            return Info()
        @staticmethod
        def wait_condition(func): pass
        @staticmethod
        def continue_as_new(*args): pass
    class TemporalAgent:
        def __init__(self, **kwargs): pass
        async def invoke_async(self, *args, **kwargs): pass
    class WorkflowStream:
        def __init__(self): pass
    def activity_as_tool(*args, **kwargs): return args[0]

from custom_provider import PerplexityAgentModel
from tools import (
    web_search, fetch_url, sandbox, people_search, finance_search,
    fast_search_preset, pro_search_preset, deep_research_preset,
    select_model
)

HISTORY_THRESHOLD = 80  # Continue-as-New triggers above this threshold

@workflow.defn
class RonAICoordinationWorkflow:
    def __init__(self) -> None:
        # 1. State for Human-in-the-Loop (HITL)
        self._approval: Optional[str] = None
        self._pending_reason: Optional[str] = None
        
        # 2. Setup real-time async token streaming topic
        self.stream = WorkflowStream()
        
        # 3. Instantiate the custom PerplexityAgentModel
        self.provider = PerplexityAgentModel(
            model_id=os.getenv("PERPLEXITY_DEFAULT_MODEL", "perplexity/sonar"),
            reasoning_effort="medium"
        )
        
        # 4. Instantiate TemporalAgent inside __init__ (Never inside run)
        self.agent = TemporalAgent(
            model=self.provider,
            start_to_close_timeout=timedelta(seconds=300),
            streaming_topic="events",  # For Pattern 8: Streaming
            tools=[
                # Pure tool
                select_model,
                # Native Perplexity Agent Tools as Temporal Activities (with explicit timeouts)
                activity_as_tool(web_search, start_to_close_timeout=timedelta(seconds=30)),
                activity_as_tool(fetch_url, start_to_close_timeout=timedelta(seconds=20)),
                activity_as_tool(sandbox, start_to_close_timeout=timedelta(seconds=15)),
                activity_as_tool(people_search, start_to_close_timeout=timedelta(seconds=15)),
                activity_as_tool(finance_search, start_to_close_timeout=timedelta(seconds=15)),
                # Presets as Tools (Pattern 2)
                activity_as_tool(fast_search_preset, start_to_close_timeout=timedelta(seconds=15)),
                activity_as_tool(pro_search_preset, start_to_close_timeout=timedelta(seconds=25)),
                activity_as_tool(deep_research_preset, start_to_close_timeout=timedelta(seconds=60))
            ]
        )

    @workflow.signal
    def approve(self, response: str) -> None:
        """Receive approval from the UI to resume execution."""
        self._approval = response

    @workflow.query
    def pending_approval(self) -> Optional[str]:
        """Check if workflow is currently paused for human approval."""
        return self._pending_reason

    @workflow.run
    async def run(self, prompt: str, messages: Optional[List[dict]] = None) -> str:
        """
        Runs the durable Care Coordination agent workflow.
        Includes HITL loops, Continue-as-New threshold evaluations, and streaming support.
        """
        # If carrying over conversation from continue-as-new
        if messages:
            self.agent.messages = messages

        # Trigger model invocation
        result = await self.agent.invoke_async(prompt)

        # --- PATTERN 3 & 4: HUMAN IN THE LOOP LOOP ---
        while hasattr(result, "stop_reason") and result.stop_reason == "interrupt":
            interrupts = list(result.interrupts or [])
            self._pending_reason = interrupts[0].reason if interrupts else "Clinical approval required"
            
            # Wait until a human signal is received
            await workflow.wait_condition(lambda: self._approval is not None)
            
            user_response = self._approval
            self._approval = None
            self._pending_reason = None
            
            # Assemble responses to pass back to model
            responses = [
                {"interruptResponse": {"interruptId": i.id, "response": user_response}}
                for i in interrupts
            ]
            
            # Invoke model again with human responses
            result = await self.agent.invoke_async(responses)

        # --- PATTERN 9: CONTINUE-AS-NEW ---
        # Evaluate workflow history event count to stay under 2MB/50K event limit
        current_history_length = workflow.info().get_current_history_length()
        if current_history_length > HISTORY_THRESHOLD:
            # Recursively re-launch workflow with latest conversation messages
            workflow.continue_as_new(prompt, self.agent.messages)

        return str(result)
