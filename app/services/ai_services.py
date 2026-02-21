from datetime import datetime
import os
import asyncio
from urllib import response
from openai import AsyncOpenAI,OpenAI
from dotenv import load_dotenv
import json
from PIL import Image
from pathlib import Path
from app.prompts.quiz_system import QUIZ_JSON_SCHEMA, SYSTEM_PROMPT
from typing import Optional
load_dotenv()

BASE_DIR = Path(__file__).resolve().parent  # carpeta del ai_services.py
image_path = BASE_DIR / "test1.png"



client = OpenAI(
    api_key=os.environ.get('AI_GATEWAY_API_KEY'),
    base_url='https://ai-gateway.vercel.sh/v1'
)

def main(message: str, notes_text: Optional[str] = None):

    if not message.strip():
        print("Empty input. Skipping request.")
        return

    if notes_text and notes_text.strip():
        mode = "grounded"
    else:
        mode = "generic"
    completion = client.chat.completions.create(
            model="google/gemini-2.5-flash-lite",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {
                    "role": "user",
                    "content": f"""
                    notes_text:
                    {notes_text}
                    request:
                    {message}
                    """
                }
            ],
            
            response_format={
                "type": "json_schema",
                "json_schema": QUIZ_JSON_SCHEMA
            }
        )
    response_content = completion.choices[0].message.content

    print('Assistant:', response_content)

    # Convert string JSON → dict so FastAPI doesn't double-serialize
    # This is needed because the response_format forces the model to 
    # return a stringified JSON instead of a native JSON object
    return json.loads(response_content)
    