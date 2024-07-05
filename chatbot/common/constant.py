import json
import os
import time
from typing import Any

import tiktoken
import yaml

from chatbot.common.utils.decorator.retry import retry



def check_if_path_exists(path: str, timeout: int):
    _timeout = time.time() + timeout
    while not os.path.exists(path):
        if time.time() > _timeout:
            raise FileNotFoundError(f"Config file not found: {path}")


def get_config_json(config_name: str, config_file_path: str, timeout: int):
    check_if_path_exists(config_file_path, timeout)
    value = None
    with open(config_file_path, encoding='utf-8') as secrets:
        data = json.load(secrets)
        if config_name in data.keys():
            value = data[config_name]
    return value


def get_config_yaml(config_name: str, config_file_path: str, timeout: int):
    check_if_path_exists(config_file_path, timeout)
    value = None
    with open(config_file_path) as secrets:
        data = yaml.safe_load(secrets)
        if config_name in data.keys():
            value = data[config_name]
    return value


def get_config_from_file_json(path: str, timeout: int):
    check_if_path_exists(path, timeout)
    with open(path, encoding='utf-8') as config_file:
        data = json.load(config_file)
        return data if data else {}


def get_config_from_file_yaml(path: str, timeout: int):
    check_if_path_exists(path, timeout)
    with open(path) as config_file:
        data = yaml.load(config_file, Loader=yaml.SafeLoader)
        return data if data else {}

@retry(Exception, total_tries=3, initial_wait=2)
def get_config(config_name: str, config_file_path: str = "/etc/config/TFG_config.json", timeout: int = 60):
    if config_file_path.lower().endswith(('.yaml', '.yml')):
        value = get_config_yaml(config_name, config_file_path, timeout)
    elif config_file_path.lower().endswith('.json'):
        value = get_config_json(config_name, config_file_path, timeout)
    else:
        raise NotImplementedError('Invalid config extension')
    return value


@retry(Exception, total_tries=3, initial_wait=2)
def get_config_file(path: str, timeout: int = 60):
    if path.lower().endswith(('.yaml', '.yml')):
        cfg = get_config_from_file_yaml(path, timeout)
    elif path.lower().endswith('.json'):
        cfg = get_config_from_file_json(path, timeout)
    else:
        raise NotImplementedError('Invalid config extension')
    return cfg


def get_embedding(text: str, client: Any, model: str) -> Any:
    result = client.embeddings.create(input=[text], model=model)
    return result.data[0].embedding


def num_tokens_from_string(string: str, encoding_name: str = 'cl100k_base') -> int:
    return len(tiktoken.get_encoding(encoding_name=encoding_name).encode_ordinary(string))