import os
import uuid
import requests
from flask import current_app

def generate_and_save_image(prompt, size="1024x1024"):
    """
    Calls Hugging Face Inference API (Stable Diffusion XL) to generate an image and saves it locally.
    """
    API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"
    headers = {"Authorization": f"Bearer {current_app.config['HUGGINGFACE_API_KEY']}"}
    
    payload = {
        "inputs": prompt,
        "parameters": {}
    }
    
    # Try parsing size '1024x1024' to width and height
    try:
        width, height = map(int, size.split('x'))
        payload["parameters"]["width"] = width
        payload["parameters"]["height"] = height
    except ValueError:
        pass
        
    try:
        response = requests.post(API_URL, headers=headers, json=payload)
        
        if response.status_code == 200:
            filename = f"{uuid.uuid4().hex}.png"
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
                
            return filename, None
        else:
            try:
                error_data = response.json()
                error_msg = error_data.get('error', 'API Error')
                if 'estimated_time' in error_data:
                    error_msg += f" (Model is loading, estimated time: {round(error_data['estimated_time'])}s). Please try again in a few moments."
                return None, f"Hugging Face API Error: {error_msg}"
            except:
                return None, f"Hugging Face API Error: Status {response.status_code}"
                
    except Exception as e:
        return None, str(e)


def enhance_prompt(prompt):
    """
    Calls Hugging Face Inference API via huggingface_hub to expand a short prompt into a highly detailed cinematic prompt.
    """
    from huggingface_hub import InferenceClient
    
    try:
        client = InferenceClient(token=current_app.config['HUGGINGFACE_API_KEY'])
        
        system_prompt = (
            "You are an expert AI image generation prompt engineer. "
            "Your task is to take short, simple user prompts and expand them into highly detailed, "
            "cinematic descriptions optimized for Stable Diffusion or Midjourney. "
            "Do not include conversational text, only output the final enhanced prompt. "
            "Add visual details, lighting style, environment descriptions, and quality keywords "
            "(e.g., highly detailed, cinematic lighting, 8k resolution, photorealistic)."
        )
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Enhance this prompt: {prompt}"}
        ]
        
        response = client.chat_completion(
            model="meta-llama/Llama-3.2-1B-Instruct",
            messages=messages,
            max_tokens=150,
            temperature=0.7,
            top_p=0.95
        )
        
        enhanced_text = response.choices[0].message.content.strip()
        # Clean up any potential conversational artifacts
        enhanced_text = enhanced_text.replace("Here is the enhanced prompt:", "").replace("Enhanced prompt:", "").strip(' "\'')
        return enhanced_text, None
        
    except Exception as e:
        error_msg = str(e)
        return None, f"Hugging Face API Error: {error_msg}"


def describe_image(image_bytes):
    """
    Calls Hugging Face Inference API for image-to-text to describe the uploaded image.
    Bypasses huggingface_hub InferenceClient due to StopIteration Provider bugs, using direct HTTP request.
    """
    import logging
    import requests
    
    logger = logging.getLogger(__name__)

    try:
        api_key = current_app.config.get('HUGGINGFACE_API_KEY')
        if not api_key:
            return None, "Hugging Face API key is missing."
            
        API_URL = "https://router.huggingface.co/hf-inference/models/nlpconnect/vit-gpt2-image-captioning"
        headers = {"Authorization": f"Bearer {api_key}"}

        logger.info("Calling Hugging Face Inference API for image description via HTTP.")
        
        response = requests.post(API_URL, headers=headers, data=image_bytes)
        
        if response.status_code == 200:
            result = response.json()
            logger.info(f"Hugging Face API response: {result}")
            
            description_text = None
            if isinstance(result, list) and len(result) > 0:
                 if isinstance(result[0], dict) and 'generated_text' in result[0]:
                     description_text = result[0]['generated_text']
                 elif isinstance(result[0], str):
                     description_text = result[0]
            elif isinstance(result, dict) and 'generated_text' in result:
                 description_text = result['generated_text']
            elif isinstance(result, str):
                 description_text = result

            if description_text:
                 return description_text.strip(), None
            else:
                 logger.warning("Could not parse description from Hugging Face response.")
                 return None, "Could not parse description from API response."
        else:
            try:
                error_data = response.json()
                error_msg = error_data.get('error', 'API Error')
                if 'estimated_time' in error_data:
                    error_msg += f" (Model is loading, estimated time: {round(error_data['estimated_time'])}s)."
                
                logger.error(f"Hugging Face API Error in describe_image: {error_msg}")
                return None, f"Hugging Face API Error: {error_msg}"
            except:
                logger.error(f"Hugging Face API Error in describe_image: Status {response.status_code}")
                return None, f"Hugging Face API Error: Status {response.status_code}"

    except Exception as e:
        error_msg = str(e)
        logger.error(f"Hugging Face network exception in describe_image: {error_msg}")
        return None, f"Hugging Face API Request Failed: {error_msg}"
