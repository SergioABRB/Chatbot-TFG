from typing import Optional

import numpy as np
from chatbot.common.utils.common_functions import get_embedding, get_config_json
from chatbot.api.common.constant import Chatbot

# generate_rag_input:
# GENERA EL PROMPT DE ENTRADA DEL RAG.
# rag_context es un booleano que nos indica si debemos tener en cuenta el contexto para el RAG.
# rag_context_questions_only es un booleano que nos indica si solo queremos tener en cuenta las preguntas
#            del usuario para generar el RAG.
# last_messages es el historial de mensajes (formados por preguntas y respuestas)
# message es el mensaje con la pregunta más reciente del usuario
def generate_rag_input(rag_context, rag_context_questions_only, last_messages, message):
    if rag_context and rag_context_questions_only:
        return ' '.join(list(reversed([msg.question for msg in last_messages])) + [message.question])
    else:
        if rag_context:
            return ' '.join(list(reversed([f'{msg.question} {msg.answer}' for msg in last_messages])) + [message.question])
        else:
            return message.question

def generate_rag_output(client_open_ai, rag_input, storage_client, source: Optional[str] = None):
    if not rag_input:
        return None

    top_n_similarities = get_top_n_similarities(client_open_ai, rag_input, storage_client,
                                                get_config_json(Chatbot.CHATBOT_RAG_HISTORY_SIZE), source)
    if not top_n_similarities:
        return ''

    rag_prompt = get_config_json(Chatbot.CHATBOT_RAG_PROMPT)
    rag_tokens = get_config_json(Chatbot.CHATBOT_RAG_PROMPT_TOKENS)
    rag_tokens_output_limit = get_config_json(Chatbot.CHATBOT_RAG_TOKENS_OUTPUT_LIMIT)

    # Se va añadiendo al output del rag el contenido más relevante de los chunks hasta que se sobrepasa
    # el límite de tokens o no hay más chunks para añadir.
    while rag_tokens < rag_tokens_output_limit and top_n_similarities:
        similarity = top_n_similarities.pop(0)
        rag_tokens += similarity[2]
        if rag_tokens >= rag_tokens_output_limit:
            break

        rag_prompt += similarity[0]

    return rag_prompt


def get_top_n_similarities(client_open_ai, message, storage_client, n, source: Optional[str] = None):
    question_embeddings = get_embedding(text=message, client=client_open_ai, model="text-embedding-ada-002")
    # Si se ha aportado un source (Documento sobre el que se desea realizar consultas) al crear
    # el chat, se aplicará el filtro para obtener solo los chunks extraidos de ese documento.
    # De lo contrario, se obtendrán todos los chunks, de distintas fuentes, y se hará el rag con todos ellos.
    filter = {}
    if source:
        filter = {"source": source}

    # cada chunk_embedding tiene los siguientes atributos:
    # content = texto del chunk
    # embedding = embeddings del chunk
    # total_tokens
    # id
    collection = storage_client['Chunks']
    chunks_embeddings = collection.find(filter)
    similarities = [(embedding['text'], np.dot(question_embeddings, embedding['embeddings']), embedding['tokens'], embedding['_id']) for embedding in chunks_embeddings]

    # Ordena descendientemente las similaridades basadas en el coeficiente de similitud que sean >= al valor definido para la relevancia mínima.
    similarities_ordered = sorted((x for x in similarities if x[1] >= get_config_json(Chatbot.CHATBOT_RAG_THRESHOLD)), key=lambda x: x[1], reverse=True)

    # Devuelve las n similaridades con los valores de similitud más altos (Si hay menos que n se devuelven las que haya)
    return similarities_ordered[:n]


def get_previous_page(start, limit, path, query_params):
    previous_start = max(1, start - limit)
    if previous_start == start:
        return None
    return path + '?' + query_params.replace(f"start={start}", f"start={previous_start}")


def get_next_page(start, limit, count, path, query_params):
    next_start = start + limit
    if next_start > count:
        return None
    return path + '?' + query_params.replace(f"start={start}", f"start={next_start}")