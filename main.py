from fastapi import FastAPI, HTTPException
from models import PlanRequest, GenerateDayRequest  # ✅ your request model
from ai_pipeline.plan_service import generate_full_plan
from utils import save_json
from db import save_plan_to_db, save_day_to_db, get_day, save_notes
from ai_pipeline.notes_service import generate_daily_notes
from ai_pipeline.image_service_gpt import generate_diagram_gpt
from ai_pipeline.linkedin_post import generate_linkedin_post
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

        # 1️⃣ Fetch day data from DB
        day = get_day(req.plan_id, req.day_number)
        if not day:
            raise HTTPException(status_code=404, detail="Day not found in plan")

        topic = day.get("topic", "Unknown Topic")
        description = day.get("short_description", "")
        print(f"🧠 Generating notes for {topic}")

        # 2️⃣ Generate detailed notes
        details = generate_daily_notes(topic, req.day_number)

        # 3️⃣ Generate images & visual prompt
        images = []
        visual_prompt = None

        if req.include_image:
            image_result = generate_diagram_gpt(
                topic=topic,
                description=description,
                goals=details.get("goals", []),
                workflow=details.get("workflow_steps", []),
                summary_points=details.get("summary_points", []),
            )


            if image_result:
                visual_prompt = image_result.get("visual_prompt")
                images = image_result.get("images", [])
            else:
                print("⚠️ Image generation returned None")
        summary_text = " ".join(details.get("summary_points", []))
        workflow_steps = details.get("workflow_steps", [])

        linkedin_post = generate_linkedin_post(
            topic=topic,
            summary=summary_text,
            day_number=req.day_number,
            workflow_steps=workflow_steps,
        )
        # 4️⃣ Save to DB
        note_id = save_notes(
            plan_id=req.plan_id,
            day_number=req.day_number,
            topic=topic,
            details=details,
            images=images,                
            visual_prompt=visual_prompt,
            linkedin_post=linkedin_post
        )

        # 5️⃣ Final API Response
        return {
            "plan_id": req.plan_id,
            "day": req.day_number,
            "topic": topic,
            "visual_prompt": visual_prompt,
            "images": images,
            "notes": details,
            "linkedin_post": linkedin_post,
            "notes_id": str(note_id),
        }

    except Exception as e:
        import traceback
        print("❌ Error in /generate/day:", e)
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))



# Write me a LinkedIn post about a recent  [topic ] you are proud of and how you achieved it."