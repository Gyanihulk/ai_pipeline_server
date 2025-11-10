import os
import base64
from openai import OpenAI
from diffusers import StableDiffusionXLPipeline
import torch
from dotenv import load_dotenv
from PIL import Image

# Load environment variables
load_dotenv()

# Initialize clients
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
print(f"🔧 Loading Stable Diffusion XL on device: {device}")

model_id = "stabilityai/stable-diffusion-xl-base-1.0"
pipe = StableDiffusionXLPipeline.from_pretrained(
    model_id,
    torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
)
pipe = pipe.to(device)


# -----------------------------------------------------
# 🎨 HYBRID IMAGE GENERATION FUNCTION
# -----------------------------------------------------
def generate_diagram_hf(topic: str, description: str):
    """
    Generate a meaningful, visually appealing image using GPT + Hugging Face SDXL.
    1. GPT generates a descriptive visual prompt for SDXL.
    2. SDXL renders the image.
    """
    try:
        # Step 1: GPT creates a rich visual concept prompt
        gpt_prompt = (
            f"Create a short, vivid visual prompt (max 3 sentences) for an educational "
            f"infographic about '{topic}'. Focus on: {description}. "
            f"Make it eye-catching, clear, and descriptive — including composition, colors, "
            f"and key visual elements like icons, shapes, or metaphors. "
            f"Return only the prompt, no explanation."
        )

        print("💬 Asking GPT to design visual concept...")
        response = client.responses.create(
            model="gpt-4.1-mini",
            input=gpt_prompt,
        )

        visual_prompt = response.output_text.strip()
        print(f"✨ GPT visual prompt:\n{visual_prompt}\n")

        # Step 2: Generate image with Hugging Face SDXL
        print(f"🎨 Generating Hugging Face SDXL image for: {topic}")
        image = pipe(visual_prompt, num_inference_steps=30, guidance_scale=8.0).images[0]

        # Save image
        os.makedirs("data/diagrams", exist_ok=True)
        file_path = f"data/diagrams/{topic.replace(' ', '_')}_hf.png"
        image.save(file_path)

        print(f"✅ Hugging Face image saved at {file_path}")
        return file_path

    except Exception as e:
        print(f"❌ Hybrid GPT + Hugging Face image generation failed: {e}")
        return None
# # -----------------------------------------------------
# # 🧪 TEST (Optional)
# # -----------------------------------------------------
# if __name__ == "__main__":
#     test_path = generate_diagram_hf("Neural Networks", "layers, activation functions, and data flow")
#     print("🖼️ Test image path:", test_path)
