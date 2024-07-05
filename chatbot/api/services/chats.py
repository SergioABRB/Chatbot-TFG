import uuid
from datetime import datetime, timezone
from typing import Any, Optional
from chatbot.api.models import ChatModel as Api, CommonResponseModel as Common
from fastapi import HTTPException, Request
from fastapi.encoders import jsonable_encoder
from chatbot.common.utils.common_functions import get_config_json, num_tokens_from_string
from chatbot.api.common.constant import Chatbot
from chatbot.api.common.util import generate_rag_input, generate_rag_output, get_previous_page, get_next_page
import openai

def post_chat(user_id: str, chat: Api.ChatInputModel, storage_client: Any) -> Api.ChatOutputModel:
    if storage_client['Users'].find_one({'id': user_id}) is None:
        raise HTTPException(status_code=404, detail='User not found')

    chat_result = Api.ChatOutputModel(id=str(uuid.uuid4()), user_id=user_id,
                                    creation_ts=str(int(datetime.timestamp(datetime.now()))), **chat.dict())
    chat_document = jsonable_encoder(chat_result)

    collection = storage_client['Chats']

    collection.insert_one(chat_document)

    return chat_document

def get_chat(user_id: Optional[str], chat_id: Optional[str], start: Optional[int], limit: Optional[int],
             request: Optional[Request], since: Optional[int], until: Optional[int], storage_client: Any) -> Api.ChatsOutputModel:
    collection = storage_client['Chats']
    if storage_client['Users'].find_one({'id': user_id}) is None:
        raise HTTPException(status_code=404, detail='User not found')
    if chat_id:
        chat_documents = collection.find_one({"id": chat_id, "user_id": user_id, "is_deleted": "0"}, {"_id": 0})

        if chat_documents is None:
            raise HTTPException(status_code=404, detail="Chat not found")

        return Api.ChatsOutputModel(start=1, limit=1, count=1, results=[chat_documents])

    if start is None or limit is None or start < 1 or limit < 0:
        raise HTTPException(status_code=400, detail="Start and limit parameters are incorrect or empty")

    conditions = {"user_id": user_id, "is_deleted": "0"}
    if until:
        if not since:
            since = str(int(datetime.timestamp(datetime.now())))
        conditions["creation_ts"] = {"$gte": int(until), "$lte": int(since)}

    chat_documents = list(collection.find(conditions, {"_id": 0}).skip(start-1).limit(limit))

    if not chat_documents:
        return Api.ChatsOutputModel(results=[])
    count = collection.count_documents({"user_id": user_id})
    return Api.ChatsOutputModel(start=start, limit=limit, count=count,
                                previous=get_previous_page(start=start, limit=limit, path=request.url.path,
                                                           query_params=request.url.query),
                                next=get_next_page(start=start, limit=limit, count=count,
                                                   path=request.url.path,
                                                   query_params=request.url.query),
                                results=chat_documents)


def patch_chat(user_id: str, chat_id: str, chat: Api.ChatInputModel, storage_client: Any) -> Api.ChatsOutputModel:
    collection = storage_client['Chats']
    chat_documents = collection.find_one({"user_id": user_id, "id": chat_id, "is_deleted": "0"}, {"_id": 0})

    if not chat_documents:
        raise HTTPException(status_code=404, detail="Chat not found")

    update = {"$set": {}}

    for key, value in chat.__dict__.items():
        if value is not None:
            update["$set"][key] = value

    collection.update_one({"id": chat_id}, update)

    return Api.ChatsOutputModel(start=1, limit=1, count=1, results=[collection.find_one({"id": chat_id})])

def delete_chat(user_id: str, storage_client: Any, chat_id: str = None) -> Common.AcceptedModel:
    collection = storage_client['Messages']
    # If a chat_id is given, the specified chat will be deleted.
    if chat_id:
        collection.update_many({'chat_id': chat_id, 'user_id': user_id}, {'$set': {'is_deleted': "1"}})
        patch_chat(user_id, chat_id, Api.ChatInputModel(is_deleted="1"), storage_client)
        return Common.AcceptedModel(id=chat_id)

    # If a chat_id is not specified, all chats will be deleted.
    # TODO: Soft delete all messages from database
    # TODO: Soft delete all chats from database
    return Common.AcceptedModel(id=user_id)

