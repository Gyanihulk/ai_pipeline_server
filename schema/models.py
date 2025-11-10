from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


# ✅ --- Core Request Model ---
class PlanRequest(BaseModel):
    """Request schema for generating a learning plan."""
    goal: str = Field(..., description="Learning goal, e.g. 'Cloud DevOps Engineer'")
    start_day: int = Field(1, ge=1, description="Starting day number for plan generation")
    end_day: int = Field(15, ge=1, description="Ending day number for plan generation")
    chunk_size: int = Field(5, ge=1, le=10, description="Number of days to generate per API call")


# ✅ --- Reusable Models ---
class ToolSchema(BaseModel):
    """Represents a single tool, library, or technology."""
    name: str
    category: Optional[str] = None  # e.g., 'Cloud', 'ML', 'Infra'
    url: Optional[str] = None       # official documentation or reference link


class ProjectSchema(BaseModel):
    """Represents a small project or practice exercise."""
    title: str
    description: str
    repo_link: Optional[str] = None
    difficulty: Optional[str] = Field("Beginner", description="Beginner | Intermediate | Advanced")


# ✅ --- Day Schema ---
class DaySchema(BaseModel):
    """Represents one day's learning plan."""
    day: int = Field(..., ge=1)
    topic: str
    objective: str
    short_description: Optional[str] = None
    tools: Optional[List[ToolSchema]] = []
    project: Optional[ProjectSchema] = None
    status: Optional[str] = Field("Pending", description="Pending | InProgress | Completed")
    notes_id: Optional[str] = None  # link to future Notes collection
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ✅ --- Plan Schema ---
class PlanSchema(BaseModel):
    """Represents a full plan document with multiple days."""
    goal: str
    total_days: int
    days: List[DaySchema]
    category: Optional[str] = None  # e.g., 'AI', 'Cloud', 'DevOps'
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: Optional[datetime] = None
    version: Optional[str] = Field("v1.0", description="Plan version for tracking changes")


# ✅ --- Notes Schema (for future daily notes integration) ---
class NotesSchema(BaseModel):
    """Stores detailed daily study notes, generated automatically."""
    day_number: int
    topic: str
    goal: str
    definitions: List[str]
    code_examples: List[str]
    diagrams: Optional[List[str]] = []  # URLs to generated diagram images
    practice_tasks: List[str]
    created_at: datetime = Field(default_factory=datetime.utcnow)
