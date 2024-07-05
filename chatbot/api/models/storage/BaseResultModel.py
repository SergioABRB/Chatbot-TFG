from typing import Optional

from pydantic import BaseModel

class BaseResultModel(BaseModel):
    start: int = 1
    limit: int = 100
    count: Optional[int] = None
    next: Optional[str] = None
    previous: Optional[str] = None