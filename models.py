from pydantic import BaseModel

class PlanRequest(BaseModel):
    goal: str
    start_day: int = 1
    end_day: int = 15
    chunk_size: int = 5
    
class GenerateDayRequest(BaseModel):
    plan_id: str
    day_number: int
    include_image: bool = True