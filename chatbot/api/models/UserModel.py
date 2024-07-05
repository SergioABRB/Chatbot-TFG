import uuid

from typing import Optional
from pydantic import BaseModel, Field

from chatbot.api.models.storage.BaseResultModel import BaseResultModel


class UserOutputModel(BaseModel):
    id: str
    description: Optional[str] = None
    total_requests: Optional[str] = None
    remaining_requests: Optional[str] = None
    is_deleted: Optional[str] = None

class UserInputModel(BaseModel):
    description: Optional[str] = None
    total_requests: Optional[str] = None
    remaining_requests: Optional[str] = None
    is_deleted: Optional[str] = "0"

class UsersOutputModel(BaseResultModel):
    results: list[UserOutputModel]