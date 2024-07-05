from typing import Optional
from pydantic import BaseModel
from chatbot.api.models.storage.BaseResultModel import BaseResultModel


class MessageOutputModel(BaseModel):
    id: str
    user_id: str
    chat_id: str
    creation_ts: Optional[int] = None
    question: Optional[str] = None
    answer: Optional[str] = None
    question_num_tokens: Optional[int] = None
    answer_num_tokens: Optional[int] = None
    is_deleted: Optional[str] = "0"

class MessageInputModel(BaseModel):
    question: Optional[str] = None
    is_deleted: Optional[str] = None

class MessagesOutputModel(BaseResultModel):
    results: list[MessageOutputModel]

class ChatOutputModel(BaseModel):
    id: str
    user_id: str
    creation_ts: Optional[int] = None
    #llm_name: Optional[str] = None
    source_document: Optional[str] = None
    title: Optional[str] = None
    is_deleted: Optional[str] = None

class ChatInputModel(BaseModel):
    #llm_name: Optional[str] = None
    title: Optional[str] = None
    source_document: Optional[str] = None
    is_deleted: Optional[str] = None

class ChatsOutputModel(BaseResultModel):
    results: list[ChatOutputModel]