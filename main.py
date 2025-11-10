from fastapi import FastAPI, HTTPException
from models import PlanRequest, GenerateDayRequest  # ✅ your request model
from ai_pipeline.plan_service import generate_full_plan
from utils import save_json
from db import save_plan_to_db, save_day_to_db, get_day, save_notes
from ai_pipeline.notes_service import generate_daily_notes
from ai_pipeline.image_service import generate_diagram
from ai_pipeline.image_service_hf import generate_diagram_hf
from ai_pipeline.image_service_gpt import generate_diagram_gpt

app = FastAPI(title="AI Learning Pipeline Server")


@app.get("/")
def root():
    return {"message": "AI Pipeline Server is running 🚀"}


@app.post("/generate/plan")
def create_plan(request: PlanRequest):
    goal = request.goal
    start_day = request.start_day
    end_day = request.end_day
    chunk_size = request.chunk_size

    print(
        f"🧠 Generating plan for '{goal}' days {start_day}–{end_day} (chunk size: {chunk_size})"
    )

    # ✅ Generate plan in chunks of 'chunk_size'
    plan = generate_full_plan(goal, start_day, end_day, chunk_size)

    # ✅ Save to JSON file
    filename = f"{goal.replace(' ', '_').lower()}_{start_day}_{end_day}.json"
    save_json(plan, filename)

    # ✅ Save to Mongo
    plan_id = save_plan_to_db(goal, plan)

    # ✅ Save each day separately
    for day in plan:
        save_day_to_db(plan_id, day)

    return {
        "goal": goal,
        "plan_id": plan_id,
        "total_days": len(plan),
        "chunk_size": chunk_size,
        "saved_file": filename,
        "days": plan,
    }


@app.post("/generate/day")
def generate_day(req: GenerateDayRequest):
    try:

        print(f"▶️ Incoming: {req.model_dump()}")
        day = get_day(req.plan_id, req.day_number)
        if not day:
            raise HTTPException(status_code=404, detail="Day not found in plan")

        topic = day.get("topic", "Unknown Topic")
        print(f"🧠 Generating notes for {topic}")

        details = generate_daily_notes(topic, req.day_number)
        # print(f"🧠details {details}")
        diagram_url = None
        if req.include_image:
            diagram_url = generate_diagram_hf(topic, day.get("short_description", ""))

        note_id = save_notes(req.plan_id, req.day_number, topic, details, diagram_url)

        return {
            "plan_id": req.plan_id,
            "day": req.day_number,
            "topic": topic,
            "diagram_url": diagram_url,
            "notes": details,
            "notes_id": str(note_id),
        }

    except Exception as e:
        import traceback

        print("❌ Error in /generate/day:", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
