# ai_pipeline/image_service.py
import os
from google import genai
from google.genai import types
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO
import base64

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def generate_diagram(topic: str, description: str):
    """
    Generate an educational diagram using Gemini (new google-genai SDK).
    Saves image locally and returns path.
    """
    prompt = f"Create a clear educational diagram explaining '{topic}'. Focus on: {description}."

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=prompt,
            config=types.GenerateContentConfig(
                response_modalities=["IMAGE"],
                image_config=types.ImageConfig(aspect_ratio="16:9"),
            ),
        )

        for part in response.parts:
            if part.inline_data:
                img = part.as_image()  # Returns Pillow Image object
                os.makedirs("data/diagrams", exist_ok=True)
                file_path = f"data/diagrams/{topic.replace(' ', '_')}.png"
                img.save(file_path)
                print(f"✅ Diagram saved at {file_path}")
                return file_path

        raise Exception("No image returned by Gemini")

    except Exception as e:
        print("❌ Image generation failed:", e)
        return None
