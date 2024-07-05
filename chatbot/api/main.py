import uvicorn

from chatbot.chunking import preprocess
from fastapi import FastAPI

from chatbot.api.endpoints import users, chats
from chatbot.common.utils.common_functions import num_tokens_from_string
# preprocess.preprocess_file(pdf_file_path = r'C:\Users\Sergio\PycharmProjects\TFG\chatbot\chunking\documentation\Example\normativa_pfg_2017_v4.pdf')

app = FastAPI(title="CHATBOT API PARA TFG",
              description="Esto es una API de prueba",
              version="0.0.1")
app.include_router(users.router)
app.include_router(chats.router)

if __name__ == "__main__":
        uvicorn.run(app, host="0.0.0.0", port=8001)