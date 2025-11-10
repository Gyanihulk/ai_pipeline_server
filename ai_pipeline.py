import os
import json
from openai import OpenAI
from dotenv import load_dotenv
import re

load_dotenv()
client = OpenAI(
    # This is the default and can be omitted
    api_key=os.environ.get("OPENAI_API_KEY"),
)

def generate_plan(goal: str, start_day: int, end_day: int):
    """
    Generate a learning plan chunk (e.g., days 1–5, 6–10).
    """
    prompt = f"""
    You are an expert curriculum designer.

    Create a detailed learning roadmap for "{goal}" covering days {start_day} to {end_day}.
    Each day should include:
    - "day": integer day number
    - "topic": short topic title
    - "objective": learning objective
    - "short_description": 1–2 sentence summary
    - "tools": list of 2–4 relevant tools or libraries
    - "project": small practice project or task name
    - "difficulty": Beginner | Intermediate | Advanced

    Return valid JSON array ONLY (no markdown, no explanations, no text outside JSON).
    Example:
    [
      {{
        "day": 1,
        "topic": "Intro to Cloud",
        "objective": "Understand IaaS, PaaS, SaaS.",
        "short_description": "Learn core cloud concepts.",
        "tools": ["AWS", "Azure"],
        "project": "Cloud Provider Comparison",
        "difficulty": "Beginner"
      }}
    ]
    """

    print(f"🧠 Generating plan chunk for {goal} (Days {start_day}–{end_day})")

    try:
        response = client.responses.create(
            model="gpt-4o-mini",
            input=prompt,
            temperature=0.7,
        )

        content = response.output_text.strip()
        print("📤 Raw AI output preview:", content[:250])

        # ✅ Clean and extract JSON safely
        cleaned = re.sub(r"```(json)?", "", content)
        json_match = re.search(r"\[.*\]", cleaned, re.DOTALL)
        if json_match:
            cleaned = json_match.group(0)

        try:
            parsed = json.loads(cleaned)
            # Ensure each day has correct numbering
            for i, day in enumerate(parsed, start=start_day):
                day["day"] = i
            return parsed
        except json.JSONDecodeError:
            print("⚠️ JSON decode failed — saving raw output for debug")
            return {"error": "Invalid JSON format", "raw_text": cleaned}

    except Exception as e:
        print("❌ API call failed:", e)
        return {"error": str(e)}

def generate_full_plan(goal: str, start_day: int, end_day: int, chunk_size: int = 5):
    """
    Generate a complete plan by batching OpenAI calls in smaller chunks.
    """
    all_days = []
    current = start_day

    while current <= end_day:
        chunk_end = min(current + chunk_size - 1, end_day)
        print(f"🔄 Generating days {current}–{chunk_end}...")
        result = generate_plan(goal, current, chunk_end)

        if isinstance(result, list):
            all_days.extend(result)
        else:
            print(f"⚠️ Skipping invalid chunk {current}-{chunk_end}: {result}")

        current += chunk_size

    return all_days

def generate_daily_notes(day_topic: str, day_number: int):
    prompt = f"""
    Generate detailed notes for Day {day_number}, topic: {day_topic}.
    Return JSON with:
    - day
    - topic
    - goals
    - definitions
    - code_examples
    - practice_tasks
    - flow_diagram_description
    - resources
    """

    response = client.responses.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7
    )

    content = response['choices'][0]['message']['content']
    return json.loads(content)
