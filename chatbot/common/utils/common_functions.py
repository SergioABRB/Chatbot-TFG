import json
import os
import time
import tiktoken
from typing import Any

def check_if_path_exists(path: str, timeout: int):
    _timeout = time.time() + timeout
    while not os.path.exists(path):
        if time.time() > _timeout:
            raise FileNotFoundError(f"Config file not found: {path}")

def get_config_json(config_name: str, config_file_path: str = "/etc/config/TFG_config.json", timeout: int = 60):
    if config_file_path.lower().endswith('.json'):
        check_if_path_exists(config_file_path, timeout)
        value = None
        with open(config_file_path) as secrets:
            data = json.load(secrets)
            if config_name in data.keys():
                value = data[config_name]
        return value
    else:
        raise NotImplementedError('Invalid config extension')

def num_tokens_from_string(string: str, encoding_name: str = 'cl100k_base') -> int:
    return len(tiktoken.get_encoding(encoding_name=encoding_name).encode_ordinary(string))

def get_embedding(text: str, client: Any, model: str) -> Any:
    result = client.embeddings.create(input=[text], model=model)
    return result.data[0].embedding