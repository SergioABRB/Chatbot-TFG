import os
import uuid
import json
import chatbot.chunking.chunking as function
from chatbot.common.utils.common_functions import get_embedding, num_tokens_from_string, get_config_json
from chatbot.common.utils.NoSQL import get_db_client
from typing import Any
import openai
from chatbot.api.common.constant import Chatbot

def preprocess_file(pdf_file_path) -> str:
    """
    Función principal para ejecutar el procesamiento de un archivo PDF a un archivo de texto.
    """

    # Verificar si el archivo existe antes de continuar
    if not os.path.exists(pdf_file_path):
        raise FileNotFoundError(f"El archivo {pdf_file_path} no existe.")

    # Procesar el archivo PDF y generar el archivo de texto
    try:
        json_file_path = function.chunk_pdf_file(pdf_file_path)
        print(f"El archivo de texto generado es: {json_file_path}")
        return json_file_path

    except Exception as e:
        print(f"Se produjo un error al procesar el archivo: {e}")

def process_file(json_file_path: str, client_open_ai: Any, source_document: str):
    # Abrir el fichero json y extraer su contenido a un diccionario

    with open(json_file_path, 'r', encoding='utf-8') as json_file:
        data = json.load(json_file)


    # Se desea extraer el contenido de tipo Narrative text, que es el que contiene la información util.
    content = []
    temp_text = ""
    tokens = 0
    chunk_max_tokens = get_config_json(Chatbot.CHUNK_MAX_TOKENS)


    for element in data:
        category = element.get('category')
        text = element.get('text')

        if category == "NarrativeText" and text:
            if tokens + num_tokens_from_string(text) > chunk_max_tokens:
                temp_text += " " + text
                content.append(temp_text)
                temp_text = ""
                tokens = 0
            else:
                temp_text += " " + text
                tokens += num_tokens_from_string(text)
        else:
            if temp_text:
                content.append(temp_text)
                temp_text = ""
                tokens = 0

    # Obtención de los embeddings y los tokens
    for chunk in content:
        chunk_embeddings = get_embedding(text=chunk, client=client_open_ai, model="text-embedding-ada-002")
        chunk_tokens = num_tokens_from_string(string=chunk)

        # Subir cada chunk a la base de datos
        chunk_document = {
            "_id": str(uuid.uuid4()),
            "source": source_document,
            "text": chunk,
            "embeddings": chunk_embeddings,
            "tokens": chunk_tokens
        }

        db = get_db_client()
        collection = db['Chunks']
        collection.insert_one(chunk_document)
        print("inserted chunk into database ", chunk_document["embeddings"], chunk_document["tokens"])

# output = preprocess_file(r"C:\Users\Sergio\PycharmProjects\TFG\chatbot\chunking\documentation\Source\memoria_grado_computadores_2015_v_9_byn.pdf")
client = openai
client.api_key = get_config_json(Chatbot.OPENAI_API_KEY)
#process_file(r"C:\Users\Sergio\PycharmProjects\TFG\chatbot\chunking\documentation\Source\GA_61CI_615000306_1S_2024-25.json", client, "POO")