def post_message(user_id: str, chat_id: str, message: Api.MessageInputModel, storage_client: Any, request=Request) -> Api.MessageOutputModel:
    #if (storage_client['Users'].find_one({'id': user_id}) is None
    #    or storage_client['Chats'].find_one({"chat_id": chat_id}) is None):
    #    raise HTTPException(status_code=404, detail='Chat not found')
    collection = storage_client['Messages']

    # Call GPT instance to generate answer
    client_open_ai = openai
    client_open_ai.api_key = get_config_json(Chatbot.OPENAI_API_KEY)

    question_num_tokens = num_tokens_from_string(message.question)
    if question_num_tokens > get_config_json(Chatbot.CHATBOT_QUESTION_INPUT_TOKENS_LIMIT):
        raise HTTPException(413, detail='Question too long.')


    last_messages = get_message(user_id=user_id, chat_id=chat_id, start=1, limit=get_config_json(Chatbot.CHATBOT_HISTORY_MESSAGES_LIMIT),
    storage_client=storage_client, message_id=None, request=request).results

    # Eliminar los mensajes del historial que no han obtenido respuesta porque
    # no aportan nada al contexto de la conversación.
    for msg in last_messages[:]:
        if msg.answer == get_config_json(Chatbot.CHATBOT_NO_RESPONSE_STRING):
            last_messages.remove(msg)

    # Obtener los chunks del documento de origen sobre el que se van a hacer preguntas para este chat específico.
    source_document = storage_client['Chats'].find_one({'id': chat_id, 'is_deleted': "0"},
                                                       {'source_document': 1, '_id': 0}).get("source_document")

    rag_input = generate_rag_input(rag_context=get_config_json(Chatbot.RAG_CONTEXT),
                                   rag_context_questions_only=get_config_json(Chatbot.RAG_CONTEXT_QUESTIONS_ONLY),
                                   last_messages=last_messages, message=message)
    # rag_output devuelve un string del estilo: "Responde teniendo en cuenta lo siguiente: chunk_1, chunk_2, ..."
    rag_output = generate_rag_output(client_open_ai=client_open_ai, rag_input=rag_input, storage_client=storage_client, source=source_document)

    if rag_output == '':
        message_result = Api.MessageOutputModel(id=str(uuid.uuid4()), user_id=user_id, chat_id=chat_id,
                                                answer=get_config_json(Chatbot.CHATBOT_NO_RESPONSE_STRING),
                                                question_num_tokens=question_num_tokens,
                                                creation_ts=str(int(datetime.timestamp(datetime.now()))),
                                                **message.dict())
        message_document = jsonable_encoder(message_result)
        collection.insert_one(message_document)
        return message_result

    # system_message content es un string del estilo: "Eres un asistente de IA..."
    system_message = [{'role': 'system', 'content': get_config_json(Chatbot.CHATBOT_MODEL_SYSTEM_INITIAL_PROMPT)}]

    last_message = [{'role': 'user', 'content': message.question + ". " + rag_output}]
    prompt_tokens = get_config_json(Chatbot.CHATBOT_MODEL_SYSTEM_INITIAL_PROMPT_TOKENS)
    prompt_tokens_input_limit = get_config_json(Chatbot.CHATBOT_MODEL_INPUT_TOKENS_LIMIT)

    while prompt_tokens < prompt_tokens_input_limit and len(last_messages):
        # Se saca el mensaje más reciente que queda en el historial (last_messages)
        msg = last_messages.pop(0)
        # La siguiente condición calcula el número de tokens del mensaje sacado del historial teniendo
        # en cuenta si el mensaje obtuvo respuesta o no y compara con el límite de entrada.
        # Si está por debajo del límite se añade la pregunta y la (posible) respuesta al prompt.
        if (prompt_tokens := prompt_tokens + msg.answer_num_tokens if msg.answer_num_tokens else 0 + msg.question_num_tokens) < prompt_tokens_input_limit:
            system_message.append({'role': 'user', 'content': msg.question})
            system_message.append({'role': 'assistant', 'content': msg.answer}) if msg.answer else None

    prompt = system_message + last_message
    response = client_open_ai.chat.completions.create(model=get_config_json(Chatbot.OPENAI_MODEL), messages=prompt, temperature=get_config_json(Chatbot.CHATBOT_MODEL_TEMPERATURE))
    message_result = Api.MessageOutputModel(id=str(uuid.uuid4()),
                                            user_id=user_id,
                                            chat_id=chat_id,
                                            answer=response.choices[0].message.content,
                                            question_num_tokens=question_num_tokens,
                                            answer_num_tokens=response.usage.completion_tokens,
                                            creation_ts=str(int(datetime.timestamp(datetime.now()))),
                                            **message.dict())
    message_document = jsonable_encoder(message_result)
    collection.insert_one(message_document)
    return message_document

def get_message(user_id: Optional[str], chat_id: Optional[str], message_id: Optional[str], start: Optional[int],
                limit: Optional[int], request: Optional[Request], storage_client: Any) -> Api.MessagesOutputModel:
    collection = storage_client['Messages']
    if message_id:
        message_documents = collection.find_one({"id": message_id, "chat_id": chat_id, "user_id": user_id, "is_deleted": "0"}, {"_id": 0})
        if not message_documents:
            raise HTTPException(status_code=404, detail='Message not found')
        return Api.MessagesOutputModel(start=1, limit=1, count=1, results=[message_documents])

    if start is None or limit is None or start < 1 or limit < 0:
        raise HTTPException(status_code=400, detail='Start and limit parameters are incorrect or empty')

    message_documents = list(collection.find({"chat_id": chat_id, "user_id": user_id, "is_deleted": "0"}, {"_id": 0}).skip(start-1).limit(limit))

    if not message_documents:
        return Api.MessagesOutputModel(results=[])

    count = collection.count_documents({"user_id": user_id, "chat_id": chat_id})
    return Api.MessagesOutputModel(start=start, limit=limit, count=count,
                                    previous =get_previous_page(start=start, limit=limit, path=request.url.path,
                                                query_params=request.url.query),
                                    next = get_next_page(start=start, limit=limit, count=count,
                                                        path=request.url.path,
                                                        query_params=request.url.query),
                                   results = message_documents)
