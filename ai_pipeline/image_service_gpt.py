import base64
import os
import json
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# --------------------------------------------
# SAFE JSON EXTRACTOR
# --------------------------------------------
def safe_extract_json(text: str):
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("No JSON object found in GPT output")
    cleaned = match.group(0)
    cleaned = cleaned.replace("\n", "")
    cleaned = re.sub(r",\s*}", "}", cleaned)
    cleaned = re.sub(r",\s*]", "]", cleaned)
    return json.loads(cleaned)

# --------------------------------------------
# MAIN FUNCTION
# --------------------------------------------
def generate_diagram_gpt(topic, description, goals, workflow, summary_points):
    """
    Generates 3 distinct LinkedIn-optimized images:
    Hook, Infographic, Technical
    """

    # ================================
    # 1️⃣ Generate 3 linked prompts
    # ================================
    master_prompt = f"""
    You are an elite visual concept designer.
    You must create **3 completely different LinkedIn-optimized image prompts**.

    Topic: {topic}
    Description: {description}
    Goals: {goals}
    Workflow Steps: {workflow}
    Summary Points: {summary_points}

    STRICT NON-OVERLAP RULE:
    Each image must have a **unique style, unique composition, unique mood, unique color palette**, and may NOT reuse:
    - Background style
    - Layout style
    - Color palette
    - Shapes (blocks, bubbles, grids)
    - Icon sets
    - Text placement
    - Human poses (if applicable)

    ---

    ### >>> IMAGE 1 — HOOK VISUAL (Human emotional hook) <<<
    Purpose:
    - Grab attention instantly
    - Act as the first image in a LinkedIn carousel

    Requirements:
    - MUST include a bold hook text overlay (5–7 words)
    - Human-only emotional illustration (no tech UI)
    - Dramatic lighting or cinematic composition
    - Vivid or contrasting color palette
    - No workflow elements
    - No arrows, no boxes, no icons
    - No resemblance to Image 2 or 3

    ---

    ### >>> IMAGE 2 — HUMAN + TECHNOLOGY WORKFLOW (Educational) <<<
    Purpose:
    - Explain the workflow in a visually attractive, relatable way

    Style:
    - A human interacting with technology:
    * holographic UI
    * computer dashboard
    * floating AI nodes
    - Clean pastel or soft gradient background
    - Icons, arrows, stages, or blocks visualizing the workflow
    - NO dramatic cinematic lighting (avoid looking like Image 1)
    - NO dark blueprint style (avoid matching Image 3)
    - Include **NO hook text**, only small labels
    - Layout should be top-down OR left-to-right

    ---

    ### >>> IMAGE 3 — TECHNICAL BLUEPRINT DIAGRAM (No humans) <<<
    Purpose:
    - Deeper technical understanding

    Style:
    - Dark slate/charcoal background
    - White/blue monochrome line diagrams
    - Geometric shapes
    - Schematic / engineering tone
    - No humans
    - No pastel gradients
    - No dramatic lighting
    - No storytelling
    - No icons reused from Image 2
    - No text except small labels

    ---

    Return ONLY clean JSON:

    {{
    "image_1_prompt": "...",
    "image_2_prompt": "...",
    "image_3_prompt": "..."
    }}
    """  

    # Escape braces
    master_prompt = master_prompt.replace("{", "{{").replace("}", "}}")

    try:
        prompt_response = client.responses.create(
            model="gpt-4o-mini",
            input=master_prompt
        )

        raw_output = prompt_response.output_text
        prompts_json = safe_extract_json(raw_output)

        p1 = prompts_json["image_1_prompt"]
        p2 = prompts_json["image_2_prompt"]
        p3 = prompts_json["image_3_prompt"]

        print("🧠 Prompts generated OK")

    except Exception as e:
        print(f"❌ Failed to generate visual prompts: {e}")
        return None

    # ================================
    # 2️⃣ Generate images
    # ================================
    image_paths = []
    os.makedirs("data/diagrams", exist_ok=True)

    for idx, img_prompt in enumerate([p1, p2, p3], start=1):
        try:
            print(f"🎨 Generating image {idx}/3...")

            img_res = client.responses.create(
                model="gpt-4o-mini",
                input=img_prompt,
                tools=[{"type": "image_generation"}],
            )

            img_data = [
                o.result for o in img_res.output
                if o.type == "image_generation_call"
            ]

            if not img_data:
                raise Exception("No image returned")

            img_base64 = img_data[0]
            file_path = f"data/diagrams/{topic.replace(' ', '_')}_img_{idx}.png"

            with open(file_path, "wb") as f:
                f.write(base64.b64decode(img_base64))

            print(f"✅ Saved {file_path}")
            image_paths.append(file_path)

        except Exception as e:
            print(f"❌ Error generating image {idx}: {e}")

    return {
        "topic": topic,
        "visual_prompt": {
            "hook": p1,
            "infographic": p2,
            "technical": p3,
        },
        "images": image_paths,
    }
