# Ron AI: Side-by-Side Model Comparison Platform

Ron AI is a state-of-the-art Care Coordination Reasoning assistant built using the **Strands Agent Framework** integrated with **Temporal** for durable, retryable execution. 

This platform allows clinical specialists, case managers, and AI engineers to compare model outputs side-by-side using the **Perplexity Agent API** and **OpenAI Responses API** under a unified, real-time streaming comparison interface.

## Core Features Demonstrated

1. **"Ron AI" Care Coordination Assistant:** Solves prior authorization appeals, clinical care planning, and medical decision-making under the ADPIE framework.
2. **Side-by-Side Multi-Model Evaluation Dashboard:** Simple, interactive UI allows users to dynamically compare 1 to 4 models concurrently for a single prompt input. Models can be added or removed seamlessly.
3. **Durable Temporal Workflow Patterns:** 
   - **Human-in-the-Loop (HITL)**: Workflow pauses execution for critical tasks and resumes on external signals.
   - **Continue-as-New**: Keeps long-lived chat history safe from Temporal limits.
   - **Async Multiplexed Streaming**: Streams token deltas from multiple parallel workflows into a single event stream.
4. **Perplexity Agent API Integration:**
   - Implements native Perplexity tools (`web_search`, `fetch_url`, `sandbox`, `people_search`, and `finance_search`) as durable Temporal activities.
   - Wraps Perplexity presets (`fast-search`, `pro-search`, `deep-research`) as callable agent tools.

---

## Getting Started

### 1. Prerequisites
Ensure you have Python 3.10+ and the required packages installed:
```bash
pip install strands-agents[openai] 'temporalio[strands-agents,pydantic]>=1.9.0' fastapi uvicorn httpx
```

### 2. Configure Environment Variables
Set your API keys and Temporal configurations:
```bash
export PERPLEXITY_API_KEY="your-api-key"
export PERPLEXITY_API_BASE="https://api.perplexity.ai"
export TEMPORAL_ADDRESS="localhost:7233"
```
*Note: If no API key is set, the application will automatically enter **Clinical Mock Mode** to demonstrate reasoning, search queries, URL fetches, and token streaming side-by-side.*

---

## Running the Platform

### Step 1: Start Temporal Development Server
In a separate terminal, launch the local Temporal server:
```bash
temporal server start-dev
```

### Step 2: Run the Temporal Worker
Launch the worker to register the `RonAICoordinationWorkflow` and its clinical activities/tools:
```bash
python run_worker.py
```

### Step 3: Run the Web Dashboard
Launch the FastAPI web server:
```bash
python app.py
```
Open your browser and navigate to: **`http://localhost:8000`**

---

## File Structure

- `app.py`: FastAPI server handling frontend routing and multiplexed SSE token streaming.
- `workflow.py`: Durable Temporal workflow implementing `TemporalAgent` inside `__init__`, human-in-the-loop loops, and continue-as-new triggers.
- `custom_provider.py`: Subclass of Strands `Model` that integrates with Perplexity's `/v1/agent` and `/v1/models` endpoints.
- `tools.py`: Implements native agent tools as Temporal activities.
- `static/index.html`: A beautiful, dark-mode native dashboard supporting dynamic grid column layouts.
