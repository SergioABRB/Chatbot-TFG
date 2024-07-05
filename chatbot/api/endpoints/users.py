from fastapi import APIRouter, Request, status

from starlette.responses import JSONResponse

from chatbot.common.utils.NoSQL import get_db_client
from chatbot.api.models import UserModel as Api, CommonResponseModel as Common
from chatbot.api.services.users import post_user, get_user, patch_user, delete_user

router = APIRouter(
    prefix='/users',
    tags=['users']
    )

@router.post(path='', description='Create a new user', response_model=Api.UserOutputModel)
async def add_users(user: Api.UserInputModel):
    return post_user(user=user, storage_client=get_db_client())

@router.get(path='', description='Retrieve all users', response_model=Api.UsersOutputModel)
async def get_users(start: int, limit: int, request: Request):
    response = get_user(id=None, start=start, limit=limit, request=request, storage_client=get_db_client())
    if not response.results:
        return JSONResponse(status_code=status.HTTP_204_NO_CONTENT, content=None)
    return response

@router.get(path='/{user_id}', description='Retrieve a specific user by their id',
            response_model=Api.UserOutputModel)
async def get_user_by_id(user_id: str):
    return get_user(id=user_id, start=1, limit=1, request=None, storage_client=get_db_client()).results[0]

@router.patch(path='/{user_id}', description='Update user information given their user_id',
            response_model=Api.UserOutputModel)
async def update_user_by_id(user_id: str, user: Api.UserInputModel):
    return patch_user(id=user_id, user=user, storage_client=get_db_client()).results[0]

@router.delete(path='/{user_id}', description='Delete user information given their user_id',
               response_model=Common.AcceptedModel, status_code=status.HTTP_202_ACCEPTED)
async def delete_user_by_id(user_id: str):
    return delete_user(id=user_id, storage_client=get_db_client())