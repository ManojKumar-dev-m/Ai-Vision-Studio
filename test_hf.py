import requests
import json

API_KEY = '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'

def test_chat(model):
    url = f"https://router.huggingface.co/hf-inference/models/{model}/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "Enhance this prompt: A cute cat"}],
        "max_tokens": 50
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        return response.status_code, response.text[:100].replace('\n', ' ')
    except Exception as e:
        return "Error", str(e)

def test_instruct(model):
    url = f"https://router.huggingface.co/hf-inference/models/{model}"
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "inputs": "Enhance this prompt: A cute cat",
        "parameters": {"max_new_tokens": 50}
    }
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=10)
        return response.status_code, response.text[:100].replace('\n', ' ')
    except Exception as e:
        return "Error", str(e)

models = [
    "HuggingFaceH4/zephyr-7b-beta",
    "meta-llama/Llama-3.2-1B-Instruct",
    "meta-llama/Llama-3.2-11B-Vision-Instruct",
    "Qwen/Qwen2.5-72B-Instruct",
    "microsoft/Phi-3.5-mini-instruct",
    "tiiuae/falcon-7b-instruct",
    "google/gemma-2-2b-it",
    "mistralai/Mistral-Nemo-Instruct-2407"
]

print("Testing text-generation endpoints:")
for m in models:
    code, res = test_instruct(m)
    print(f"{m}: {code} - {res}")

print("\nTesting chat endpoints:")
for m in models:
    code, res = test_chat(m)
    print(f"{m}: {code} - {res}")

# Test Image to Text
print("\nTesting Image to text:")
url = "https://router.huggingface.co/hf-inference/models/Salesforce/blip-image-captioning-large"
headers = {"Authorization": f"Bearer {API_KEY}"}
try:
    with open("d:/Projects/Text to Image/ai_vision_studio/static/generated_images/ea5e7d94c183404b84219576396280f5.png", "rb") as f:
        data = f.read()
    response = requests.post(url, headers=headers, data=data, timeout=10)
    print(f"BLIP: {response.status_code} - {response.text[:100].replace(chr(10), ' ')}")
except Exception as e:
    print(f"BLIP Error: {e}")
