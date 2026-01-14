from pydantic import BaseModel
from typing import List, Optional

# validation model for project creation api and response 

class ProjectCreate(BaseModel):
    title: str
    location: Optional[str]
    category: Optional[str]

    construction_type: Optional[str] = None
    description: Optional[str]
    overview: Optional[str]
    client: Optional[str]
    duration: Optional[str]
    budget: Optional[str]
    status: str
    scope_design_planning: Optional[str] = None        
    scope_construction_execution: Optional[str] = None 
    challenges: Optional[str]
    outcome: Optional[str]
    highlights: List[str] = []


class ProjectResponse(ProjectCreate):
    id: int
    image_url: Optional[str]
