import uuid

from typing import Any, Optional
from fastapi import Request, HTTPException
from fastapi.encoders import jsonable_encoder
from chatbot.api.models import UserModel as Api, CommonResponseModel as Common
from chatbot.api.common.util import get_previous_page, get_next_page
from chatbot.api.common.constant import Chatbot
from chatbot.common.utils.common_functions import get_config_json


def post_user(user: Api.UserInputModel, storage_client: Any) -> Api.UserOutputModel:
    user_result = Api.UserOutputModel(id=str(uuid.uuid4()), **user.dict())
    user_document = jsonable_encoder(user_result)

    collection = storage_client['Users']

    collection.insert_one(user_document)

    return user_document


def get_user(id: Optional[str], start: Optional[int], limit: Optional[int], request: Optional[Request],
             storage_client: Any) -> Api.UsersOutputModel:

    collection = storage_client["Users"]

    if id:  # If an id is passed to this function, it retrieves the specified user by the user_id
        user_documents = collection.find_one({"id": id, "is_deleted": "0"}, {"_id": 0})
        if not user_documents:
            raise HTTPException(status_code=404, detail="User not found")

        return Api.UsersOutputModel(start=1, limit=1, count=1, results=[user_documents])

    if start is None or limit is None or start < 1 or limit < 0:
        raise HTTPException(status_code=400, detail="Start and limit parameters are incorrect or empty")

    # if an ID is not passed to this function it retrieves a list of users, given a start and limit.
    user_documents = list(collection.find({"is_deleted": "0"}, {"_id": 0}).skip(start-1).limit(limit))

    if not user_documents:
        return Api.UsersOutputModel(results=[])

    count = collection.count_documents({})
    return Api.UsersOutputModel(start=start, limit=limit, count=count,
                                previous=get_previous_page(start=start, limit=limit, path=request.url.path,
                                                           query_params=request.url.query),
                                next=get_next_page(start=start, limit=limit, count=count,
                                                   path=request.url.path,
                                                   query_params=request.url.query),
                                results=user_documents)


def patch_user(id: str, user: Api.UserInputModel, storage_client: Any) -> Api.UsersOutputModel:

    collection = storage_client["Users"]

    user_documents = collection.find_one({"id": id, "is_deleted": "0"}, {"_id": 0})

    if not user_documents:
        raise HTTPException(status_code=404, detail="User not found")

    update = {"$set": {}}

    for key, value in user.__dict__.items():
        if value is not None:
            update["$set"][key] = value

    collection.update_one({"id": id}, update)

    return Api.UsersOutputModel(start=1, limit=1, count=1, results=[collection.find_one({"id": id})])


def delete_user(id: str, storage_client: Any) -> Common.AcceptedModel:
    patch_user(id, Api.UserInputModel(is_deleted="1"), storage_client)
    return Common.AcceptedModel(id=id)


