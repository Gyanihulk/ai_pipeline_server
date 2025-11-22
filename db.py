from pymongo import MongoClient
import os
from dotenv import load_dotenv
from datetime import datetime
from bson import ObjectId

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "ai_pipeline_db"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]


# ✅ Save a 10–15-day plan
def save_plan_to_db(goal, days):
    collection = db["plans"]
    plan_doc = {
        "goal": goal,
        "total_days": len(days),
        "created_at": datetime.utcnow(),
        "days": [day.get("day") for day in days],  # just reference day numbers
        "full_data": days  # optional full embed
    }
    result = collection.insert_one(plan_doc)
    print(f"✅ Plan saved for {goal} ({len(days)} days) | ID: {result.inserted_id}")
    return str(result.inserted_id)


# ✅ Save a single day
def save_day_to_db(plan_id, day):
    collection = db["days"]
    day_doc = {
        "plan_id": plan_id,
        "day": day.get("day"),
        "topic": day.get("topic"),
        "objective": day.get("objective"),
        "short_description": day.get("short_description"),
        "tools": day.get("tools", []),
        "status": day.get("status", "Pending"),
        "created_at": datetime.utcnow(),
    }
    result = collection.insert_one(day_doc)
    print(f"✅ Day {day_doc['day']} saved for plan {plan_id}")
    return str(result.inserted_id)


def get_day(plan_id: str, day_number: int):
    try:
        plan_oid = ObjectId(plan_id)
    except Exception:
        plan_oid = plan_id
    print({"_id": plan_oid})
    plan = db.plans.find_one({"_id": plan_oid})
    if not plan:
        print(f"⚠️ No plan found for ID {plan_id}")
        return None
    print({"plan_id": plan_id,"day":day_number})
    # Prefer 'days', fallback to 'full_data'
    day =  db.days.find_one({"plan_id": plan_id,"day":day_number})

    return day


def save_notes(
    plan_id: str,
    day_number: int,
    topic: str,
    details: dict,
    images: list = None,
    visual_prompt: str = None,
    linkedin_post: str = None
):
    """
    Save daily notes with:
    - details
    - multiple images
    - visual prompt
    - linkedin post
    
    Updates existing record if exists, inserts new one otherwise.
    """

    collection = db["notes"]

    note_doc = {
        "plan_id": plan_id,
        "day": day_number,
        "topic": topic,
        "details": details,
        "images": images or [],              # ⚡ List of image URLs/paths
        "visual_prompt": visual_prompt,      # ⚡ Short GPT-generated visual concept
        "linkedin_post": linkedin_post,      # ⚡ Full auto-generated LinkedIn post
        "updated_at": datetime.utcnow(),
    }

    # 🔍 Check if note exists
    existing = collection.find_one({"plan_id": plan_id, "day": day_number})

    if existing:
        # Keep original created_at
        note_doc["created_at"] = existing.get("created_at", datetime.utcnow())

        # Update DB
        collection.update_one(
            {"_id": existing["_id"]},
            {"$set": note_doc}
        )

        print(f"📝 Updated notes for day {day_number} of plan {plan_id}")
        return existing["_id"]

    else:
        # New document → create both timestamps
        note_doc["created_at"] = datetime.utcnow()

        result = collection.insert_one(note_doc)
        print(f"✅ Saved notes for day {day_number} of plan {plan_id}")
        return result.inserted_id
