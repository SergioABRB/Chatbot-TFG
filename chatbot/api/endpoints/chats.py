from fastapi import APIRouter, Request, status
from typing import Optional
from starlette.responses import JSONResponse

from chatbot.api.models import ChatModel as Api, CommonResponseModel as Common
from chatbot.api.services.chats import post_chat, get_chat, patch_chat, delete_chat, post_message, get_message
from chatbot.common.utils.NoSQL import get_db_client
router = APIRouter(
    prefix='/users',
    tags=['chats']
    )


@router.post(path='/{user_id}/chats',
             description="Create a new chat entry for the specified 'user_id'",
             response_model=Api.ChatOutputModel)
def add_chat_to_user(user_id: str, chat: Api.ChatInputModel):
    return post_chat(user_id=user_id, chat=chat,
                     storage_client=get_db_client())

@router.get(path='/{user_id}/chats',
            description="Retrieve a list of user chats for the specified user identifier",
            response_model=Api.ChatsOutputModel)
def get_chats_from_user(request: Request, user_id: str, start: int, limit: int, since_timestamp: Optional[str] = None,
                        until_timestamp: Optional[str] = None):
    response = get_chat(user_id=user_id, chat_id=None, start=start, limit=limit, request=request, since=since_timestamp,
                        until=until_timestamp,
                        storage_client=get_db_client())
    if not response.results:
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)
    return response

@router.get(path='/{user_id}/chats/{chat_id}',
            description="Retrieve a specific chat with the given 'chat_id' for the specified 'user_id'",
            response_model=Api.ChatOutputModel)
def get_chat_by_id_from_user(user_id: str, chat_id: str):
    return get_chat(user_id=user_id, chat_id=chat_id, start=1, limit=1, request=None, since=None, until=None,
                    storage_client=get_db_client()).results[0]

@router.delete(path='/{user_id}/chats',
               description="Delete all chats associated with the specified 'user_id'",
               response_model=Common.AcceptedModel,
               status_code=status.HTTP_202_ACCEPTED)
def delete_chats_from_user(user_id: str):
    return delete_chat(user_id=user_id,
                       storage_client=get_db_client())

@router.delete(path='/{user_id}/chats/{chat_id}',
               description="Delete the specified 'chat_id' under the 'user_id'",
               response_model=Common.AcceptedModel,
               status_code=status.HTTP_202_ACCEPTED)
def delete_chat_by_id_from_user(user_id: str, chat_id: str):
    return delete_chat(user_id=user_id, chat_id=chat_id,
                       storage_client=get_db_client())

@router.patch(path="/{user_id}/chats/{chat_id}",
              description="Update chat information for the specified 'chat_id'",
              response_model=Api.ChatOutputModel)
async def update_chat_by_id(user_id: str, chat_id: str, chat: Api.ChatInputModel):
    return patch_chat(user_id=user_id, chat_id=chat_id, chat=chat, storage_client=get_db_client()).results[0]


@router.post(path="/{user_id}/chats/{chat_id}/messages",
             description="Create and add a new message to the specified chat by the specified user",
             response_model=Api.MessageOutputModel)
def add_message_to_chat_by_chat_id(user_id: str, chat_id: str, message: Api.MessageInputModel, request: Request):
    return post_message(user_id=user_id, chat_id=chat_id, message=message, storage_client=get_db_client(), request=request)

@router.get(path="/{user_id}/chats/{chat_id}/messages",
            description="Get all messages from the specified 'chat_id' under the 'user_id'",
            response_model=Api.MessagesOutputModel)
def get_messages_from_chat_by_user(user_id: str, chat_id: str, start: int, limit: int, request: Request):
    response = get_message(user_id=user_id, chat_id=chat_id, message_id=None, start=start, limit=limit, request=request,
                           storage_client=get_db_client())
    if not len(response.results):
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)
    return response

@router.get(path="/{user_id}/chats/{chat_id}/messages/{message_id}",
            description="Get a message from the specified 'chat_id' under the 'user_id'",
            response_model=Api.MessageOutputModel
            )
def get_message_by_id_from_chat_by_user(user_id: str, chat_id: str, message_id: str):
    return get_message(user_id, chat_id, message_id=message_id, start=1, limit=1, request=None,
                       storage_client=get_db_client()).results[0]
