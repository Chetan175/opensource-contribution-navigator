from pydantic import BaseModel
from typing import List, Optional

# --- Pydantic Schemas for API ---

class ProfileCreate(BaseModel):
    languages: List[str]
    technologies: List[str]
    concepts: List[str]
    experience: str

class RepoAnalyzeRequest(BaseModel):
    repository_url: str

class RecommendationRequest(BaseModel):
    repository: str
    profile_id: str  # MongoDB ObjectId will be string in API
