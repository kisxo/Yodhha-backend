from pydantic import BaseModel
from typing import List, Optional

# validation model for project creation api and response 

class ProjectCreate(BaseModel):
    title: str
    location: Optional[str]
    category: Optional[str]
    description: Optional[str]
    overview: Optional[str]
    client: Optional[str]
    duration: Optional[str]
    budget: Optional[str]
    status: str
    challenges: Optional[str]
    outcome: Optional[str]
    highlights: List[str] = []

class ProjectResponse(ProjectCreate):
    id: int
    image_url: Optional[str]
