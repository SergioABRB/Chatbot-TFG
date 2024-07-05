from pymongo.mongo_client import MongoClient
from chatbot.api.common.constant import Chatbot
from chatbot.api.common.util import get_config_json


def get_db_client():
    uri = "mongodb+srv://%s:%s@chatbottfg.go95son.mongodb.net/?appName=%s" % (get_config_json(Chatbot.MONGODB_INSTANCE_USERNAME),
                                                                                get_config_json(Chatbot.MONGODB_INSTANCE_PASSWORD),
                                                                                get_config_json(Chatbot.MONGODB_DATABASE_NAME))

    client = MongoClient(uri)
    db = client[get_config_json(Chatbot.MONGODB_DATABASE_NAME)]

    return db