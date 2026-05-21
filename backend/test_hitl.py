import requests
import json
import time

base_url = "http://localhost:8001"

print("1. Sending request with WRONG credentials to trigger HITL...")
res = requests.post(
    f"{base_url}/api/chat",
    data={"text": "hello", "nvidia_token": "wrong_key_123"}
)

data = res.json()
print("Response:", json.dumps(data, indent=2))

if data.get("status") == "interrupted":
    thread_id = data["thread_id"]
    print(f"\n2. Interrupted successfully (Thread ID: {thread_id}). Resuming with correct token...")
    
    correct_token = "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"
    resume_res = requests.post(
        f"{base_url}/api/resume",
        json={"thread_id": thread_id, "nvidia_token": correct_token}
    )
    resume_data = resume_res.json()
    print("Resume Response:", json.dumps(resume_data, indent=2))
    
    print("\n3. Checking cost dashboard...")
    cost_res = requests.get(f"{base_url}/api/cost")
    print("Cost Dashboard:", json.dumps(cost_res.json(), indent=2))

