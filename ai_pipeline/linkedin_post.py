import os, re, json
from datetime import datetime
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


def generate_linkedin_post(topic: str, summary: str, day_number: int, workflow_steps: list):
    # Convert workflow to LinkedIn-safe bullet points
    workflow_text = "\n".join([f"• {step}" for step in workflow_steps[:5]])

    prompt = f"""
     You are an expert LinkedIn storyteller.

    Create a LinkedIn post based on:
    Day {day_number}
    Topic: {topic}
    Summary: {summary}

    Workflow Steps:
    {workflow_text}

    REQUIREMENTS:
    - First line: MUST be a powerful emotional hook (NO emojis in the first line)
    - After the hook, you MUST add relevant, tasteful emojis (🔥🚀💡📚✨ etc.)
    - Tone: emotional, inspiring, human, reflective
    - Short punchy sentences, easy to read
    - No markdown formatting (no **bold**, no #)
    - Use only bullet: "•"
    - Include these sections:
        "Today's Workflow:"
        (workflow bullets)

        "Key Insights:"
        (3–5 bullets derived from the summary)

    - End with a motivational closing line with emojis
    - Never mention AI, generation, models, or automation
    - Output must be plain text suitable for LinkedIn.
    """

    response = client.responses.create(
        model="gpt-4o-mini",
        input=prompt,
        temperature=0.9,
    )

    # Clean any accidental markdown
    text = response.output_text.strip()
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"#+", "", text)

    # ----------------------------------
    # ✅ Save to a .txt file automatically
    # ----------------------------------
    os.makedirs("data/linkedin_posts", exist_ok=True)

    filename = f"linkedin_day_{day_number}_{topic.replace(' ', '_')}.txt"
    filepath = os.path.join("data/linkedin_posts", filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(text)

    print(f"📄 LinkedIn post saved at: {filepath}")

    return text, filepath
