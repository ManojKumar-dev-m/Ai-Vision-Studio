import base64
from huggingface_hub import InferenceClient

client = InferenceClient(token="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")

with open("d:/Projects/Text to Image/ai_vision_studio/static/generated_images/ea5e7d94c183404b84219576396280f5.png", "rb") as f:
    data = base64.b64encode(f.read()).decode("utf-8")

messages = [
    {
        "role": "user",
        "content": [
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{data}"}
            },
            {
                "type": "text",
                "text": "Describe this image briefly."
            }
        ]
    }
]

try:
    response = client.chat_completion(
        model="meta-llama/Llama-3.2-11B-Vision-Instruct",
        messages=messages,
        max_tokens=100
    )
    print("VISION SUCCESS:", response.choices[0].message.content)
except Exception as e:
    print("VISION ERROR:", type(e).__name__, str(e))
