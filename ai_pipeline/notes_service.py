import os, re, json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

def generate_daily_notes(topic: str, day_number: int):
    """Generate detailed notes for a specific day topic."""
    prompt = f"""
    Create detailed technical notes for Day {day_number}: "{topic}".
    Return valid JSON with:
    - "day", "topic", "goals", "definitions", "code_examples",
      "practice_tasks", "workflow_steps", "summary_points".
    """
    response = client.responses.create(model="gpt-4o-mini", input=prompt)
    cleaned = re.sub(r"```(json)?", "", response.output_text.strip())
    json_match = re.search(r"\{.*\}", cleaned, re.DOTALL)
    if json_match:
        cleaned = json_match.group(0)
    return json.loads(cleaned)
