import asyncio
import json
import os
import httpx

# Load key from .env
env_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
api_key = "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"
if os.path.exists(env_path):
    with open(env_path, "r") as f:
        for line in f:
            if line.strip().startswith("PERPLEXITY_API_KEY="):
                api_key = line.strip().split("=", 1)[1]

async def evaluate_model(client: httpx.AsyncClient, model_id: str, prompt: str):
    url = "https://api.perplexity.ai/v1/agent"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "input": prompt,
        "model": model_id,
        "instructions": "You're Ron AI, a sophisticated Care Coordination Reasoning LLM.",
        "stream": True,
        "reasoning": {
            "effort": "medium"
        },
        "max_steps": 5
    }

    try:
        async with client.stream("POST", url, json=payload, headers=headers) as response:
            if response.status_code != 200:
                print(f"[{model_id} ERROR]: Status {response.status_code}")
                return

            async for line in response.iter_lines():
                if line.startswith("data: "):
                    data_str = line[6:]
                    if data_str.strip() == "[DONE]":
                        break
                    try:
                        event = json.loads(data_str)
                        ev_type = event.get("type")
                        if ev_type == "response.reasoning.started":
                            print(f"[{model_id} REASONING]: {event.get('thought')}")
                        elif ev_type == "response.output_text.delta":
                            print(f"[{model_id} TOKEN]: {event.get('delta')}", end="", flush=True)
                    except Exception:
                        pass
    except Exception as e:
        print(f"[{model_id} FAILED]: {e}")

async def main():
    models = [
        "anthropic/claude-opus-4-8",
        "anthropic/claude-sonnet-4-6",
        "openai/gpt-5.5",
        "google/gemini-3.1-flash-lite",
        "google/gemini-3.5-flash",
        "xai/grok-4.3",
        "xai/grok-4.20-reasoning",
        "perplexity/sonar",
        "perplexity/glm-5.2"
    ]
    prompt = "Review Prior Auth medical necessity for patient with rheumatoid arthritis after standard NSAID failure."
    
    # Executing requests strictly in parallel using asyncio.gather
    print(f"Launching {len(models)} model streams concurrently in parallel...\n")
    async with httpx.AsyncClient() as client:
        tasks = [
            evaluate_model(client, model, prompt)
            for model in models
        ]
        await asyncio.gather(*tasks)

if __name__ == "__main__":
    asyncio.run(main())
