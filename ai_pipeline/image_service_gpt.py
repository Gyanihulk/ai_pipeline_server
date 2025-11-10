import base64
import os
from openai import OpenAI
from dotenv import load_dotenv

# Load API key
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_diagram_gpt(topic: str, description: str):
    """
    Generate a high-quality educational diagram or infographic using OpenAI's gpt-image-1 model.
    Saves the image locally and returns the file path.
    """

    prompt = (
        f"Create a clean, modern educational infographic about '{topic}'. "
        f"Focus on: {description}. "
        f"Use icons, clear labels, and visual structure (arrows, shapes, flow). "
        f"Make it professional and readable."
    )

    try:
        response = client.responses.create(
            model="gpt-4o-mini",
            input=prompt,
            tools=[{"type": "image_generation"}],
        )

        # extract the base64-encoded image
        image_data = [
            output.result for output in response.output if output.type == "image_generation_call"
        ]

        if not image_data:
            raise ValueError("No image data returned from gpt-4o-mini")

        image_base64 = image_data[0]
        os.makedirs("data/diagrams", exist_ok=True)
        file_path = f"data/diagrams/{topic.replace(' ', '_')}.png"

        with open(file_path, "wb") as f:
            f.write(base64.b64decode(image_base64))

        print(f"✅ Image saved at {file_path}")
        return file_path


    except Exception as e:
        print(f"❌ GPT image generation failed: {e}")
        return None
